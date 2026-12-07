# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run the mechanical gates on a spec project.

    uv run gates.py check  <project-dir> [--json]
    uv run gates.py freeze <project-dir> [--json]

A spec project is a directory holding a Lake project, `spec.toml`, `intent.toml` and
`decisions.toml` (see the three `*.schema.md` files in `assets/`).

Gates run here:
  G1   no `sorry`
  G2   no axiom beyond Lean's standard ones and the listed exceptions
  G5   the existence theorem says the model satisfies the spec
  G6   a uniqueness theorem about the spec, and every declared freedom justified by a decision
  G11  the form and the decision log are well formed, with no open line
  G14  nothing changed since freeze

The spec predicate must take the candidate implementation as its one explicit argument, so
that `<spec> <model>` is a statement. A predicate with parameters, type arguments or
hypotheses about the world has to be wrapped in a definition of that shape first.

`freeze` on a spec that changed since it was frozen succeeds only when decisions.toml holds a
decision of kind `spec-change` that the previous freeze did not know.

The first line of output is `RESULT=PASS`, `RESULT=FAIL` or `RESULT=INCOMPLETE` for `check`,
and `RESULT=FROZEN` or `RESULT=NOT_FROZEN` for `freeze`. One line per gate follows. A gate
that could not run is `skipped`, and a skipped gate makes the result INCOMPLETE: a gate passes
only on positive evidence from Lean, never on the absence of an error.

Exit codes: 0 when the result is PASS or FROZEN, 1 otherwise, 64 for a bad argument.

What this script cannot see, so that PASS is not read as more than it is:
  - whether the uniqueness theorem's statement is the right one. It checks that the theorem
    exists, is a theorem, mentions the spec predicate and is free of `sorry` and unlisted
    axioms. A weaker statement about the same predicate passes. Read it.
  - whether the spec predicate says anything. A predicate that is trivially true passes.
  - whether a declared freedom is the only thing the uniqueness statement gives up. With a
    `freedom`, the statement may conclude an equivalence instead of equality, and nothing
    here checks that the equivalence is the one the decision justifies.
  - whether the model can be executed. A noncomputable model passes and cannot serve as a
    test oracle.
  - files the manifest does not list. Only `files`, the manifest, the form and the decision
    log are frozen: list the lakefile, the toolchain file and every module the spec imports.
  - declarations added to the environment by metaprogramming with kernel checking turned
    off. `#print axioms` reports what the environment records. An independent kernel replay
    (lean4checker) is the stronger check, and is not run here.
  - whether the names in `traces_to` exist. Coverage is checked by a reader.

Building leaves a `.lake/` directory in the project. It is a cache; delete it when done.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path

EX_USAGE = 64
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
LOCK_NAME = "spec.lock"
SENTINEL = "gates-sentinel"
LEAN_GATES = ("G1", "G2", "G5", "G6")
ORDER = ("G1", "G2", "G5", "G6", "G11", "G14")
TITLES = {
    "G1": "no sorry",
    "G2": "no axiom beyond the standard ones and the listed exceptions",
    "G5": "existence: the model satisfies the spec",
    "G6": "uniqueness proved, up to the declared freedoms",
    "G11": "form and decisions well formed, no open line",
    "G14": "nothing changed since freeze",
}
ORIGINS = {"stated", "inferred", "open", "gate"}
STATUSES = {"open", "resolved"}
ZONES = {"formal", "rationale"}
QUESTIONS = {f"Q{i}" for i in range(1, 10)}
KINDS = {"ambiguity", "freedom", "assumption", "spec-change"}
# A Lean name: dot-separated segments, each starting with a letter or underscore. Nothing
# else is accepted from the manifest, because its values are written into a Lean file.
IDENT_RE = re.compile(r"[^\W\d][\w'!?]*(\.[^\W\d][\w'!?]*)*")


@dataclass
class Gate:
    status: str  # passed | failed | skipped | not_applicable
    reason: str


class Unusable(Exception):
    """The project cannot be read well enough to run the gates."""


# --- reading the project -------------------------------------------------------------------


def load_toml(path: Path) -> dict:
    if not path.is_file():
        raise Unusable(f"{path.name} not found in {path.parent}")
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as err:
        raise Unusable(f"{path.name} is not valid TOML: {err}") from err


