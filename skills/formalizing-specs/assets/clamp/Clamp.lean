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

/-- What is required of a candidate `f`, one field per case (lines L1 to L3). The signature
carries two more lines: the numbers are integers (L6), and the result depends on the three
arguments and nothing else (L11). `inside` needs no `InScope` hypothesis: its two premises
already imply it. -/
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
(line L13b). -/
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

/-! ## A non-witness

A plausible wrong implementation, and a proof that the spec rejects it. Without one, nothing
shows that the spec excludes anything. -/

/-- A wrong implementation: every out-of-range value gives the upper bound. -/
def clampHi (v lo hi : Int) : Int :=
  if lo ≤ v ∧ v ≤ hi then v else hi

/-- The spec excludes it (line L9). -/
theorem clampHi_excluded : ¬ ClampSpec clampHi := by
  intro h
  have := h.below (-1) 0 3 (by unfold InScope; decide) (by decide)
  revert this
  decide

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

/-- A non-theorem, stated as its refutation (line L5): "the result always equals the value"
does not follow from the spec. It is stated for every candidate, not for the model, because
the claim is about what the spec implies. -/
theorem ClampSpec.not_identity :
    ¬ ∀ f, ClampSpec f → ∀ v lo hi, InScope lo hi → f v lo hi = v := by
  intro h
  have := h clamp clamp_exists 5 0 3 (by unfold InScope; decide)
  simp [clamp] at this

/-- Out of scope the spec says nothing (line L7): a function that agrees with `clamp` in
scope and returns anything else on a reversed range still satisfies it. -/
theorem ClampSpec.silent_out_of_scope :
    ∃ f, ClampSpec f ∧ f 0 5 3 ≠ clamp 0 5 3 := by
  refine ⟨fun v lo hi => if lo ≤ hi then clamp v lo hi else 42, ⟨?_, ?_, ?_⟩, by decide⟩
  · intro v lo hi hs h
    have hs' : lo ≤ hi := hs
    simp only [hs', ite_true]
    exact clamp_exists.below v lo hi hs h
  · intro v lo hi h1 h2
    have hs' : lo ≤ hi := by omega
    simp only [hs', ite_true]
    exact clamp_exists.inside v lo hi h1 h2
  · intro v lo hi hs h
    have hs' : lo ≤ hi := hs
    simp only [hs', ite_true]
    exact clamp_exists.above v lo hi hs h
