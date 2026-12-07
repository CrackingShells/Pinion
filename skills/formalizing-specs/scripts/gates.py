# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run the mechanical gates on a spec project.

    uv run gates.py check  <project-dir> [--json]
    uv run gates.py freeze <project-dir> [--json]

A spec project is a directory holding a Lake project, `spec.toml`, `intent.toml` and
`decisions.toml` (see the three `*.schema.md` files in `assets/`).

Gates run here: G1 (no `sorry`), G2 (no axiom beyond Lean's standard ones and the listed
exceptions), G5 (the existence theorem says the model satisfies the spec), G6 (a uniqueness
theorem, or a justified freedom), G11 (no open form line, no dangling decision), G14 (spec
files unchanged since freeze).

The first line of output is `RESULT=PASS`, `RESULT=FAIL` or `RESULT=INCOMPLETE` for `check`,
and `RESULT=FROZEN` or `RESULT=NOT_FROZEN` for `freeze`. One line per gate follows. A gate
that could not run is `skipped`, and a skipped gate makes the result INCOMPLETE: this script
never reports as passed something it did not check.

Exit codes: 0 when the result is PASS or FROZEN, 1 otherwise, 64 for a bad argument.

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
LEAN_GATES = ("G1", "G2", "G5", "G6")
ORDER = ("G1", "G2", "G5", "G6", "G11", "G14")
TITLES = {
    "G1": "no sorry",
    "G2": "no axiom beyond the standard ones and the listed exceptions",
    "G5": "existence: the model satisfies the spec",
    "G6": "uniqueness proved, or a justified freedom",
    "G11": "no open form line, no dangling decision",
    "G14": "spec files unchanged since freeze",
}


@dataclass
class Gate:
    status: str  # passed | failed | skipped | not_applicable
    reason: str


class Unusable(Exception):
    """The project cannot be read well enough to run any gate."""


def load_toml(path: Path) -> dict:
    if not path.is_file():
        raise Unusable(f"{path.name} not found in {path.parent}")
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as err:
        raise Unusable(f"{path.name} is not valid TOML: {err}") from err


def load_project(project: Path) -> tuple[dict, list[dict], dict[str, dict]]:
    manifest = load_toml(project / "spec.toml")
    missing = [k for k in ("module", "spec", "model", "existence", "files") if not manifest.get(k)]
    if missing:
        raise Unusable(
            "spec.toml lacks " + ", ".join(missing)
            + "; required keys are module, spec, model, existence, files, "
            + "and one of uniqueness or freedom"
        )
    lines = load_toml(project / "intent.toml").get("line", [])
    decisions = {d.get("id"): d for d in load_toml(project / "decisions.toml").get("decision", [])}
    return manifest, lines, decisions


# --- gates that need no Lean ---------------------------------------------------------------


def gate_g11(lines: list[dict], decisions: dict[str, dict]) -> Gate:
    if not lines:
        return Gate("failed", "intent.toml has no line: nothing was asked, so nothing is specified")
    problems = []
    still_open = [l.get("id", "?") for l in lines if l.get("status") != "resolved"]
    if still_open:
        problems.append("lines not resolved: " + ", ".join(still_open))
    undecided = [
        l.get("id", "?") for l in lines if l.get("origin") == "open" and not l.get("decision")
    ]
    if undecided:
        problems.append("lines born open with no decision: " + ", ".join(undecided))
    unclosed = [
        l.get("id", "?")
        for l in lines
        if l.get("origin") == "gate" and not l.get("decision") and not l.get("traces_to")
    ]
    if unclosed:
        problems.append("lines born from a gate with neither a decision nor a trace: " + ", ".join(unclosed))
    dangling = sorted(
        {f"{l.get('id', '?')} -> {l['decision']}" for l in lines if l.get("decision") and l["decision"] not in decisions}
    )
    if dangling:
        problems.append("decisions that do not exist: " + ", ".join(dangling))
    if problems:
        return Gate("failed", "; ".join(problems))
    return Gate("passed", f"{len(lines)} lines, none open")


def tracked_files(project: Path, manifest: dict) -> list[Path]:
    return [project / f for f in manifest["files"]] + [project / "intent.toml"]


def digests(project: Path, manifest: dict) -> dict[str, str]:
    out = {}
    for path in tracked_files(project, manifest):
        rel = str(path.relative_to(project))
        out[rel] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "missing"
    return out


