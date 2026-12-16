# Pinion dogfood

**Goal**: Pinion's own spec opts into the local marketplace; after regeneration all four Pinion plugins install from the worktree in Claude Code and Codex, and nothing new is tracked by git.
**Pre-conditions**:
- [ ] `local_marketplace` merged into `claude/goofy-sanderson-b35566`
**Success Gates**:
- ⬜ `plugin.spec.json`'s `marketplace` is `{"hub": "https://github.com/CrackingShells/Nest", "local": true}`; after `uv run skills/spawning-agent-plugins/scripts/spawn_plugin.py --root . spawn --spec plugin.spec.json`, `git status --porcelain` lists only `plugin.spec.json` and `.gitignore`; quoted
- ⬜ `git check-ignore -v .claude-plugin/marketplace.json .agents/plugins/marketplace.json` names a `.gitignore` line for each; `git ls-files .claude-plugin/marketplace.json .agents/plugins/marketplace.json` prints nothing
- ⬜ `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` prints `ok`; `claude plugin validate .` result recorded (expected per probe P8)
- ⬜ live trial in throwaway homes: Claude Code and Codex each add the worktree root and install all four plugins from `pinion-local`; each installed `SKILL.md` has the same sha256 as the worktree's; recorded in `__reports__/marketplace_source_pinning/02-findings_pinion_dogfood_v0.md`
- ⬜ mtimes of the real host configs unchanged (quoted); throwaway homes deleted; the generated local marketplace files may stay (they are gitignored and useful), and the report says so
**References**: [R01 §Verification, Dogfooded Pinion](../../../../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the gates this leaf proves
**References**: [R05 SKILL.md, Test a checkout](../../../../../../skills/spawning-agent-plugins/SKILL.md) — follow the documented commands as written; any mismatch is a finding

## Step 1: Opt Pinion in and install its checkout
**Goal**: The feature used for real on the repo that ships it.
**Implementation Logic**:
1. Add `"local": true` to `plugin.spec.json`'s `marketplace`; run the generator from the skill as its docs say; check `git status`, `git check-ignore`, `git ls-files`, the checker and `claude plugin validate`.
2. Follow SKILL.md's "Test a checkout" commands literally in throwaway homes for both hosts; compare installed `SKILL.md` hashes with the worktree's. A command in the docs that does not work as written is a finding for the coordinator, not something to work around silently.
3. Write the findings report; commit the spec and `.gitignore` change and the report separately.
**Deliverables**: `plugin.spec.json` (`marketplace.local`); `.gitignore` (local marketplace block); `__reports__/marketplace_source_pinning/02-findings_pinion_dogfood_v0.md`
**Consistency Checks**: `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` (expected: PASS)
**Commit**: `build(plugin): opt Pinion into the local dev marketplace`
