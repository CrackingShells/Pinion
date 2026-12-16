# Downstream PR prep

**Goal**: Prepare, validate and stop before pushing a branch that gives `marcorusc/mcp-biomodelling-servers`' Codex marketplace entries sources relative to the checkout, with the PR text drafted for Eliott's review.
**Pre-conditions**:
- [ ] `relative_sources` merged into `claude/goofy-sanderson-b35566`
- [ ] `01-findings_live_probe_v0.md` states `Codex half: A` (under D, mark this leaf `blocked`: their Claude side is already relative, so there is nothing to fix)
**Success Gates**:
- ⬜ a scratch clone of `https://github.com/LittleCoinCoin/mcp-biomodelling-servers` (Eliott's fork) with remote `upstream` = `https://github.com/marcorusc/mcp-biomodelling-servers`, branch `fix/relative-codex-marketplace-sources` created from `upstream/main` (fetch only)
- ⬜ `git diff upstream/main --stat` touches only `.agents/plugins/marketplace.json`, plus any file of theirs that asserts the old shape (each one named and justified in the report); quoted
- ⬜ the integration branch's `check_plugin.py --root <clone>` prints `ok` with no pinning note; quoted
- ⬜ their own checks, if any (e.g. a release guard script or test suite found in the repo), pass; commands and output quoted, or "none found" with where you looked
- ⬜ live, in throwaway homes: `codex plugin marketplace add <clone>` and `codex plugin add <p>@<market>` for each of their plugins installs a tree whose `plugin.json` sha256 equals the clone's; the same through Claude Code for at least one plugin; quoted
- ⬜ nothing pushed: `git -C <clone> branch -r --contains HEAD` prints nothing; the PR title and body are written to `<clone>/.git/PR_BODY.md` (not committed) and quoted in the leaf report, in their repo's commit and PR style (read their log first)
- ⬜ leftovers: throwaway homes deleted; the clone kept only until the coordinator has the diff and body, then deleted (listed)
**References**: [R02 Observation §Location Map, downstream evidence](../../../../__reports__/marketplace_source_pinning/00-observation_git_subdir_pins_installs_v0.md) — what was hand-patched there and why
**References**: [R01 §Lane 1](../../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the shapes the generator now writes
**References**: [R06 Probe findings P1, P5](../../../../__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md) — the Codex half and the installed-tree path

## Step 1: Prepare and validate the downstream branch
**Goal**: A validated, unpushed branch and a drafted PR, ready for Eliott's OK.
**Implementation Logic**:
1. Clone into the scratchpad (read-only network use, the only one in this leaf). Read their `git log` for commit style and any release guard (the observation names `check_release.py` as a possible one).
2. Edit only the Codex entries: `{"source": "local", "path": "./plugins/<x>"}`, keeping `policy` and `category` as they are. Prefer re-running the merged generator only if their spec is in the repo and regeneration changes nothing else; otherwise edit by hand (append-only merge never rewrites entries).
3. Validate: the integration branch's checker, their own checks, and the live Codex (and one Claude) install comparing `plugin.json` hashes. Commit in the clone; write `.git/PR_BODY.md` explaining the failure from a fork or branch, the change, and how it was verified. Do not push. Hand the diff and body to the coordinator, who shows them to Eliott.
**Deliverables**: scratch clone branch `fix/relative-codex-marketplace-sources` (not pushed; `.agents/plugins/marketplace.json`); `<clone>/.git/PR_BODY.md` (PR title and body); leaf report quoting the diff, checks and live install
**Consistency Checks**: `git -C <clone> diff upstream/main --name-only` lists `.agents/plugins/marketplace.json` (expected: PASS)
**Commit**: `fix(plugins): give Codex marketplace entries sources relative to the checkout`
