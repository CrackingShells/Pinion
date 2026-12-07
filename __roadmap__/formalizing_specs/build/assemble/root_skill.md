# Root skill

**Goal**: Write the entry point an agent loads: when to use the skill, the procedure, the non-negotiables, and where to read next.
**Pre-conditions**:
- [ ] `gate_runner` and `references` are done
- [ ] R04 "Contracts & Invariants" read; `skills/designing-tests/SKILL.md` read as the structural precedent
**Success Gates**:
- ⬜ `uv run tools/quick_validate.py skills/formalizing-specs` passes
- ⬜ `SKILL.md` is under 300 lines and links every file in `references/`
- ⬜ The alpha notice is in the "Reporting problems" section and nowhere above it; no sentence says the rules are untested
- ⬜ `CONTRIBUTING.md` is byte-identical to `skills/designing-tests/CONTRIBUTING.md`
**References**: [R04 §Contracts & Invariants](../../../../__reports__/formal_spec_driven_dev/00-skill_packaging_architecture_v0.md) — procedure, non-negotiables, status marking; [precedent](../../../../skills/designing-tests/SKILL.md) — structure and tone

## Step 1: SKILL.md and the contributing file
**Goal**: Give the skill its entry point.
**Implementation Logic**:
Frontmatter with `name`, a `description` that says what the skill does and names the situations that should trigger it (writing a spec before implementation, a design task that must hand an implementer something unambiguous, a request for a formal or Lean spec, a bug whose fault is unclear between spec and code), `license: AGPL-3.0-or-later`, `compatibility` (Lean 4 through elan, uv), and `allowed-tools: Bash(uv run *gates.py*)`. Body: what the skill is for in a few lines; the loop as one diagram (form, formalize, gate, triage, decide, back to form, until a pass adds no line, then freeze, implement, check); the seven-step procedure, each step ending in its gate question and pointing to its reference; the six non-negotiables, each with its reason and the signal that it is being broken; the status rules for rules (P1 to P4) in a short section; the reference map by situation; the files that are not references (`gates.py`: run it, do not read it; the schemas: read them; the example: read it as one example). It closes with "Reporting problems", which carries the alpha notice: the skill is an alpha release and will change; when part of it proves wrong, follow the evidence, say so, and report it. Rules are explained with their reasons. `CONTRIBUTING.md` is copied unchanged from `designing-tests`.
**Deliverables**: `skills/formalizing-specs/SKILL.md` (sections: the loop, procedure, non-negotiables, rule status, reference map, files that are not references, reporting problems); `skills/formalizing-specs/CONTRIBUTING.md`
**Consistency Checks**: `uv run tools/quick_validate.py skills/formalizing-specs` (expected: PASS)
**Consistency Checks**: `s=skills/formalizing-specs; for f in $s/references/*.md; do grep -q "references/$(basename $f)" $s/SKILL.md || exit 1; done; [ "$(wc -l < $s/SKILL.md)" -lt 300 ] && cmp -s $s/CONTRIBUTING.md skills/designing-tests/CONTRIBUTING.md` (expected: PASS)
**Consistency Checks**: `s=skills/formalizing-specs/SKILL.md; n=$(grep -n '^## Reporting problems' $s | cut -d: -f1); test -n "$n" && ! head -n $((n-1)) $s | grep -qi 'alpha' && tail -n +$n $s | grep -qi 'alpha'` (expected: PASS)
**Commit**: `feat(formalizing-specs): add the root skill`