def gate_g14(project: Path, manifest: dict) -> Gate:
    lock = project / LOCK_NAME
    if not lock.is_file():
        return Gate("not_applicable", "not frozen yet (no spec.lock)")
    try:
        frozen = json.loads(lock.read_text(encoding="utf-8"))["files"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return Gate("failed", "spec.lock is unreadable; a frozen spec with a broken lock cannot be trusted")
    now = digests(project, manifest)
    changed = sorted(k for k in set(frozen) | set(now) if frozen.get(k) != now.get(k))
    if changed:
        return Gate(
            "failed",
            "changed since freeze: " + ", ".join(changed)
            + ". A frozen spec changes only through a decision of kind spec-change with evidence; "
            + "then freeze again",
        )
    return Gate("passed", f"{len(now)} files match spec.lock")


# --- gates that need Lean ------------------------------------------------------------------

AXIOMS_RE = re.compile(r"depends on axioms:\s*\[(.*?)\]", re.S)
NO_AXIOMS_RE = re.compile(r"does not depend on any axioms")


def skipped_all(reason: str) -> dict[str, Gate]:
    return {g: Gate("skipped", reason) for g in LEAN_GATES}


def freedom_gate(manifest: dict, decisions: dict[str, dict]) -> Gate | None:
    """Judge the `freedom` key alone. None when the manifest has no such key."""
    ref = manifest.get("freedom")
    if not ref:
        return None
    decision = decisions.get(ref)
    if decision is None:
        return Gate("failed", f"freedom names decision {ref}, which is not in decisions.toml")
    if decision.get("kind") != "freedom":
        return Gate("failed", f"decision {ref} has kind {decision.get('kind')!r}, not 'freedom'")
    if not str(decision.get("justification", "")).strip():
        return Gate("failed", f"decision {ref} declares a freedom without a justification")
    return Gate("passed", f"freedom justified by decision {ref}")


def run_lean_gates(project: Path, manifest: dict, decisions: dict[str, dict]) -> dict[str, Gate]:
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
    uniqueness = manifest.get("uniqueness")
    scratch_lines = [f"import {module}", f"#print axioms {existence}", f"example : {spec} {model} := {existence}"]
    line_of = {"existence_axioms": 2, "existence_type": 3}
    if uniqueness:
        scratch_lines.append(f"#print axioms {uniqueness}")
        line_of["uniqueness_axioms"] = 4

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
        if isinstance(msg, dict) and isinstance(msg.get("pos"), dict):
            by_line.setdefault(msg["pos"].get("line", 0), []).append(msg)
    if not by_line:
        return skipped_all("lean printed nothing readable for the check file: " + (proc.stderr.strip()[:300] or "no output"))

    def errors(key: str) -> list[str]:
        return [m["data"].splitlines()[0] for m in by_line.get(line_of[key], []) if m.get("severity") == "error"]

    def axioms(key: str) -> set[str] | None:
        """Axioms Lean reports for the theorem on that line; None when it could not say."""
        for m in by_line.get(line_of[key], []):
            data = m.get("data", "")
            found = AXIOMS_RE.search(data)
            if found:
                return {a.strip() for a in found.group(1).replace("\n", " ").split(",") if a.strip()}
            if NO_AXIOMS_RE.search(data):
                return set()
        return None

    allowed = STANDARD_AXIOMS | set(manifest.get("axiom_exceptions", []))
    named = {existence: axioms("existence_axioms")}
    if uniqueness:
        named[uniqueness] = axioms("uniqueness_axioms")
    unknown = sorted(name for name, ax in named.items() if ax is None)

    gates: dict[str, Gate] = {}

    # G1: sorry, in the named theorems' dependencies or anywhere in the build.
    with_sorry = sorted(name for name, ax in named.items() if ax and "sorryAx" in ax)
    build_sorry = "declaration uses `sorry`" in build_log or "declaration uses 'sorry'" in build_log
    if with_sorry:
        gates["G1"] = Gate("failed", "depends on sorry: " + ", ".join(with_sorry))
    elif build_sorry:
        gates["G1"] = Gate("failed", f"the build of {module} reports a declaration that uses sorry")
    elif unknown:
        gates["G1"] = Gate("failed", "Lean does not know: " + ", ".join(unknown))
    else:
        gates["G1"] = Gate("passed", "no sorry in the build or under " + ", ".join(named))

    # G2: axioms outside the allowed set (sorry is G1's business).
    extra = {name: sorted(ax - allowed - {"sorryAx"}) for name, ax in named.items() if ax}
    extra = {name: ax for name, ax in extra.items() if ax}
    if extra:
        detail = "; ".join(f"{name} uses {', '.join(ax)}" for name, ax in extra.items())
        gates["G2"] = Gate("failed", detail + ". Allowed: " + ", ".join(sorted(allowed)))
    elif unknown:
        gates["G2"] = Gate("failed", "Lean does not know: " + ", ".join(unknown))
    else:
        used = sorted(set().union(*[ax for ax in named.values() if ax]) if named else set())
        gates["G2"] = Gate("passed", "axioms used: " + (", ".join(used) or "none"))

    # G5: the existence theorem has the type `<spec> <model>`.
    type_errors = errors("existence_type")
    if type_errors:
        gates["G5"] = Gate("failed", f"{existence} is not a proof of `{spec} {model}`: {type_errors[0]}")
    else:
        gates["G5"] = Gate("passed", f"{existence} : {spec} {model}")

    # G6: a uniqueness theorem, a justified freedom, or both.
    parts: list[Gate] = []
    if uniqueness:
        ax = named[uniqueness]
        if ax is None:
            parts.append(Gate("failed", f"uniqueness theorem {uniqueness} does not exist"))
        elif "sorryAx" in ax or (ax - allowed):
            parts.append(Gate("failed", f"{uniqueness} rests on sorry or on an axiom that is not allowed"))
        else:
            parts.append(Gate(
                "passed",
                f"{uniqueness} exists and is clean; its statement is not checked here, read it",
            ))
    freedom = freedom_gate(manifest, decisions)
    if freedom is not None:
        parts.append(freedom)
    if not parts:
        gates["G6"] = Gate("failed", "spec.toml names neither a uniqueness theorem nor a freedom")
    elif any(p.status == "failed" for p in parts):
        gates["G6"] = Gate("failed", "; ".join(p.reason for p in parts if p.status == "failed"))
    else:
        gates["G6"] = Gate("passed", "; ".join(p.reason for p in parts))
    return gates


# --- commands ------------------------------------------------------------------------------


def evaluate(project: Path) -> tuple[str, dict[str, Gate]]:
    manifest, lines, decisions = load_project(project)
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
    return result, gates


def report(result: str, gates: dict[str, Gate], as_json: bool, note: str = "") -> None:
    if as_json:
        print(json.dumps({
            "result": result,
            "gates": {g: {"status": gates[g].status, "reason": gates[g].reason, "title": TITLES[g]} for g in ORDER if g in gates},
            "note": note,
        }, indent=2))
        return
    print(f"RESULT={result}")
    for g in ORDER:
        if g in gates:
            print(f"{g} {gates[g].status}  {TITLES[g]}: {gates[g].reason}")
    if note:
        print(note)


def cmd_check(project: Path, as_json: bool) -> int:
    result, gates = evaluate(project)
    report(result, gates, as_json)
    return 0 if result == "PASS" else 1


def cmd_freeze(project: Path, as_json: bool) -> int:
    lock = project / LOCK_NAME
    result, gates = evaluate(project)
    blocking = {g: gate for g, gate in gates.items() if g != "G14" and gate.status != "passed"}
    if blocking or gates["G14"].status == "failed":
        report(
            "NOT_FROZEN", gates, as_json,
            "Not frozen: a spec is frozen only when every gate passes. Fix the gates above, then freeze again."
            + (" To freeze a changed spec again, record the spec-change decision and delete spec.lock." if gates["G14"].status == "failed" else ""),
        )
        return 1
    manifest, _, _ = load_project(project)
    lock.write_text(json.dumps({"files": digests(project, manifest)}, indent=2) + "\n", encoding="utf-8")
    gates["G14"] = Gate("passed", f"wrote {LOCK_NAME}")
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
    try:
        return cmd_check(project, as_json) if args[0] == "check" else cmd_freeze(project, as_json)
    except Unusable as err:
        print(f"RESULT=INCOMPLETE\nThe project could not be read: {err}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
