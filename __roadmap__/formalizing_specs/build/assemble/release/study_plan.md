# Candler study plan

**Goal**: Write the analysis plan for a Candler study of what the skill changes in an agent's spec work, and nothing more until Candler v0.22.0.
**Pre-conditions**:
- [ ] The file contracts are fixed (`contracts` is done), so the study can name what it grades
- [ ] The `designing-tests` science procedure and its `science-analysis-plan` reference read
- [ ] Candler's contract documents read at the checkout in `/Users/hacker/Documents/src/CrackingShells/Candler`; nothing in Candler is built or run
**Success Gates**:
- ⬜ `studies/formalizing-specs/analysis-plan.md` exists on branch `study/formalizing-specs-candler`
- ⬜ The integration branch has no `studies/` directory and the study branch is not merged into it
- ⬜ The plan has a pattern-of-outcomes table with a pattern that counts against the hypothesis
- ⬜ Every assumption that drives the number of runs is listed with who must agree it, and none is filled with a guess
- ⬜ The plan lists the probes that wait for Candler v0.22.0, each with the decision it feeds
- ⬜ No experiment file, grader, image or run exists
**References**: [R04 §Composition](../../../../../__reports__/formal_spec_driven_dev/00-skill_packaging_architecture_v0.md) — how the method relates to `designing-tests`; the starting design is given in this leaf

## Step 1: The analysis plan
**Goal**: Fix the question, the battery and what each outcome would mean, before any data.
**Implementation Logic**:
A subagent does the groundwork in its own worktree on the study branch: it reads Candler's experiment-file, suite-file, evaluator-protocol, evaluator-helper, plug-in-manifest and statistics documents and the dogfood findings, plus the `designing-tests` science references, and returns a draft plan and a list of what the documents do not settle. The author reviews the draft against the decisions taken, corrects it and commits it. Starting design: arms are skill present and skill absent; the unit is the run; tasks are a blocking factor, each with a planted ambiguity and each unlike `clamp` (stateful, a legitimate freedom, an under-specified request), plus one `clamp`-like positive control; the primary outcome is binary per run (the planted ambiguity was raised, not silently resolved); secondary outcomes are the gate runner's result, a hole found by a fixed reviewer procedure, and the spec copying `clamp`'s shape where it does not fit; the tests are Cochran–Mantel–Haenszel across tasks with a Newcombe interval and Holm across the battery, with anything Candler lacks written as our own Candler evaluator plug-in; known-truth runs on simulated outcome tables; sample size from a smallest effect of interest that the user agrees. Probes that wait for v0.22.0: how a skill-absent arm is expressed in one comparable job; whether Lean is usable inside the run container; which model endpoint works; whether the endpoint caches responses.
**Deliverables**: `studies/formalizing-specs/analysis-plan.md` on `study/formalizing-specs-candler` (sections: questions and hypotheses, pattern of outcomes, battery and validity conditions, protocol, known truth, sample size and budget, assumptions to agree, probes waiting for Candler v0.22.0, evolution log)
**Consistency Checks**: `git show study/formalizing-specs-candler:studies/formalizing-specs/analysis-plan.md | grep -qi 'pattern-of-outcomes' && ! test -d studies && ! git merge-base --is-ancestor study/formalizing-specs-candler HEAD` (expected: PASS)
**Commit**: `docs(study): plan the Candler study of formalizing-specs`
