# Opt-in local marketplace

**Goal**: A hub-mode spec with `"marketplace": {"hub": "...", "local": true}` gets a gitignored `<name>-local` marketplace pair with relative sources that installs the checkout in each host; `spawn` never overwrites a tracked marketplace and the checker flags one; guarded by G4–G8 and live G10, all seen red.
**Pre-conditions**:
- [ ] `live_suite` merged into `claude/goofy-sanderson-b35566` (`evals/conftest.py` has the live fixtures; `evals/test_live_install.py` exists)
- [x] `01-findings_live_probe_v0.md` answers used here: P7, Codex does not pick up a project-local `.agents/plugins/marketplace.json` on its own (`marketplace add ./` is required); P8, `claude plugin validate` passes a `-local` marketplace and it installs
**Success Gates**:
- ⬜ `COLGREP_MCP_ROOT=/Users/hacker/Documents/src/CrackingShells/colgrep-mcp uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` passes, and with `SPAWN_LIVE=1` too (G10 included)
- ⬜ every G4–G8 row that describes new behavior fails with `SPAWN_SCRIPTS_DIR=<adadf59 export>` (rows describing behavior 1.1.0 already had, such as G4's `local`-absent row and G7, pass there by construction and are seen red by mutation only, as with G2 in lane 1), and every guard fails under each of its named mutations (G4: M8–M11; G5: M12–M14; G6: M15; G7: M16; G8: M17), injected one at a time and reverted; G10 fails on the adadf59 scripts (no file written); every red output quoted in the Progress note
- ⬜ consolidation: `grep -nE '^def (build_\w*marketplace|_claude_source|_codex_source)' skills/spawning-agent-plugins/scripts/spawn_plugin.py` prints exactly the four existing functions; `grep -n 'subprocess' skills/spawning-agent-plugins/scripts/spawn_plugin.py` prints nothing (the one git wrapper `_git` now lives in `check_plugin.py`, imported by `spawn_plugin.py`)
- ⬜ `uv run tools/quick_validate.py skills/spawning-agent-plugins` prints "Skill is valid!"; `pytest -m confirm --collect-only` selects nothing
- ⬜ real configs: `grep` finds no fixture marketplace, plugin or temp path in `~/.claude/plugins/known_marketplaces.json`, `~/.claude/plugins/installed_plugins.json` or `~/.codex/config.toml` after the last live run (mtimes recorded for the record only: Claude Code's auto-update rewrites the first)
- ⬜ leftovers: `git status --porcelain` empty after the last commit; `git diff --stat <base>..HEAD` lists only this leaf's deliverables and `plugins/spawning-agent-plugins/`; no `print(`/`breakpoint(`/`TODO` added; scratch dirs removed and listed
**References**: [R01 §Lane 2, §Test design (G4–G8, G10), §Code health](../../../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the design, guard rows with mutations, the one-git-wrapper rule
**References**: [R06 Probe findings P7, P8](../../../../../__reports__/marketplace_source_pinning/01-findings_live_probe_v0.md) — host behavior the docs must state
**References**: [R05 traps.md #marketplace-name-collision](../../../../../skills/spawning-agent-plugins/references/traps.md) — why the local name must never equal the hub's

## Step 1: Guards G4–G8, seen red
**Goal**: The lane 2 guards exist first, in the shared test layout, and fail on the pre-fix code.
**Implementation Logic**:
1. Add G4–G8 to `evals/test_marketplace_sources.py` (or a new `evals/test_local_marketplace.py` if the file would mix two consumers; either way only `conftest.py` holds fixtures). Rows exactly as R01's table states. G5 uses `git check-ignore` in a real temp repo as its oracle, never a string match on `.gitignore`. G7 hashes every file under the temp root before and after `--dry-run`.
2. Run red on the adadf59 export and on the current tree; quote.
**Deliverables**: `skills/spawning-agent-plugins/evals/test_marketplace_sources.py` or `test_local_marketplace.py` (`test_hub_marketplace_output_follows_local`, `test_local_marketplace_paths_are_git_ignored`, `test_spawn_refuses_to_overwrite_a_tracked_marketplace`, `test_dry_run_writes_nothing`, `test_checker_flags_a_tracked_local_marketplace`)
**Consistency Checks**: `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q -k "local or dry_run or tracked"` (expected: FAIL)
**Commit**: `test(spawning-agent-plugins): guard the hub-mode local marketplace`

## Step 2: Spec key, generation, .gitignore and the tracked-file refusal
**Goal**: G4–G7 green through the existing builders, with one git wrapper.
**Implementation Logic**:
1. Move `_git` from `spawn_plugin.py` into `check_plugin.py` (spawn_plugin already imports `PORTABLE_EVENTS`/`event_file_stem` from there at module level, so no cycle) and add next to it `git_tracked(root, rel) -> bool | None` (None when `root` is not a git work tree or git is missing). `spawn_plugin.py` imports both; its existing callers of `_git` keep working.
2. `load_spec`: accept `marketplace.local` (bool); reject it without `marketplace.hub` with a message naming `marketplace.hub`.
3. `spawn()`: in hub mode with `local` true, build both files with `build_claude_marketplace` / `build_codex_marketplace` and a name override `f"{spec['name']}-local"` (Codex `interface.displayName` gets " (local)"); always regenerate them (`put` with overwrite for these two derived, gitignored files), never `merge_marketplace`. Before writing, if `git_tracked` is True for either path, `_die` with a message naming the tracked file and `traps.md#hub-branch-testing`; write nothing.
4. `.gitignore`: ensure both paths are listed under the comment `# spawning-agent-plugins: local dev marketplace (hub mode)`; idempotent; handles a missing file and a missing trailing newline; skipped under `--dry-run` (reported in the dry-run output instead).
5. Suite green; inject M8–M16 one at a time, quote red, revert. Re-assemble the plugin tree before committing.
**Deliverables**: `skills/spawning-agent-plugins/scripts/check_plugin.py` (`_git`, `git_tracked`); `skills/spawning-agent-plugins/scripts/spawn_plugin.py` (`load_spec`, `spawn`, the `.gitignore` helper; `_git` removed and imported); `plugins/spawning-agent-plugins/` (re-assembled)
**Consistency Checks**: `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q -k "follows_local or git_ignored or overwrite or dry_run"` (expected: PASS)
**Commit**: `feat(spawning-agent-plugins): write an opt-in gitignored local marketplace in hub mode`

## Step 3: The checker refuses a tracked local marketplace
**Goal**: G8 green: a hub-mode repo that tracks either marketplace file is reported as a problem.
**Implementation Logic**:
1. In `collect_problems`, when the spec (if given) is in hub mode, or when no spec is given and a marketplace file exists, use `git_tracked`: a tracked file is a problem ("would publish a second marketplace beside the hub"), naming the file; `None` (no git) adds a note instead. With `--spec` and `local: true`, the files must exist, be named `-local`, and pass the same per-entry source checks as lane 1 (reuse them; no parallel check).
2. Suite green; inject M17, quote red, revert. Re-assemble before committing.
**Deliverables**: `skills/spawning-agent-plugins/scripts/check_plugin.py` (`collect_problems` hub-mode local marketplace rule); `plugins/spawning-agent-plugins/` (re-assembled)
**Consistency Checks**: `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` (expected: PASS)
**Commit**: `feat(spawning-agent-plugins): report a tracked local marketplace in hub mode`

## Step 4: Live guard G10
**Goal**: A hub+local scratch repo installs the checkout in each host, through the existing live fixtures.
**Implementation Logic**:
1. Add G10 to `evals/test_live_install.py`, reusing `sentinel_checkout`, `throwaway_homes`, `host`, `installed_token` (extend `sentinel_checkout` with a spec parameter if needed; no copy). Rows: host × layout (siblings; siblings + dev). Assertion: every plugin's installed token equals the checkout's, marketplace name `<name>-local`.
2. Red on the adadf59 export, green on the branch; quote both.
**Deliverables**: `skills/spawning-agent-plugins/evals/test_live_install.py` (`test_local_marketplace_installs_the_checkout`)
**Consistency Checks**: `SPAWN_LIVE=1 uv run --with pytest pytest skills/spawning-agent-plugins/evals/test_live_install.py -q` (expected: PASS)
**Commit**: `test(spawning-agent-plugins): guard live installs from the local marketplace`

## Step 5: Document testing a checkout in hub mode
**Goal**: A maintainer reading the skill knows how to install a checkout in every client, and why the local pair is gitignored.
**Implementation Logic**:
1. `SKILL.md`: the layout block gets the two files as `[hub mode: only with marketplace.local, gitignored]`; the decision table gets a `local` row; a short "Test a checkout" passage gives three routes: Claude Code and Codex `marketplace add ./` then install `<plugin>@<name>-local`; Agent Plugins clients load the plugin directory directly (Agent Plugins 1.0 §11.1), no marketplace needed; Claude Code alone can use `--plugin-dir`. State P7's answer: neither host picks the local pair up on its own; `marketplace add ./` is the step.
2. `references/manifests.md`: the local pair's shape and name. `references/traps.md`: new `{#hub-branch-testing}` entry (symptom: no way to install a branch through the hub; cause: hub entries follow each repo's default branch; do: `marketplace.local`, and never commit the pair).
3. `scripts/spawn_plugin.py`'s module docstring repeats the layout block (it is the `--help` text): annotate the two marketplace lines the same way.
4. Re-assemble before committing.
**Deliverables**: `skills/spawning-agent-plugins/SKILL.md` (layout block, decision row, "Test a checkout"); `skills/spawning-agent-plugins/scripts/spawn_plugin.py` (module docstring layout); `skills/spawning-agent-plugins/references/manifests.md` (local pair); `skills/spawning-agent-plugins/references/traps.md` (`#hub-branch-testing`); `plugins/spawning-agent-plugins/` (re-assembled)
**Consistency Checks**: `grep -c '{#hub-branch-testing}' skills/spawning-agent-plugins/references/traps.md` prints 1 and `uv run tools/quick_validate.py skills/spawning-agent-plugins` prints "Skill is valid!" (expected: PASS)
**Commit**: `docs(spawning-agent-plugins): document testing a checkout in hub mode`
