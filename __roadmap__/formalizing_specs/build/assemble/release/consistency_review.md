# Consistency review

**Goal**: Have the whole skill read by a reviewer who did not write it, and fix what it finds.
**Pre-conditions**:
- [ ] `root_skill` is done
**Success Gates**:
- ⬜ A reviewer in a separate thread, told to assume something is wrong, reported on: a rule in the skill with no source in R01 to R04, or a decision in the reports the skill dropped; a rule table without a status; a reference the map never routes to; a command in the prose that does not run as written; places where a reader would copy the shape of `clamp` onto a problem it does not fit
- ⬜ Each finding is fixed, or answered with the reason it stands, in the body of the step's commit
- ⬜ `uv run --with pytest pytest skills/formalizing-specs/evals -q` and `uv run tools/quick_validate.py skills/formalizing-specs` still pass after the fixes
**References**: [R04](../../../../../__reports__/formal_spec_driven_dev/00-skill_packaging_architecture_v0.md) — what the skill was meant to contain

## Step 1: Review and fixes
**Goal**: Close the reviewer's findings.
**Implementation Logic**:
Dispatch one read-only reviewer with the skill folder and the four architecture reports. It returns findings, each with the file, the line and the evidence. The author fixes them in the skill; the pre-commit hook re-assembles the plugin tree, or the author runs `uv run tools/assemble_plugin.py formalizing-specs` if `registration` is already done. A finding the author disputes goes back to the same reviewer once, with the argument.
**Deliverables**: fixes under `skills/formalizing-specs/`; the list of findings and their outcome in the commit body
**Consistency Checks**: `uv run --with pytest pytest skills/formalizing-specs/evals -q && uv run tools/quick_validate.py skills/formalizing-specs` (expected: PASS)
**Commit**: `fix(formalizing-specs): close the consistency review's findings`
