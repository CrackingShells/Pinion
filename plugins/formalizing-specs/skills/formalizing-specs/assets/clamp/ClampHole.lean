import Clamp

/-!
# Clamp, first attempt: a spec that proves and does not specify

This file keeps a first formalization of the same request. Its three properties are all true
of the real `clamp`, and all three are proved. They still do not determine the function: a
function that returns the upper bound for every value outside the range satisfies them too.

`hole_real`, `hole_hi` and `hole_differ` together are the witness: two functions, both
satisfying the spec, that differ on one input. That witness raised line L9 of `intent.toml`,
and `Clamp.lean` is the repair.
-/

/-- The first attempt: properties of the result, with no statement of which bound an
out-of-range value gives. -/
structure ClampHoleSpec (f : Int → Int → Int → Int) : Prop where
  in_range : ∀ v lo hi, lo ≤ hi → lo ≤ f v lo hi ∧ f v lo hi ≤ hi
  inside : ∀ v lo hi, lo ≤ v → v ≤ hi → f v lo hi = v
  idempotent : ∀ v lo hi, lo ≤ hi → f (f v lo hi) lo hi = f v lo hi

/-- A wrong implementation: every out-of-range value gives the upper bound. -/
def clampHi (v lo hi : Int) : Int :=
  if lo ≤ v ∧ v ≤ hi then v else hi

/-- The real `clamp` satisfies the first attempt. -/
theorem hole_real : ClampHoleSpec clamp where
  in_range := clamp_exists.in_range
  inside := clamp_exists.inside
  idempotent := clamp_exists.idempotent

/-- So does the wrong implementation. -/
theorem hole_hi : ClampHoleSpec clampHi where
  in_range := by
    intro v lo hi h
    unfold clampHi
    split <;> omega
  inside := by
    intro v lo hi h1 h2
    simp [clampHi, h1, h2]
  idempotent := by
    intro v lo hi h
    unfold clampHi
    split
    · rename_i hin
      simp
    · simp [h]

/-- And the two differ: below the range, one gives the lower bound and the other the upper. -/
theorem hole_differ : clamp (-1) 0 3 ≠ clampHi (-1) 0 3 := by
  decide

/-- The repaired spec excludes the wrong implementation (line L9). -/
theorem clampHi_excluded : ¬ ClampSpec clampHi := by
  intro h
  have := h.below (-1) 0 3 (by unfold InScope; decide) (by decide)
  revert this
  decide
