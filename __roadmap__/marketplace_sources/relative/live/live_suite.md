# Live install suite

**Goal**: A kept, opt-in live guard G9 that drives the real Claude Code and Codex CLIs in throwaway homes and asserts that the bytes installed came from the checkout the marketplace was added from; seen red on the adadf59 scripts and green on lane 1.
**Pre-conditions**:
- [ ] `relative_sources` merged into `claude/goofy-sanderson-b35566` (`evals/conftest.py` exists with `spawn_into`, `run_git`, `SCRIPTS_DIR`)
- [x] `01-findings_live_probe_v0.md` answers, which this leaf builds on: Codex half A; P2/P3, neither host accepts an offline git-branch add, so G9 covers local-path adds only (the remote branch case is `fork_check`); P4, both hosts clone a `git-subdir` whose `url` is `file://<bare>` and install upstream's copy, so the red baseline is observable offline; P5, both hosts install to `<home>/plugins/cache/<market>/<plugin>/<version>/` (Codex prints it as `Installed plugin root:`, Claude records it as `installPath` in `<CLAUDE_CONFIG_DIR>/plugins/installed_plugins.json`)
**Success Gates**:
- ⬜ `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q -rs` (no `SPAWN_LIVE`) reports the live tests as skipped with a reason naming `SPAWN_LIVE`, and runs no host command
- ⬜ `SPAWN_LIVE=1 uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` passes on the leaf branch
- ⬜ `SPAWN_LIVE=1 SPAWN_SCRIPTS_DIR=<adadf59 export> uv run --with pytest pytest skills/spawning-agent-plugins/evals/test_live_install.py -q` fails every G9 row because the host installs the upstream fixture's sentinel instead of the checkout's, each message naming host, expected sentinel and found sentinel; output quoted in the Progress note
- ⬜ with one CLI removed from `PATH` (e.g. `env PATH=<PATH without ~/.local/bin> ...`), that host's rows skip with a reason naming the missing CLI rather than failing
- ⬜ mtimes of `~/.claude/plugins/known_marketplaces.json` and `~/.codex/config.toml` unchanged across all live runs (quoted)
- ⬜ leftovers: throwaway homes live under pytest's `tmp_path` and nothing remains under the scratchpad; `git status --porcelain` empty; `pytest -m confirm --collect-only` selects nothing; no second fixture module and no setup copy-pasted from `conftest.py`
**References**: [R01 §Test design (oracles, G9, trust boundary), §Code health](../../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the sentinel oracle, isolation rules, fixture consolidation
**References**: [R06 Probe findings](../../../../__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md) — host commands, accepted forms, installed-tree paths
**References**: [R04 designing-tests](../../../../skills/designing-tests/SKILL.md) — guards through the consumer's interface, deterministic, seen red

## Step 1: Host fixtures and guard G9
**Goal**: G9 exists, skips cleanly when it cannot run, and is red on the pre-fix scripts for the reason it names.
**Implementation Logic**:
1. Extend `evals/conftest.py` (never a second module): `live_hosts` gate (skip unless `SPAWN_LIVE=1`; per-host skip when `shutil.which` finds no `claude`/`codex`); `throwaway_homes(tmp_path) -> dict` (env with `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `HOME` under `tmp_path`, plus the Codex feature flag if P1 needed it, written only there); `host(name, *args, env, cwd) -> CompletedProcess` (one subprocess runner, timeout, captured output in failure messages); `sentinel_upstream(tmp_path) -> (url, dict[plugin, token])` (a bare repo, reached as `file://<path>`, holding the same plugin layout with its own sentinels: the stand-in for upstream); `sentinel_checkout(tmp_path, spec, repository) -> dict[plugin, token]` (reuses `spawn_into`; the spec sets `author` and `repository` = the upstream's `file://` URL, so pre-fix scripts pin to it; writes `SENTINEL-<uuid4>` into each plugin's `skills/<name>/SKILL.md`; commits via `run_git`); `installed_token(host, env, market, plugin) -> str | None` (reads `<tree>/skills/<plugin>/SKILL.md` under the P5 path, resolved from Codex's `Installed plugin root:` line or Claude's `installed_plugins.json`).
2. `evals/test_live_install.py`: G9 parameterized over host (Claude Code, Codex) for a local-path add, with a one-line comment citing `01-findings` P2/P3 for the omitted git-branch form. Assertion: the token found in the installed tree equals the checkout's token for every plugin. No logic in the test body beyond the table.
3. Run it red on `SPAWN_SCRIPTS_DIR=<adadf59 export>`, green on the branch; run the PATH-stripped skip check; quote all three.
**Deliverables**: `skills/spawning-agent-plugins/evals/conftest.py` (`live_hosts`, `throwaway_homes`, `host`, `sentinel_upstream`, `sentinel_checkout`, `installed_token`); `skills/spawning-agent-plugins/evals/test_live_install.py` (`test_same_repo_marketplace_installs_the_checkout`)
**Consistency Checks**: `SPAWN_LIVE=1 uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` (expected: PASS)
**Commit**: `test(spawning-agent-plugins): guard live installs from a same-repo marketplace`
