"""Guards for scripts/gates.py.

Run from the skill directory or the repository root:

    uv run --with pytest pytest skills/formalizing-specs/evals -q

Needs Lean 4 with Lake on PATH (elan). The guards copy the clamp example to a temporary
directory and build it there, a few seconds each; nothing is written to the skill.

Test plan
---------
Consumer: an agent or an orchestrator that runs `gates.py check <project>` and acts on the
first line of output and the exit code. Every guard therefore goes through the command line,
in a subprocess, and reads only what that consumer reads.

Behaviors guarded, each with the plausible bug it catches:

- The unchanged example passes (a runner that fails everything).
- G1: a `sorry` fails the gate even when it sits in a helper lemma that the uniqueness proof
  only calls (a runner that searches the text of the named theorems), and even when it sits
  in a declaration the named theorems never use (a runner that asks only about the two
  named theorems while the catalog says "the build has no sorry").
- G2: a declared axiom used by the uniqueness proof fails the gate unless it is listed in
  `axiom_exceptions` (a runner that only looks for `sorryAx`).
- G5: an existence theorem that is about another function fails (a runner that checks the
  theorem exists and not what it says).
- G6: a manifest naming a uniqueness theorem that does not exist fails; a `freedom` passes
  only when it names a decision of kind `freedom` with a justification (a runner that
  accepts any `freedom` key).
- G11: an open line fails; a decision id that resolves to nothing fails (a runner that
  checks statuses and not references).
- G14: an edit to a spec file after `freeze` fails; before `freeze` the gate does not apply
  and does not block (a runner that compares against a lock it never wrote).
- `freeze` refuses a project whose gates do not pass (a runner that freezes anything).
- A gate that could not run is `skipped` and the result is not PASS (a runner that treats
  "no error seen" as success when Lean never ran).
- A bad argument exits 64.

Not tested, and why: the wording of reasons (it may change freely); Lean itself; the shape
of the uniqueness statement, which the runner does not check and says so.

Done when: every guard passes, and each was seen failing against an injected bug in the
runner (listed in the commit that adds the runner).

Probe record (Lean 4.36.0, 2026-12-07)
--------------------------------------
- `#print axioms T` prints `'T' depends on axioms: [a, b]` or `'T' does not depend on any
  axioms`. The clean example gives `[propext, Quot.sound]` for both theorems.
- A `sorry` in a helper lemma surfaces on the caller as `sorryAx` in that list.
- A declared axiom surfaces by its name.
- `lake env lean --json file.lean`, run in the project directory after `lake build`, prints
  one JSON object per message with `severity`, `data` and `pos.line`, so a message can be
  attributed to the line of the scratch file that caused it.
- `example : Spec other := exists_thm` gives a `Type mismatch` error on its line; an unknown
  name gives an `Unknown identifier` error on its line.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
GATES = SKILL / "scripts" / "gates.py"
CLAMP = SKILL / "assets" / "clamp"

needs_lean = pytest.mark.skipif(shutil.which("lake") is None, reason="Lean (lake) is not on PATH")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A private copy of the clamp example, without build output or a lock."""
    dest = tmp_path / "clamp"
    shutil.copytree(CLAMP, dest, ignore=shutil.ignore_patterns(".lake", "spec.lock", "lake-manifest.json"))
    return dest


