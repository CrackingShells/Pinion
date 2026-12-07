# Formal-spec-driven development: how the approach differs

Note from a discussion on 2026-12-06/07. Status: argued, not yet tested on a project.

## The reference point: AWS Cedar

Cedar is the closest existing practice. It has:

- one product, with one spec;
- a Lean model hand-written by formal-methods experts;
- properties proved on the model;
- one production implementation (Rust), checked by differential random testing against the model.

It has no natural-language-to-spec step and no agents in the loop.

## What is different here

1. **A method, not a product.** The same workflow is applied across many projects.
2. **Agents author the spec.** The spec is written from natural language by agents, under
   delegated review. Ambiguities are resolved by whoever holds decision authority for the
   scope, and recorded as decisions.
3. **Several implementation languages.** One Lean spec, with Python, C++ and Rust
   implementations checked against it.
4. **The intent-to-spec step is treated as the main risk.** The checks aimed at it:
   - a uniqueness theorem (the properties determine the function), or a justified and
     declared freedom with its equivalence;
   - examples as corollaries of the spec, never as the spec;
   - a controlled natural language with an exact round trip to the formal statements;
   - double formalization and back-translation, on the foundational layer only.
5. **Enforcement is mechanical where possible.** Gates run by a script; the skill carries
   only the judgement parts.

## What is not new, and should be reused

The verification mechanics: Lean and its build tool, property-testing libraries, fuzzers,
Aeneas for Rust, and Cedar's differential-testing harness pattern.

## What is worth building

The thin layer that encodes the method: the gate scripts, the skill, and the
controlled-language fragment (after a time-boxed try of Grammatical Framework and
Verbose Lean).

## Other reference points mentioned

- Dafny: one verified source extracted to several languages.
- Verus: specs and proofs written inside Rust.
- MoonBit (1.0 RC, November 2026): a new language aimed at agents, with contracts and an
  experimental prover built in. Evidence that language design is moving this way.
