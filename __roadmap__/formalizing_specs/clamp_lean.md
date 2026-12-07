# Clamp Lean example

**Goal**: Compile one small spec end to end (predicate, model, existence, uniqueness) and keep the version with a hole next to it, so the example shows how a spec that proves can still fail to specify.
**Pre-conditions**:
- [ ] `lean --version` reports 4.36.0; the project uses core Lean only
- [ ] R03 "Shape of a spec" and "Spanning check" read
**Success Gates**:
- ⬜ `lake build` in `skills/formalizing-specs/assets/clamp` succeeds with no warning and no `sorry`
- ⬜ `ClampHole.lean` contains two functions that both satisfy the three-theorem version and a proof that they differ on one input
- ⬜ A reviewer in a separate thread tried to find two functions satisfying `ClampSpec` that differ on an in-scope input, and a statement weaker than its form line; each finding is fixed or answered in the commit that addresses it
- ⬜ `assets/clamp/README.md` has a section saying what the example does not show
- ⬜ No `.lake/` directory remains after the leaf
**References**: [R03 §Contracts & Invariants](../../__reports__/formal_spec_driven_dev/00-spec_layer_and_gates_architecture_v0.md) — spec shape; [R02 §The nine questions](../../__reports__/formal_spec_driven_dev/00-intent_form_architecture_v0.md) — the `clamp` column

## Step 1: The spec that spans
**Goal**: State and prove existence and uniqueness for `clamp` over `Int`.
**Implementation Logic**:
A Lake project with a pinned toolchain (`leanprover/lean4:v4.36.0`) and no dependency. `Clamp.lean` defines `InScope` (`lo ≤ hi`), the predicate `ClampSpec` over a candidate `f : Int → Int → Int → Int` with one field per case (below, inside, above), the model `clamp`, `clamp_exists : ClampSpec clamp` and `clamp_unique`, which says any two functions satisfying `ClampSpec` agree on every in-scope input. Proofs may use core automation (`omega`, `simp`, `split`). No `sorry`, no `axiom`. A `.gitignore` excludes `.lake/`. Delete `.lake/` once the build has been seen passing.
**Deliverables**: `skills/formalizing-specs/assets/clamp/Clamp.lean` (`InScope`, `ClampSpec`, `clamp`, `clamp_exists`, `clamp_unique`); `skills/formalizing-specs/assets/clamp/lakefile.toml`; `skills/formalizing-specs/assets/clamp/lean-toolchain`; `skills/formalizing-specs/assets/clamp/.gitignore`
**Consistency Checks**: `cd skills/formalizing-specs/assets/clamp && lake build 2>&1 | tee /dev/stderr | grep -Eqi 'warning|error|sorry'; test $? -eq 1` (expected: PASS)
**Commit**: `feat(formalizing-specs): add a compiled clamp spec with existence and uniqueness`

## Step 2: The version with a hole, and what the example leaves out
**Goal**: Keep the failing first attempt visible and bound what a reader may take from the example.
**Implementation Logic**:
`ClampHole.lean` states the three properties of the original lesson (result in range, identity inside the range, idempotence or equivalent) as a predicate `ClampHoleSpec`, then defines two functions, the real clamp and one that returns `hi` for every out-of-range value, proves both satisfy `ClampHoleSpec`, and proves they differ on a concrete input. That pair is the witness that the first spec did not span. `README.md` in the example folder tells the story in order (request, first spec, witness, the line it raised, the fixed spec) and has a section "What this example does not show": no state, no ordering or concurrency, no declared freedom, no assumption about the outside world, no budget, an obvious case split, a domain where uniqueness is easy. It calls itself an example and points to the schemas as the contract.
**Deliverables**: `skills/formalizing-specs/assets/clamp/ClampHole.lean` (`ClampHoleSpec`, `clampHi`, `hole_real`, `hole_hi`, `hole_differ`); `skills/formalizing-specs/assets/clamp/README.md` (sections: the path, what this example does not show)
**Consistency Checks**: `cd skills/formalizing-specs/assets/clamp && lake build 2>&1 | tee /dev/stderr | grep -Eqi 'warning|error|sorry'; test $? -eq 1` (expected: PASS)
**Consistency Checks**: `grep -q 'does not show' skills/formalizing-specs/assets/clamp/README.md && ! grep -Eqi 'the reference|the template' skills/formalizing-specs/assets/clamp/README.md` (expected: PASS)
**Commit**: `feat(formalizing-specs): keep the clamp spec with a hole and bound the example`