def run(*args: str, env: dict[str, str] | None = None) -> tuple[int, str, dict[str, str]]:
    """Run gates.py; return exit code, first output line, and {gate id: status}."""
    proc = subprocess.run(
        [sys.executable, str(GATES), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    lines = proc.stdout.splitlines()
    first = lines[0] if lines else ""
    gates: dict[str, str] = {}
    for line in lines[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[0].startswith("G"):
            gates[parts[0]] = parts[1]
    return proc.returncode, first, gates


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text()
    assert old in text, f"fixture drifted: {old!r} not in {path.name}"
    path.write_text(text.replace(old, new, 1))


HAVE_A = "have a : lo ≤ v := by omega"


@needs_lean
def test_clamp_passes(project: Path) -> None:
    code, first, gates = run("check", str(project))
    assert (code, first) == (0, "RESULT=PASS")
    assert {g: gates[g] for g in ("G1", "G2", "G5", "G6", "G11")} == dict.fromkeys(
        ("G1", "G2", "G5", "G6", "G11"), "passed"
    )
    assert gates["G14"] == "not_applicable"


@needs_lean
def test_sorry_in_helper_fails_g1(project: Path) -> None:
    lean = project / "Clamp.lean"
    edit(
        lean,
        "/-- Uniqueness",
        "theorem helper_le (v lo : Int) (h : ¬ v < lo) : lo ≤ v := by sorry\n\n/-- Uniqueness",
    )
    edit(lean, HAVE_A, "have a : lo ≤ v := helper_le v lo h1")
    code, first, gates = run("check", str(project))
    assert (code, first) == (1, "RESULT=FAIL")
    assert gates["G1"] == "failed"


@needs_lean
def test_sorry_outside_named_theorems_fails_g1(project: Path) -> None:
    lean = project / "Clamp.lean"
    lean.write_text(lean.read_text() + "\ntheorem unrelated : (2 : Int) + 2 = 4 := by sorry\n")
    code, first, gates = run("check", str(project))
    assert (code, first) == (1, "RESULT=FAIL")
    assert gates["G1"] == "failed"
    # A second run finds the same thing although the build is now cached.
    code, first, gates = run("check", str(project))
    assert gates["G1"] == "failed"


@needs_lean
def test_axiom_fails_g2_unless_excepted(project: Path) -> None:
    lean = project / "Clamp.lean"
    edit(
        lean,
        "/-- Uniqueness",
        "axiom cheat_le (v lo : Int) (h : ¬ v < lo) : lo ≤ v\n\n/-- Uniqueness",
    )
    edit(lean, HAVE_A, "have a : lo ≤ v := cheat_le v lo h1")
    code, first, gates = run("check", str(project))
    assert (code, first) == (1, "RESULT=FAIL")
    assert gates["G1"] == "passed"
    assert gates["G2"] == "failed"

    edit(project / "spec.toml", "axiom_exceptions = []", 'axiom_exceptions = ["cheat_le"]')
    code, first, gates = run("check", str(project))
    assert (code, first) == (0, "RESULT=PASS")


@needs_lean
def test_wrong_existence_fails_g5(project: Path) -> None:
    lean = project / "Clamp.lean"
    lean.write_text(lean.read_text() + "\ndef other (v _lo _hi : Int) : Int := v\n")
    edit(project / "spec.toml", 'model = "clamp"', 'model = "other"')
    code, first, gates = run("check", str(project))
    assert (code, first) == (1, "RESULT=FAIL")
    assert gates["G5"] == "failed"


@needs_lean
def test_missing_uniqueness_fails_g6(project: Path) -> None:
    edit(project / "spec.toml", 'uniqueness = "clamp_unique"', 'uniqueness = "no_such_theorem"')
    code, first, gates = run("check", str(project))
    assert (code, first) == (1, "RESULT=FAIL")
    assert gates["G6"] == "failed"
    assert gates["G5"] == "passed"


@needs_lean
def test_freedom_needs_justified_decision(project: Path) -> None:
    manifest = project / "spec.toml"
    edit(manifest, 'uniqueness = "clamp_unique"', 'freedom = "D9"')
    code, first, gates = run("check", str(project))
    assert gates["G6"] == "failed", "a freedom naming no decision must not pass"

    decisions = project / "decisions.toml"
    decisions.write_text(
        decisions.read_text()
        + '\n[[decision]]\nid = "D9"\nkind = "ambiguity"\nholder = "requester"\n'
        + 'justification = "wrong kind"\ntaken = 2026-12-07\n'
    )
    code, first, gates = run("check", str(project))
    assert gates["G6"] == "failed", "a decision of another kind is not a freedom"

    edit(decisions, 'kind = "ambiguity"\nholder = "requester"\njustification = "wrong kind"',
         'kind = "freedom"\nholder = "requester"\njustification = ""')
    code, first, gates = run("check", str(project))
    assert gates["G6"] == "failed", "a freedom without a justification must not pass"

    edit(decisions, 'kind = "freedom"\nholder = "requester"\njustification = ""',
         'kind = "freedom"\nholder = "requester"\njustification = "Callers never observe it."')
    code, first, gates = run("check", str(project))
    assert gates["G6"] == "passed"
    assert (code, first) == (0, "RESULT=PASS")


def test_open_line_fails_g11(project: Path) -> None:
    # An inferred line reopened by a review: no other rule of G11 applies to it.
    edit(
        project / "intent.toml",
        'origin = "inferred"\nstatus = "resolved"',
        'origin = "inferred"\nstatus = "open"',
    )
    code, first, gates = run("check", str(project))
    assert code == 1 and first != "RESULT=PASS"
    assert gates["G11"] == "failed"


def test_dangling_decision_fails_g11(project: Path) -> None:
    edit(project / "intent.toml", 'decision = "D1"', 'decision = "D99"')
    code, first, gates = run("check", str(project))
    assert code == 1 and first != "RESULT=PASS"
    assert gates["G11"] == "failed"


@needs_lean
def test_edit_after_freeze_fails_g14(project: Path) -> None:
    code, first, _ = run("freeze", str(project))
    assert (code, first) == (0, "RESULT=FROZEN")
    code, first, gates = run("check", str(project))
    assert (code, first) == (0, "RESULT=PASS")
    assert gates["G14"] == "passed"

    lean = project / "Clamp.lean"
    lean.write_text(lean.read_text() + "\n-- a harmless-looking edit\n")
    code, first, gates = run("check", str(project))
    assert (code, first) == (1, "RESULT=FAIL")
    assert gates["G14"] == "failed"


@needs_lean
def test_form_edit_after_freeze_fails_g14(project: Path) -> None:
    assert run("freeze", str(project))[0] == 0
    edit(project / "intent.toml", "The numbers are integers.", "The numbers are naturals.")
    code, first, gates = run("check", str(project))
    assert gates["G14"] == "failed"


@needs_lean
def test_freeze_refuses_failing_project(project: Path) -> None:
    edit(project / "intent.toml", 'decision = "D1"', 'decision = "D99"')
    code, first, _ = run("freeze", str(project))
    assert code == 1 and first == "RESULT=NOT_FROZEN"
    assert not (project / "spec.lock").exists()


def test_missing_toolchain_is_skipped_not_passed(project: Path, tmp_path: Path) -> None:
    empty = tmp_path / "emptybin"
    empty.mkdir()
    env = {**os.environ, "PATH": str(empty)}
    code, first, gates = run("check", str(project), env=env)
    assert (code, first) == (1, "RESULT=INCOMPLETE")
    for gate in ("G1", "G2", "G5", "G6"):
        assert gates[gate] == "skipped"
    assert gates["G11"] == "passed"


def test_bad_argument_exits_64() -> None:
    assert run("--no-such-flag")[0] == 64
    assert run("check")[0] == 64
    assert run("check", "/no/such/project")[0] == 64
