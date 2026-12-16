# Live probe P1-P8

**Goal**: Answer probes P1–P8 against the real Claude Code and Codex CLIs in throwaway homes, record each answer with its decision in a findings report, and leave no probe code or scratch state behind.
**Pre-conditions**:
- [ ] `codex --version` and `claude --version` run (expected `codex-cli 0.166.0`, `2.1.316 (Claude Code)`; record the actual versions)
- [ ] mtimes of `~/.claude/plugins/known_marketplaces.json` and `~/.codex/config.toml` recorded before any host command (a missing file is recorded as missing)
**Success Gates**:
- ⬜ `__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md` answers P1–P8, each with the exact commands, trimmed observed output, and the decision it feeds; P1's entry ends with the line `Codex half: A` or `Codex half: D`
- ⬜ the P5 entry gives, per host, the installed-tree path pattern under the throwaway home (e.g. `<CODEX_HOME>/plugins/cache/<market>/<plugin>/<version>/`), exact enough for `live_suite` to read a file from it without re-probing
- ⬜ the mtimes of `~/.claude/plugins/known_marketplaces.json` and `~/.codex/config.toml` are identical before and after (both values quoted in the report)
- ⬜ `git status --porcelain` lists only the findings report and `__reports__/marketplace_source_pinning/README.md`; no probe script is committed anywhere
- ⬜ every scratch dir and throwaway home the probe created is listed in the report and `ls` on each fails
**References**: [R01 §Test design, Probes](../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the eight questions and the decision each feeds
**References**: [R02 Observation §Evidence](../../__reports__/marketplace_source_pinning/00-observation_git_subdir_pins_installs_v0.md) — what was already observed downstream (do not re-prove it)
**References**: [R05 SKILL.md §4 Verify](../../skills/spawning-agent-plugins/SKILL.md) — the scratch-marketplace install oracle this probe generalizes

## Step 1: Probe both hosts and record the answers
**Goal**: One throwaway environment, eight answered questions, one findings report, nothing left over.
**Implementation Logic**:
This is a probe (designing-tests): scratch scripts outside the suite; the answers are kept, the scripts are deleted.
1. Setup, all under the session scratchpad in `probe/`: `homes/claude/`, `homes/codex/`, `upstream/`, `repo/`. Every claude command runs with `CLAUDE_CONFIG_DIR=probe/homes/claude`; every codex command with `CODEX_HOME=probe/homes/codex HOME=probe/homes/codex`. Echo the env before each host command and abort if a variable is empty. If Codex needs `[features] plugins = true`, write it only into the throwaway `CODEX_HOME/config.toml`.
2. `repo/`: a spec with two siblings `alpha` (`plugins/alpha`) and `beta` (`plugins/beta`), ecosystems `["claude","codex","agent-plugins"]`, `repository` `https://github.com/example-invalid/upstream`; each plugin gets `skills/<name>/SKILL.md` containing a unique token `SENTINEL-<uuid4>`. Run the worktree's `skills/spawning-agent-plugins/scripts/spawn_plugin.py spawn`, then hand-edit both marketplace files to the relative shapes (`"./plugins/alpha"`; `{"source": "local", "path": "./plugins/alpha"}`). `git init`, commit on branch `trial`, and make a bare clone `repo.git`. `upstream/`: the same tree with different sentinels, committed on `main`, bare clone `upstream.git`.
3. P1: `codex plugin marketplace add <abs repo>`, `codex plugin add alpha@<market>`; read the sentinel from the installed tree; P1 passes iff it equals `repo/`'s alpha sentinel. P3/P2: add from the bare repo at branch `trial` (Claude: `<abs repo.git>#trial` and `file://<abs repo.git>#trial`; Codex: `file://<abs repo.git> --ref trial` and the bare path) — record each form accepted or refused, verbatim error. P4: in a copy of `repo/`, set sources to `git-subdir` with `url` `file://<abs upstream.git>`; install in fresh throwaway homes; record which sentinel each host installs (upstream's means the pre-fix amber case is reproducible offline). P5: from the installs above. P6: copy `repo/` without `.agents/plugins/marketplace.json`, add it to Codex, record list and install outcome. P7: with no marketplace added, run `codex plugin marketplace list` with `cwd=repo/` and record whether the repo's own marketplace appears. P8: `claude plugin validate <repo>` on the relative tree and on a copy whose Claude marketplace is named `<x>-local`.
4. Write the report in the house report style (see the other files in that directory): per probe, question, commands, observed, answer, decision. Add a "Codex half" line under P1. Add the report's row to `__reports__/marketplace_source_pinning/README.md` (a `01-findings` row under Round 01). Remove every marketplace registered in the throwaway homes, delete `probe/`, re-check the real configs' mtimes.
**Deliverables**: `__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md` (sections P1–P8, `Codex half: A|D`, cleanup ledger); `__reports__/marketplace_source_pinning/README.md` (Round 01 row)
**Consistency Checks**: `grep -cE '^### P[1-8]' __reports__/marketplace_source_pinning/01-findings_live_probe_v0.md` prints 8 and `grep -cE '^Codex half: (A|D)$' __reports__/marketplace_source_pinning/01-findings_live_probe_v0.md` prints 1 (expected: PASS)
**Commit**: `docs(reports): record the live probe of marketplace sources`