def lean_name(manifest: dict, key: str, required: bool = True) -> str | None:
    value = manifest.get(key)
    if value is None and not required:
        return None
    if not isinstance(value, str) or not IDENT_RE.fullmatch(value):
        raise Unusable(
            f"spec.toml: `{key}` must be a Lean name such as Clamp or ClampSpec.below, got {value!r}. "
            "Terms, spaces and line breaks are not accepted."
        )
    return value


def load_manifest(project: Path) -> dict:
    raw = load_toml(project / "spec.toml")
    manifest = {
        "module": lean_name(raw, "module"),
        "spec": lean_name(raw, "spec"),
        "model": lean_name(raw, "model"),
        "existence": lean_name(raw, "existence"),
        "uniqueness": lean_name(raw, "uniqueness"),
    }
    freedom = raw.get("freedom", [])
    if isinstance(freedom, str):
        freedom = [freedom]
    if not isinstance(freedom, list) or not all(isinstance(f, str) and f for f in freedom):
        raise Unusable(f"spec.toml: `freedom` must be a decision id or a list of them, got {freedom!r}")
    manifest["freedom"] = freedom

    exceptions = raw.get("axiom_exceptions", [])
    if not isinstance(exceptions, list) or not all(isinstance(a, str) for a in exceptions):
        raise Unusable("spec.toml: `axiom_exceptions` must be a list of axiom names")
    manifest["axiom_exceptions"] = exceptions

    files = raw.get("files")
    if not isinstance(files, list) or not files or not all(isinstance(f, str) and f for f in files):
        raise Unusable("spec.toml: `files` must be a non-empty list of paths relative to the project")
    root = project.resolve()
    for f in files:
        path = (project / f).resolve()
        if Path(f).is_absolute() or root not in path.parents:
            raise Unusable(f"spec.toml: `files` entry {f!r} is not inside the project")
        if not path.is_file():
            raise Unusable(f"spec.toml: `files` entry {f!r} is not a file in the project")
    source = manifest["module"].replace(".", "/") + ".lean"
    if not any(Path(f).as_posix().endswith(source) for f in files):
        raise Unusable(
            f"spec.toml: `files` must include the source of module {manifest['module']} ({source}); "
            "otherwise the spec could change after freeze without being noticed"
        )
    manifest["files"] = files
    return manifest


def load_tables(path: Path, key: str) -> list[dict]:
    tables = load_toml(path).get(key, [])
    if not isinstance(tables, list) or not all(isinstance(t, dict) for t in tables):
        raise Unusable(f"{path.name}: `{key}` must be a list of tables, written as [[{key}]]")
    return tables


# --- gates that need no Lean ---------------------------------------------------------------


def ids_of(items: list[dict]) -> list[str]:
    return [i.get("id") if isinstance(i.get("id"), str) else "?" for i in items]


def gate_g11(lines: list[dict], decisions: list[dict]) -> Gate:
    if not lines:
        return Gate("failed", "intent.toml has no line: nothing was asked, so nothing is specified")
    problems: list[str] = []

    def bad(label: str, culprits: list[str]) -> None:
        if culprits:
            problems.append(f"{label}: " + ", ".join(sorted(set(culprits))))

    line_ids, decision_ids = ids_of(lines), ids_of(decisions)
    bad("lines without an id", ["?"] * line_ids.count("?"))
    bad("duplicate line ids", [i for i in line_ids if i != "?" and line_ids.count(i) > 1])
    bad("decisions without an id", ["?"] * decision_ids.count("?"))
    bad("duplicate decision ids", [i for i in decision_ids if i != "?" and decision_ids.count(i) > 1])

    pairs = list(zip(line_ids, lines))
    bad("question is not Q1 to Q9", [i for i, l in pairs if l.get("question") not in QUESTIONS])
    bad("zone is not formal or rationale", [i for i, l in pairs if l.get("zone") not in ZONES])
    bad("origin is not stated, inferred, open or gate", [i for i, l in pairs if l.get("origin") not in ORIGINS])
    bad("status is not open or resolved", [i for i, l in pairs if l.get("status") not in STATUSES])
    bad("empty text", [i for i, l in pairs if not (isinstance(l.get("text"), str) and l["text"].strip())])
    bad("lines not resolved", [i for i, l in pairs if l.get("status") != "resolved"])

    known = set(decision_ids) - {"?"}
    for i, l in pairs:
        ref = l.get("decision")
        if ref is not None and (not isinstance(ref, str) or ref not in known):
            problems.append(f"{i} names decision {ref!r}, which is not in decisions.toml")
        traces = l.get("traces_to")
        if traces is not None and not (isinstance(traces, list) and all(isinstance(t, str) for t in traces)):
            problems.append(f"{i}: traces_to must be a list of Lean names")
        has_decision = isinstance(ref, str) and ref in known
        if l.get("origin") == "open" and not has_decision:
            problems.append(f"{i} was born open and has no decision")
        if l.get("origin") == "gate" and not has_decision and not traces:
            problems.append(f"{i} was born from a gate and has neither a decision nor a trace")

    for i, d in zip(decision_ids, decisions):
        if d.get("kind") not in KINDS:
            problems.append(f"decision {i}: kind is not one of " + ", ".join(sorted(KINDS)))
        if not (isinstance(d.get("justification"), str) and d["justification"].strip()):
            problems.append(f"decision {i} has no justification")
        if d.get("kind") == "spec-change" and not (isinstance(d.get("evidence"), str) and d["evidence"].strip()):
            problems.append(f"decision {i} changes a frozen spec without evidence")
        if not d.get("holder"):
            problems.append(f"decision {i} has no holder")
        if d.get("taken") in (None, ""):
            problems.append(f"decision {i} has no date")

    if problems:
        return Gate("failed", "; ".join(problems))
    return Gate("passed", f"{len(lines)} lines and {len(decisions)} decisions, none open")


