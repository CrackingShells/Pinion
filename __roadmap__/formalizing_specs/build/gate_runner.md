# Gate runner

**Goal**: Ship `gates.py`, which runs the mechanical gates G1, G2, G5, G6, G11 and G14 on a spec project and never reports a gate it could not run as passed.
**Pre-conditions**:
- [ ] `contracts` and `clamp_lean` are done
- [ ] R03 "Gate catalog" read
**Success Gates**:
- ⬜ `uv run --with pytest pytest skills/formalizing-specs/evals -q` passes
- ⬜ `uv run skills/formalizing-specs/scripts/gates.py check skills/formalizing-specs/assets/clamp` prints `RESULT=PASS` and exits 0
- ⬜ Each guard was seen failing against a named, injected bug in the runner; the bugs are listed in the commit body of step 2
- ⬜ A reviewer in a separate thread tried to make a gate report passed when it should not; each finding is fixed or answered in the commit that addresses it
- ⬜ No `.lake/` directory remains after the leaf
**References**: [R03 §Gate catalog](../../../__reports__/formal_spec_driven_dev/00-spec_layer_and_gates_architecture_v0.md) — what each gate means; [evals precedent](../../../skills/designing-tests/evals/test_study_contract.py) — how a skill's guards are laid out and run

## Step 1: Probe and failing guards
**Goal**: Find out how Lean reports axioms, then write the guards before the runner exists.
**Implementation Logic**:
Probe first, in a scratch copy of the example: what `#print axioms` prints for a clean theorem, for one that depends on a `sorry` in a helper lemma, and for one that uses a declared `axiom`; and how to run a scratch file against the built project (`lake env lean`). Record the answers in the module docstring of `evals/test_gates.py`, with the test plan: each guard's behavior, its scope (the command line, through a subprocess), and the plausible bug it catches. The guards copy `assets/clamp` to a temporary directory and change one thing: a `sorry` in a helper (G1 fails), a declared axiom used by the uniqueness proof (G2 fails), an existence theorem about another function (G5 fails), a manifest naming a missing uniqueness theorem (G6 fails), a line with `status = "open"` (G11 fails), a `decision` id that does not resolve (G11 fails), an edit to `Clamp.lean` after `freeze` (G14 fails), a `PATH` without `lake` (Lean gates are `skipped`, result is not PASS). One guard checks the unchanged example passes. No fixture directories: the mutations are the fixtures, so there is one example to keep correct.
**Deliverables**: `skills/formalizing-specs/evals/test_gates.py` (docstring test plan and probe record; guards `test_clamp_passes`, `test_sorry_in_helper_fails_g1`, `test_sorry_outside_named_theorems_fails_g1`, `test_axiom_fails_g2_unless_excepted`, `test_wrong_existence_fails_g5`, `test_missing_uniqueness_fails_g6`, `test_freedom_needs_justified_decision`, `test_open_line_fails_g11`, `test_dangling_decision_fails_g11`, `test_edit_after_freeze_fails_g14`, `test_form_edit_after_freeze_fails_g14`, `test_freeze_refuses_failing_project`, `test_missing_toolchain_is_skipped_not_passed`, `test_bad_argument_exits_64`)
**Consistency Checks**: `uv run --with pytest pytest skills/formalizing-specs/evals -q` (expected: FAIL)
**Commit**: `test(formalizing-specs): guard the gate runner before writing it`

## Step 2: The runner
**Goal**: Make the guards pass with the least code.
**Implementation Logic**:
`scripts/gates.py`, stdlib only, Python 3.11 or later for `tomllib`, run with `uv run`. Subcommands `check <project-dir>` and `freeze <project-dir>`, flag `--json`. `check` reads `spec.toml`, `intent.toml` and `decisions.toml`; builds the project with `lake build`; writes a scratch Lean file outside the project's tracked files that imports the module, runs `#print axioms` on the existence and uniqueness theorems and contains `example : <spec> <model> := <existence>`; runs it with `lake env lean`; and derives G1, G2, G5 and G6 from the output. G6 passes on a clean uniqueness theorem, or on a `freedom` key naming a decision of kind `freedom` with a non-empty justification; its output states that the uniqueness statement's shape is not checked. G11 and G14 need no Lean. G14 is `not_applicable` until the project is frozen, and `freeze` refuses a project whose other gates do not pass. Output: one `RESULT=PASS|FAIL|INCOMPLETE` line, then one line per gate with `passed`, `failed`, `skipped` or `not_applicable` and the reason. Exit codes: 0 for PASS, 1 otherwise, 64 on a bad argument. A skipped gate makes the result INCOMPLETE. Then the mutation check: for each guard, inject one plausible bug in the runner, see the guard go red, revert.
**Deliverables**: `skills/formalizing-specs/scripts/gates.py` (functions `cmd_check`, `cmd_freeze`, `run_lean_gates`, `gate_g11`, `gate_g14`, `main`; exit codes 0, 1, 64)
**Consistency Checks**: `uv run --with pytest pytest skills/formalizing-specs/evals -q` (expected: PASS)
**Consistency Checks**: `uv run skills/formalizing-specs/scripts/gates.py check skills/formalizing-specs/assets/clamp | head -1 | grep -qx 'RESULT=PASS'` (expected: PASS)
**Consistency Checks**: `uv run skills/formalizing-specs/scripts/gates.py --no-such-flag; test $? -eq 64` (expected: PASS)
**Commit**: `feat(formalizing-specs): add gates.py to run the mechanical gates on a spec project`
