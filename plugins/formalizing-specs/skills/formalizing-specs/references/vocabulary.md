# Reading Lean: the vocabulary

Open this when you have to read or review Lean statements and the keywords are unfamiliar. It
covers what is needed to read a spec. It does not teach proving.

## The idea in one paragraph

In Lean a statement is a type, and a proof of the statement is a value of that type. `2 + 2 =
4` is a type; a proof of it is a term Lean accepts as having that type. To check a proof Lean
type-checks the term, with a small trusted program called the kernel. Nothing is run and
nothing is sampled: a theorem that builds has been checked for every case its statement
covers.

## Keywords

| Keyword | What it introduces | What to check when reviewing |
|---|---|---|
| `def` | A definition: a function or a value, usually executable | That it means what its name says. Lean accepts any well-typed definition |
| `theorem` | A statement together with its proof | The statement. The proof is Lean's business |
| `structure` | A record of named fields. With `: Prop`, a bundle of statements that must all hold | Each field, and whether together they say enough |
| `inductive` | A type given by listing its constructors: its cases | Whether the cases are all the cases |
| `axiom` | A statement accepted without proof | Whether it is listed as an exception, why, and whether it could be a definition or a hypothesis |
| `sorry` | A placeholder that stands in for any proof | That none remains. A theorem "proved" with `sorry` is not proved |
| `example` | An unnamed theorem or definition, checked and discarded | Useful as a compiled check that something has a given type |
| `∀ x, P x` | For every `x`, `P x` | The quantifier's range: every value of the type, with only the stated hypotheses |
| `A → B` | If `A` then `B`; also the type of functions from `A` to `B` | That the hypotheses `A` can hold. If they cannot, the statement is true and empty |
| `¬ A` | `A` is false | |
| `∃ x, P x` | Some `x` satisfies `P` | |
| `by ...` | A proof written as tactics: instructions that build the proof term | Nothing. If it builds, the term was checked |

## When things are checked

Everything is checked when the file is built (`lake build`). There is no later stage. If the
build succeeds with no `sorry`, every theorem in it holds, relative to the definitions and to
the axioms it uses.

`#print axioms name` lists the axioms a theorem depends on. Three are standard and expected:
`propext`, `Classical.choice`, `Quot.sound`. `sorryAx` in the list means a `sorry` is somewhere
underneath, possibly in a lemma several steps away. Any other name is an `axiom` someone
declared.

## What a passing build does not tell you

- That the definitions match the intent. `def sorted` can define something that is not
  sortedness.
- That the statement is the one you wanted. A theorem with an extra hypothesis, a narrower
  quantifier, or a conclusion about the model where it should be about every candidate is
  proved and says less.
- That the hypotheses can be satisfied.
- That the spec says enough. That is what a uniqueness theorem is for (see
  [spec shapes](spec-shapes.md)).

Reading a spec therefore means reading statements and definitions, slowly, and skipping the
proofs.

## Reading a statement

Take it in three parts: what is quantified, under which hypotheses, with what conclusion.

```lean
theorem spec_unique {f g : Input → Output} (hf : Spec f) (hg : Spec g) :
    ∀ x, InScope x → f x = g x
```

For any two functions `f` and `g`; if both satisfy `Spec`; then for every `x` in scope they
give equal results. Ask of each part what would make the statement weaker than it looks: a
hypothesis nothing satisfies, a scope narrower than the form says, equality replaced by
something looser.

Names in braces `{...}` are arguments Lean infers. Names in parentheses `(...)` are given
explicitly. `hf : Spec f` reads "`hf` is a proof that `f` satisfies `Spec`".