def tracked(manifest: dict) -> list[str]:
    return sorted(set(manifest["files"]) | {"spec.toml", "intent.toml", "decisions.toml"})


def digests(project: Path, manifest: dict) -> dict[str, str]:
    out = {}
    for rel in tracked(manifest):
        path = project / rel
        out[rel] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "missing"
    return out


def gate_g14(project: Path, manifest: dict) -> Gate:
    lock = project / LOCK_NAME
    if not lock.is_file():
        return Gate("not_applicable", "not frozen yet (no spec.lock)")
    try:
        frozen = json.loads(lock.read_text(encoding="utf-8"))["files"]
        if not isinstance(frozen, dict) or not frozen:
            raise ValueError("no files recorded")
    except (json.JSONDecodeError, KeyError, TypeError, ValueError, UnicodeDecodeError):
        return Gate("failed", "spec.lock is unreadable; a frozen spec with a broken lock cannot be trusted")
    now = digests(project, manifest)
    changed = sorted(k for k in set(frozen) | set(now) if frozen.get(k) != now.get(k))
    if changed:
        return Gate(
            "failed",
            "changed since freeze: " + ", ".join(changed)
            + ". A frozen spec changes only through a decision of kind spec-change with evidence: "
            + "record it in decisions.toml, then run freeze again, which accepts the change only "
            + "when such a decision is new since the last freeze",
        )
    return Gate("passed", f"{len(now)} files match spec.lock")


# --- gates that need Lean ------------------------------------------------------------------

AXIOMS_RE = re.compile(r"depends on axioms:\s*\[(.*?)\]", re.S)
NO_AXIOMS_RE = re.compile(r"does not depend on any axioms")
BLOCK_COMMENT_RE = re.compile(r"/-.*?-/", re.S)
LINE_COMMENT_RE = re.compile(r"--.*")
SORRY_RE = re.compile(r"\bsorry(Ax)?\b")
AXIOM_DECL_RE = re.compile(r"\s*(?:@\[[^\]]*\]\s*)*(?:private\s+|protected\s+|unsafe\s+)*axiom\s+([^\s:({\[]+)")


def skipped_all(reason: str) -> dict[str, Gate]:
    return {g: Gate("skipped", reason) for g in LEAN_GATES}


def sorry_in_sources(project: Path) -> list[str]:
    """Places where `sorry` is written in the project's Lean files, comments excluded."""
    found = []
    for path in sorted(project.rglob("*.lean")):
        if ".lake" in path.relative_to(project).parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            found.append(f"{path.relative_to(project)} (unreadable)")
            continue
        text = BLOCK_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
        for number, line in enumerate(text.splitlines(), start=1):
            if SORRY_RE.search(LINE_COMMENT_RE.sub("", line)):
                found.append(f"{path.relative_to(project)}:{number}")
    return found


def freedom_gate(manifest: dict, decisions: list[dict]) -> Gate | None:
    """Judge the `freedom` key alone. None when the manifest declares no freedom."""
    refs = manifest["freedom"]
    if not refs:
        return None
    for ref in refs:
        matches = [d for d in decisions if d.get("id") == ref]
        if len(matches) != 1:
            return Gate("failed", f"freedom names decision {ref}, which decisions.toml does not define exactly once")
        decision = matches[0]
        if decision.get("kind") != "freedom":
            return Gate("failed", f"decision {ref} has kind {decision.get('kind')!r}, not 'freedom'")
        if not (isinstance(decision.get("justification"), str) and decision["justification"].strip()):
            return Gate("failed", f"decision {ref} declares a freedom without a justification")
    return Gate(
        "passed",
        "freedom justified by " + ", ".join(refs)
        + "; that the uniqueness statement is weakened by exactly this freedom is not checked here, read it",
    )


