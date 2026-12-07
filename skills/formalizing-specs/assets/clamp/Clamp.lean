/-!
# Clamp: a spec that determines its function

Request: "Clamp a number to a range: inside the range gives the number, below gives the
lower bound, above gives the upper bound."

The spec is a predicate over a candidate implementation. Two theorems tie it down:
`clamp_exists` shows that some function satisfies it, and `clamp_unique` shows that any two
functions satisfying it agree on every input in scope. Together they say the spec leaves
nothing undecided in scope.

Form lines are in `intent.toml`; the choices the request did not make are in `decisions.toml`.
-/

/-- A range is in scope when its lower bound does not exceed its upper bound (decision D2). -/
def InScope (lo hi : Int) : Prop := lo ≤ hi

/-- What is required of a candidate `f`, one field per case (lines L1 to L3). -/
structure ClampSpec (f : Int → Int → Int → Int) : Prop where
  below : ∀ v lo hi, InScope lo hi → v < lo → f v lo hi = lo
  inside : ∀ v lo hi, lo ≤ v → v ≤ hi → f v lo hi = v
  above : ∀ v lo hi, InScope lo hi → hi < v → f v lo hi = hi

/-- The model: an executable definition. -/
def clamp (v lo hi : Int) : Int :=
  if v < lo then lo else if hi < v then hi else v

/-- Existence: the model satisfies the spec, so the spec can be satisfied (line L8). -/
theorem clamp_exists : ClampSpec clamp where
  below := by
    intro v lo hi _ h
    simp [clamp, h]
  inside := by
    intro v lo hi h1 h2
    unfold clamp
    split
    · omega
    · split
      · omega
      · rfl
  above := by
    intro v lo hi hs h
    unfold InScope at hs
    unfold clamp
    split
    · omega
    · rfl

/-- Uniqueness: two candidates that satisfy the spec agree on every input in scope
(lines L9 and L13). -/
theorem clamp_unique {f g : Int → Int → Int → Int} (hf : ClampSpec f) (hg : ClampSpec g) :
    ∀ v lo hi, InScope lo hi → f v lo hi = g v lo hi := by
  intro v lo hi hs
  by_cases h1 : v < lo
  · rw [hf.below v lo hi hs h1, hg.below v lo hi hs h1]
  · by_cases h2 : hi < v
    · rw [hf.above v lo hi hs h2, hg.above v lo hi hs h2]
    · have a : lo ≤ v := by omega
      have b : v ≤ hi := by omega
      rw [hf.inside v lo hi a b, hg.inside v lo hi a b]

/-! ## Consequences

Statements the spec must imply. They are proved from `ClampSpec` alone, for any candidate,
so they test the spec and not the model. -/

/-- The result is inside the range (line L4). -/
theorem ClampSpec.in_range {f : Int → Int → Int → Int} (h : ClampSpec f) :
    ∀ v lo hi, InScope lo hi → lo ≤ f v lo hi ∧ f v lo hi ≤ hi := by
  intro v lo hi hs
  have hs' : lo ≤ hi := hs
  by_cases h1 : v < lo
  · rw [h.below v lo hi hs h1]; omega
  · by_cases h2 : hi < v
    · rw [h.above v lo hi hs h2]; omega
    · rw [h.inside v lo hi (by omega) (by omega)]; omega

/-- Clamping an already clamped value changes nothing (line L12). -/
theorem ClampSpec.idempotent {f : Int → Int → Int → Int} (h : ClampSpec f) :
    ∀ v lo hi, InScope lo hi → f (f v lo hi) lo hi = f v lo hi := by
  intro v lo hi hs
  have r := h.in_range v lo hi hs
  exact h.inside (f v lo hi) lo hi r.1 r.2

/-- A non-theorem, stated as its refutation: the result does not always equal the value
(line L5). A spec from which "always returns `v`" followed would be wrong. -/
theorem clamp_not_identity : ¬ ∀ v lo hi, clamp v lo hi = v := by
  intro h
  have := h 5 0 3
  simp [clamp] at this
