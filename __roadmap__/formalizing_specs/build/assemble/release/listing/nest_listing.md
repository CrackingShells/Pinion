# Nest listing

**Goal**: Prepare the marketplace entry for `formalizing-specs` in the Nest repository on a branch that is held until the Pinion release is on `main`.
**Pre-conditions**:
- [ ] `registration` is done, so `displayName`, `description` and the Codex category are final in Pinion's `plugin.spec.json`
- [ ] Nest's `README.md` section "Adding a plugin" read; the Nest checkout at `/Users/hacker/Documents/src/CrackingShells/Nest` is clean and on `main`
**Success Gates**:
- ⬜ Branch `feat/list-formalizing-specs` in Nest has one commit that adds the entry to both catalogues, in the same position, and one README row
- ⬜ The entry has no `version`, `ref` or `sha`, like its siblings
- ⬜ `claude plugin validate .` passes in Nest on that branch
- ⬜ Nest's `main` is unchanged and nothing is pushed; merging, pushing and the real install wait for the release and the user's word
**References**: [Pinion spec entry](../../../../../../plugin.spec.json) — the fields to copy

## Step 1: The held listing branch
**Goal**: Have the Nest change ready and checked, and not live.
**Implementation Logic**:
In Nest, on a new branch `feat/list-formalizing-specs`: add after `designing-tests`, in `.claude-plugin/marketplace.json` and in `.agents/plugins/marketplace.json`, an entry whose source is `git-subdir` with url `https://github.com/CrackingShells/Pinion.git` and path `plugins/formalizing-specs`; the Codex entry also carries the `policy` block its siblings have. Copy `displayName`, `description` and `category` from Pinion's spec; the description says "Alpha.", since Nest has no version field to carry it. Add the README table row after `designing-tests`. Run `claude plugin validate .`. Commit and stop: Nest's rule is that a plugin root must be on the source repository's default branch before the catalogue points at it. Return the checkout to `main`.
**Deliverables**: in Nest, `.claude-plugin/marketplace.json` (entry `formalizing-specs`); `.agents/plugins/marketplace.json` (entry `formalizing-specs`); `README.md` (row `formalizing-specs`)
**Consistency Checks**: `cd /Users/hacker/Documents/src/CrackingShells/Nest && git show feat/list-formalizing-specs:.claude-plugin/marketplace.json | grep -q 'plugins/formalizing-specs' && git show feat/list-formalizing-specs:.agents/plugins/marketplace.json | grep -q 'plugins/formalizing-specs' && test "$(git rev-parse main)" = "$(git rev-parse origin/main)"` (expected: PASS)
**Commit**: `feat(marketplace): list formalizing-specs from Pinion`