def declared_axioms(project: Path) -> dict[str, str]:
    """Names declared with `axiom` in the project's Lean files, with where, comments excluded."""
    found: dict[str, str] = {}
    for path in sorted(project.rglob("*.lean")):
        if ".lake" in path.relative_to(project).parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        text = BLOCK_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
        for number, line in enumerate(text.splitlines(), start=1):
            match = AXIOM_DECL_RE.match(LINE_COMMENT_RE.sub("", line))
            if match:
                found[match.group(1)] = f"{path.relative_to(project)}:{number}"
    return found


def run_lean_gates(project: Path, manifest: dict, decisions: list[dict]) -> dict[str, Gate]:
    if shutil.which("lake") is None:
        return skipped_all("lake is not on PATH; install Lean 4 through elan to run this gate")

    module = manifest["module"]
    try:
        build = subprocess.run(
            ["lake", "build", module], cwd=project, capture_output=True, text=True, timeout=1800
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        return skipped_all(f"lake build could not run: {err}")
    build_log = build.stdout + build.stderr
    if build.returncode != 0:
        tail = " | ".join(l for l in build_log.strip().splitlines()[-4:] if l.strip())
        return skipped_all(f"lake build {module} failed, so nothing could be checked: {tail}")

    spec, model, existence = manifest["spec"], manifest["model"], manifest["existence"]
    uniqueness = manifest["uniqueness"]
    scratch_lines = [f"import {module}"]
    line_of: dict[str, int] = {}

    def add(key: str, command: str) -> None:
        scratch_lines.append(command)
        line_of[key] = len(scratch_lines)

    add("ex_axioms", f"#print axioms {existence}")
    add("ex_type", f"#check ({existence} : {spec} {model})")
    if uniqueness:
        add("uq_axioms", f"#print axioms {uniqueness}")
        add("uq_print", f"#print {uniqueness}")
        add("uq_type", f"#check @{uniqueness}")
    add("sentinel", f'#check "{SENTINEL}"')

    with tempfile.TemporaryDirectory(prefix="gates-") as tmp:
        scratch = Path(tmp) / "GateCheck.lean"
        scratch.write_text("\n".join(scratch_lines) + "\n", encoding="utf-8")
        try:
            proc = subprocess.run(
                ["lake", "env", "lean", "--json", str(scratch)],
                cwd=project, capture_output=True, text=True, timeout=1800,
            )
        except (OSError, subprocess.TimeoutExpired) as err:
            return skipped_all(f"lean could not run on the check file: {err}")

    by_line: dict[int, list[dict]] = {}
    for raw in proc.stdout.splitlines():
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(msg, dict) and isinstance(msg.get("pos"), dict) and isinstance(msg.get("data"), str):
            by_line.setdefault(msg["pos"].get("line", 0), []).append(msg)

    def infos(key: str) -> list[str]:
        return [m["data"] for m in by_line.get(line_of[key], []) if m.get("severity") == "information"]

    def errors(key: str) -> list[str]:
        return [m["data"].splitlines()[0] for m in by_line.get(line_of[key], []) if m.get("severity") == "error"]

    # Positive evidence that Lean read the whole check file. Without it nothing below means
    # anything, so every Lean gate is skipped.
    if not any(SENTINEL in data for data in infos("sentinel")):
        return skipped_all(
            "lean did not process the check file to its end: " + (proc.stderr.strip()[:300] or "no diagnostic")
        )

    def axioms(key: str) -> set[str] | None:
        """Axioms Lean reports for the theorem on that line; None when it reports none."""
        for data in infos(key):
            found = AXIOMS_RE.search(data)
            if found:
                return {a.strip() for a in found.group(1).replace("\n", " ").split(",") if a.strip()}
            if NO_AXIOMS_RE.search(data):
                return set()
        return None

    def is_theorem(key: str, name: str) -> bool:
        return any(re.match(rf"(?:@\[[^\]]*\]\s*)*(?:private |protected )*theorem {re.escape(name)}\b", d) for d in infos(key))

    allowed = STANDARD_AXIOMS | set(manifest["axiom_exceptions"])
    named: dict[str, set[str] | None] = {existence: axioms("ex_axioms")}
    theorem_ok: dict[str, bool] = {}
    if uniqueness:
        named[uniqueness] = axioms("uq_axioms")
        theorem_ok[uniqueness] = is_theorem("uq_print", uniqueness)
    checked = {name: ax for name, ax in named.items() if ax is not None}
    unchecked = sorted(name for name, ax in named.items() if ax is None)

    gates: dict[str, Gate] = {}

    # G1: sorry under the named theorems, in the build log, or written in a source file.
    with_sorry = sorted(name for name, ax in checked.items() if "sorryAx" in ax)
    build_sorry = "declaration uses `sorry`" in build_log or "declaration uses 'sorry'" in build_log
    written = sorry_in_sources(project)
    if with_sorry:
        gates["G1"] = Gate("failed", "depends on sorry: " + ", ".join(with_sorry))
    elif build_sorry:
        gates["G1"] = Gate("failed", f"the build of {module} reports a declaration that uses sorry")
    elif written:
        gates["G1"] = Gate("failed", "sorry is written in " + ", ".join(written[:8]))
    elif unchecked:
        gates["G1"] = Gate("failed", "Lean reported no axioms for " + ", ".join(unchecked) + " (see G5 and G6)")
    else:
        gates["G1"] = Gate("passed", "none in the build, in the Lean sources or under " + ", ".join(named))

    # G2: axioms outside the allowed set (sorry is G1's business).
    extra = {name: sorted(ax - allowed - {"sorryAx"}) for name, ax in checked.items()}
    extra = {name: ax for name, ax in extra.items() if ax}
    # An axiom the named theorems do not use is still an axiom in the spec: a consequence
    # or a corollary may rest on it. Every declaration must be a listed exception.
    unlisted = {
        name: where for name, where in declared_axioms(project).items()
        if name not in allowed and name.split(".")[-1] not in allowed
    }
    if extra:
        detail = "; ".join(f"{name} uses {', '.join(ax)}" for name, ax in extra.items())
        gates["G2"] = Gate("failed", detail + ". Allowed: " + ", ".join(sorted(allowed)))
    elif unlisted:
        detail = ", ".join(f"{name} ({where})" for name, where in unlisted.items())
        gates["G2"] = Gate("failed", f"axioms declared in the project and not listed in axiom_exceptions: {detail}")
    elif unchecked:
        gates["G2"] = Gate("failed", "Lean reported no axioms for " + ", ".join(unchecked) + " (see G5 and G6)")
    else:
        used = sorted(set().union(*checked.values())) if checked else []
        gates["G2"] = Gate("passed", "axioms used: " + (", ".join(used) or "none"))

    # G5: Lean accepted the existence proof at the type `<spec> <model>`.
    accepted = any(d.strip().startswith(existence) for d in infos("ex_type"))
    if errors("ex_type") or not accepted:
        why = (errors("ex_type") or ["Lean did not confirm the type"])[0]
        gates["G5"] = Gate("failed", f"{existence} is not a proof of `{spec} {model}`: {why}")
    else:
        gates["G5"] = Gate("passed", f"{existence} : {spec} {model}")

    # G6: a uniqueness theorem about the spec, a justified freedom, or both.
    parts: list[Gate] = []
    if uniqueness:
        ax = named[uniqueness]
        statement = " ".join(infos("uq_type"))
        mentions = len(re.findall(rf"(?<![\w.]){re.escape(spec)}(?![\w'.])", statement))
        if ax is None or errors("uq_print"):
            parts.append(Gate("failed", f"uniqueness theorem {uniqueness} does not exist"))
        elif not theorem_ok[uniqueness]:
            parts.append(Gate("failed", f"{uniqueness} is not a theorem"))
        elif uniqueness == existence:
            parts.append(Gate("failed", "the uniqueness theorem and the existence theorem are the same declaration"))
        elif mentions < 2:
            parts.append(Gate(
                "failed",
                f"{uniqueness} does not assume `{spec}` of two candidates, so it is not a uniqueness statement for this spec",
            ))
        elif "sorryAx" in ax or (ax - allowed):
            parts.append(Gate("failed", f"{uniqueness} rests on sorry or on an axiom that is not allowed"))
        else:
            parts.append(Gate(
                "passed",
                f"{uniqueness} is a clean theorem about {spec}; whether its statement is strong enough is not checked here, read it",
            ))
    freedom = freedom_gate(manifest, decisions)
    if freedom is not None:
        parts.append(freedom)
    if any(p.status == "failed" for p in parts):
        gates["G6"] = Gate("failed", "; ".join(p.reason for p in parts if p.status == "failed"))
    else:
        gates["G6"] = Gate("passed", "; ".join(p.reason for p in parts))
    return gates


# --- commands ------------------------------------------------------------------------------


def evaluate(project: Path) -> tuple[str, dict[str, Gate], dict]:
    manifest = load_manifest(project)
    lines = load_tables(project / "intent.toml", "line")
    decisions = load_tables(project / "decisions.toml", "decision")
    gates = run_lean_gates(project, manifest, decisions)
    gates["G11"] = gate_g11(lines, decisions)
    gates["G14"] = gate_g14(project, manifest)
    statuses = {g.status for g in gates.values()}
    if "failed" in statuses:
        result = "FAIL"
    elif "skipped" in statuses:
        result = "INCOMPLETE"
    else:
        result = "PASS"
    return result, gates, manifest


def report(result: str, gates: dict[str, Gate], as_json: bool, note: str = "") -> None:
    if as_json:
        print(json.dumps({
            "result": result,
            "gates": {
                g: {"status": gates[g].status, "title": TITLES[g], "reason": gates[g].reason}
                for g in ORDER if g in gates
            },
            "note": note,
        }, indent=2, ensure_ascii=False))
        return
    print(f"RESULT={result}")
    for g in ORDER:
        if g in gates:
            print(f"{g} {gates[g].status}  {TITLES[g]}: {gates[g].reason}")
    if note:
        print(note)


def cmd_check(project: Path, as_json: bool) -> int:
    result, gates, _ = evaluate(project)
    report(result, gates, as_json)
    return 0 if result == "PASS" else 1


def cmd_freeze(project: Path, as_json: bool) -> int:
    result, gates, manifest = evaluate(project)
    blocking = [g for g, gate in gates.items() if g != "G14" and gate.status != "passed"]
    if blocking:
        report(
            "NOT_FROZEN", gates, as_json,
            "Not frozen: a spec is frozen only when every gate passes. Fix the gates above, then freeze again.",
        )
        return 1
    lock = project / LOCK_NAME
    decisions = load_tables(project / "decisions.toml", "decision")
    decision_ids = sorted(d["id"] for d in decisions if isinstance(d.get("id"), str))
    note = f"wrote {LOCK_NAME}"
    if gates["G14"].status == "failed":
        # The spec changed since it was frozen. Freezing it again needs a spec-change
        # decision that the previous freeze did not know.
        try:
            known = json.loads(lock.read_text(encoding="utf-8")).get("decisions", [])
        except (json.JSONDecodeError, AttributeError, UnicodeDecodeError):
            known = None
        fresh = [
            d["id"] for d in decisions
            if d.get("kind") == "spec-change" and isinstance(d.get("id"), str)
            and known is not None and d["id"] not in known
        ]
        if not fresh:
            report(
                "NOT_FROZEN", gates, as_json,
                "Not frozen again: the spec changed since the last freeze and decisions.toml has no new "
                "decision of kind spec-change, with its evidence, to account for it.",
            )
            return 1
        note = f"rewrote {LOCK_NAME}; change accounted for by " + ", ".join(fresh)
    lock.write_text(
        json.dumps({"files": digests(project, manifest), "decisions": decision_ids}, indent=2) + "\n",
        encoding="utf-8",
    )
    gates["G14"] = Gate("passed", note)
    report("FROZEN", gates, as_json)
    return 0


USAGE = "usage: gates.py {check|freeze} <project-dir> [--json]"


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--json"]
    as_json = "--json" in argv
    if len(args) != 2 or args[0] not in ("check", "freeze") or args[1].startswith("-"):
        print(USAGE, file=sys.stderr)
        return EX_USAGE
    project = Path(args[1])
    if not project.is_dir():
        print(f"{args[1]} is not a directory. {USAGE}", file=sys.stderr)
        return EX_USAGE
    command = cmd_check if args[0] == "check" else cmd_freeze
    try:
        return command(project, as_json)
    except Unusable as err:
        note = f"The project could not be read: {err}"
    except Exception as err:  # a crash must not look like a verdict, nor lose the first line
        note = f"gates.py failed internally ({type(err).__name__}: {err}). No gate was evaluated; report this."
    report("INCOMPLETE" if args[0] == "check" else "NOT_FROZEN", {}, as_json, note)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
