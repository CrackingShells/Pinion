# Contracts and clamp form files

**Goal**: Fix the shape of the three files a spec project carries (intent form, decision log, spec manifest) and fill them for the `clamp` example.
**Pre-conditions**:
- [ ] R02 "Contracts & Invariants" and R03 "Shape of a spec" read
**Success Gates**:
- ⬜ The three TOML files under `skills/formalizing-specs/assets/clamp/` parse with `tomllib` and use only fields named in the schemas
- ⬜ Every line born `open` is resolved by a decision that exists in `decisions.toml`; every line born `gate` is resolved by a decision or traces to the statement that closed it
- ⬜ The form keeps the lines that were inferred or open on the first pass, so the example shows a path and not only a result
**References**: [R02 §Contracts & Invariants](../../__reports__/formal_spec_driven_dev/00-intent_form_architecture_v0.md) — line and decision fields; [R03 §Contracts & Invariants](../../__reports__/formal_spec_driven_dev/00-spec_layer_and_gates_architecture_v0.md) — what a spec carries

## Step 1: The three schemas
**Goal**: State each file's fields, their allowed values and the reason each field exists.
**Implementation Logic**:
One markdown file per contract, each a field table plus the rules a script can check. `intent.schema.md`: `[[line]]` with `id`, `question` (Q1 to Q9), `zone` (`formal` or `rationale`), `text`, `origin` (`stated`, `inferred`, `open`, `gate`), `status` (`open`, `resolved`), optional `decision`, optional `traces_to`. Origin records how a line was born and never changes; status records whether it still blocks. `decisions.schema.md`: `[[decision]]` with `id`, `kind` (`ambiguity`, `freedom`, `assumption`, `spec-change`), `holder`, `justification` (required for every kind), `evidence` (required for `spec-change`), `taken`. `spec-manifest.schema.md`: `module`, `spec`, `model`, `existence`, then `uniqueness` or `freedom`, `files`, `axiom_exceptions`. These are the contract; the example only illustrates them, and each file says so.
**Deliverables**: `skills/formalizing-specs/assets/intent.schema.md` (fields `id`, `question`, `zone`, `text`, `origin`, `status`, `decision`, `traces_to`); `skills/formalizing-specs/assets/decisions.schema.md` (fields `id`, `kind`, `holder`, `justification`, `evidence`, `taken`); `skills/formalizing-specs/assets/spec-manifest.schema.md` (fields `module`, `spec`, `model`, `existence`, `uniqueness`, `freedom`, `files`, `axiom_exceptions`)
**Consistency Checks**: `d=skills/formalizing-specs/assets; grep -q 'traces_to' $d/intent.schema.md && grep -q 'spec-change' $d/decisions.schema.md && grep -q 'axiom_exceptions' $d/spec-manifest.schema.md` (expected: PASS)
**Commit**: `feat(formalizing-specs): define the intent, decision and manifest contracts`

## Step 2: The files filled for clamp
**Goal**: Give the example its form, its decisions and its manifest, with the first pass still visible.
**Implementation Logic**:
`intent.toml` answers the nine questions for the request "inside the range gives the number, below gives the lower bound, above gives the upper bound". Q1 is stated; Q2 and Q4 are inferred; Q3 has lines born `open` (which kind of number; what if the lower bound exceeds the upper) that are resolved by decisions; Q6, Q7, Q8 and Q9 are answered briefly. One line is born `gate`: the hole found when the three-theorem version failed to determine the function. `decisions.toml` records the number type as an `assumption`, the `lo ≤ hi` scope as an `ambiguity` resolved by the holder, each with a justification. `spec.toml` names `Clamp`, `ClampSpec`, `clamp`, `clamp_exists`, `clamp_unique` and lists `Clamp.lean` in `files`. The Lean file itself comes in the `clamp_lean` leaf.
**Deliverables**: `skills/formalizing-specs/assets/clamp/intent.toml` (lines for Q1 to Q9, origins `stated`, `inferred`, `open`, `gate`); `skills/formalizing-specs/assets/clamp/decisions.toml` (decisions of kind `assumption` and `ambiguity`); `skills/formalizing-specs/assets/clamp/spec.toml` (keys `module`, `spec`, `model`, `existence`, `uniqueness`, `files`)
**Consistency Checks**: `uv run python -c "import tomllib,pathlib as p; d=p.Path('skills/formalizing-specs/assets/clamp'); i=tomllib.loads((d/'intent.toml').read_text()); k={x['id'] for x in tomllib.loads((d/'decisions.toml').read_text())['decision']}; m=tomllib.loads((d/'spec.toml').read_text()); assert all(l['status']=='resolved' and l['decision'] in k for l in i['line'] if l['origin']=='open'); assert all(l['status']=='resolved' and (l.get('decision') in k or l.get('traces_to')) for l in i['line'] if l['origin']=='gate'); assert {'stated','inferred','open','gate'} <= {l['origin'] for l in i['line']}; assert m['uniqueness']=='clamp_unique'"` (expected: PASS)
**Commit**: `feat(formalizing-specs): fill the form, decisions and manifest for the clamp example`
