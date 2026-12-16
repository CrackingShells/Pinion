# Relative sibling sources

**Goal**: Same-repo marketplace entries (siblings and dev plugins, both ecosystems) resolve inside the checkout, the checker agrees and gives 1.1.0 repos a repair note, all guarded by G1–G3 seen red, with the shared fixture module in place for every later test leaf.
**Pre-conditions**:
- [x] `live_probe` done: `01-findings_live_probe_v0.md` states `Codex half: A`, so `_codex_source` returns `local` for siblings too and G1 keeps its Codex sibling rows
- [ ] pre-fix scripts exported: `git show adadf59:skills/spawning-agent-plugins/scripts/spawn_plugin.py` and `check_plugin.py` written into one scratch dir, for `SPAWN_SCRIPTS_DIR`
**Success Gates**:
- ⬜ G11 (added after `live_probe`, spec defect 1): fails on the adadf59 scripts and under M18 and M19; red output quoted
- ⬜ `COLGREP_MCP_ROOT=/Users/hacker/Documents/src/CrackingShells/colgrep-mcp uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` passes
- ⬜ G1 and G3's own-URL rows fail with `SPAWN_SCRIPTS_DIR=<adadf59 export>` (G2 and G3's cross-repo rows cannot: the old generator and checker agree by construction, and the old checker emits no notes; their seen-red evidence is mutations only, amended after the verifier's review), and each guard fails under every one of its named mutations (G1: M1–M4; G2: M5; G3: M6, M7), injected one at a time and reverted; every red output (test id plus its failure message) is quoted in the leaf's Progress note
- ⬜ confirm (run once, quoted, not kept): spawning `assets/examples/colgrep-mcp.spec.json`'s tree shape as a same-repo root plugin with the adadf59 scripts and with the new scripts gives byte-identical marketplace files
- ⬜ under Codex half A, `grep -nE '_git_clone_url|git-subdir' skills/spawning-agent-plugins/scripts/spawn_plugin.py` prints nothing; under D, it matches only inside `_codex_source`
- ⬜ `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q -m confirm --collect-only` selects no test
- ⬜ leftovers: `git status --porcelain` empty after the last commit; `git diff --stat adadf59..HEAD` lists only this leaf's deliverables and `plugins/spawning-agent-plugins/`; no `print(`/`breakpoint(`/`TODO` added in touched files; the adadf59 export and any scratch dir removed and listed
**References**: [R01 §Lane 1, §Test design (G1–G3), §Code health](../../../__reports__/marketplace_source_pinning/01-architecture_both_lanes_v0.md) — the change, the guard rows with their mutations, the consolidation rules
**References**: [R04 designing-tests, software-writing and software-false-safety](../../../skills/designing-tests/SKILL.md) — guard writing rules, independent oracles, the mutation check
**References**: [R02 Observation §Location Map](../../../__reports__/marketplace_source_pinning/00-observation_git_subdir_pins_installs_v0.md) — the functions involved (line numbers there are approximate now)

## Step 1: Shared fixtures and guards G1–G3, seen red
**Goal**: The guards exist first and fail on the pre-fix code for the right reason.
**Implementation Logic**:
1. Create `evals/conftest.py`, the one fixture module every test file in `evals/` shares (later leaves extend it; nothing is copy-pasted between test files). It resolves `SCRIPTS_DIR` from env `SPAWN_SCRIPTS_DIR` (default: this skill's `scripts/`) and puts it first on `sys.path` at import, so every test module, `test_regeneration.py` included, imports `spawn_plugin`/`check_plugin` from the selected dir. Every spec a fixture builds sets `author` (the probe found that Claude Code refuses an owner-less marketplace). It provides `spawn_into(tmp_path, spec) -> Path` (writes the spec, runs `spawn(load_spec(...), root, force=False, dry_run=False)`), `run_git(repo, *args) -> str`, `marketplace_entries(root, ecosystem) -> dict`, and the oracle `resolve_entry_dir(root, source) -> Path | None`, written by hand from the hosts' documented shapes (a `"./x"` string; a dict with `source` `local` and `path`; anything carrying `url` is not local), never by calling the checker's `_resolve_local_source_path`.
2. Create `evals/test_marketplace_sources.py` with G1 (parameterized rows: root, sibling, nested dev; claude and codex), G2, and G3 (rows: own URL, own URL + `.git`, own URL + trailing `/`, another repo's `url`+`path`) exactly as R01's guard table states. Names state the behavior; data tables only; failure messages name the input, expected and actual.
3. Run them with `SPAWN_SCRIPTS_DIR=<adadf59 export>` and on the current tree (still pre-fix): both red, for the reason each guard names. Quote the output.
**Deliverables**: `skills/spawning-agent-plugins/evals/conftest.py` (`SCRIPTS_DIR`, `spawn_into`, `run_git`, `marketplace_entries`, `resolve_entry_dir`); `skills/spawning-agent-plugins/evals/test_marketplace_sources.py` (`test_same_repo_entry_resolves_inside_the_checkout`, `test_checker_accepts_what_the_generator_writes`, `test_legacy_self_pinned_entry_is_a_note_not_a_problem`)
**Consistency Checks**: `uv run --with pytest pytest skills/spawning-agent-plugins/evals/test_marketplace_sources.py -q` (expected: FAIL)
**Commit**: `test(spawning-agent-plugins): guard same-repo marketplace sources`

## Step 2: Relative sources in the generator, agreement in the checker
**Goal**: G1–G3 green with the smallest consolidated change, and every named mutation seen turning a guard red.
**Implementation Logic**:
1. `spawn_plugin.py`: `_claude_source(dir_)` returns `"./"` or `f"./{dir_}"`; `_codex_source(dir_)` returns `{"source": "local", "path": "./" or f"./{dir_}"}` (under D: unchanged for siblings). Delete `_git_clone_url` and the now-unused `repository` parameters and arguments (both builders, dev entries included). Update docstrings to say why: a same-repo marketplace must resolve inside the checkout it was added from.
2. `check_plugin.py`: Codex `expected_kind = "local"` for root and siblings (under D: unchanged); a `git-subdir` entry still passes. Thread `notes` into `_collect_plugin_problems` and add the advisory: a `git-subdir` entry whose `url`, minus `.git` and a trailing `/`, equals the plugin's own `repository` (read from its manifest) goes to `notes`, naming the entry, the file and `traps.md#marketplace-source-pinning`. Reuse `_resolve_local_source_path` and `_source_matches`; add no second resolver.
3. Run the suite green. Then inject M1–M7 one at a time (R01 table), run, quote the red output, revert. Run the root-output confirm once and quote it.
4. `uv run tools/assemble_plugin.py spawning-agent-plugins`, include `plugins/spawning-agent-plugins/` in the commit.
**Deliverables**: `skills/spawning-agent-plugins/scripts/spawn_plugin.py` (`_claude_source`, `_codex_source`, `build_claude_marketplace`, `build_codex_marketplace`; `_git_clone_url` removed); `skills/spawning-agent-plugins/scripts/check_plugin.py` (`collect_problems`, `_collect_plugin_problems` with `notes`, the self-pinned advisory); `plugins/spawning-agent-plugins/` (re-assembled)
**Consistency Checks**: `COLGREP_MCP_ROOT=/Users/hacker/Documents/src/CrackingShells/colgrep-mcp uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` (expected: PASS)
**Commit**: `fix(spawning-agent-plugins): give sibling plugins marketplace sources relative to the checkout`

## Step 3: Document the shapes and the repair
**Goal**: The references say what the generator now writes, and 1.1.0 repos have a literal repair.
**Implementation Logic**:
1. `references/manifests.md`: add that Codex falls back to `.claude-plugin/marketplace.json` when `.agents/plugins/marketplace.json` is absent (observed with codex-cli 0.166.0, `01-findings` P6), while the generator keeps writing both. Rewrite the Codex marketplace paragraph and the "Marketplace `source` shapes, root vs. subdirectory" paragraph: root and siblings share one kind per ecosystem, only the path differs; why `git-subdir` is right for a hub catalogue and wrong for a same-repo marketplace.
2. `references/traps.md`: new entry `{#marketplace-source-pinning}` in the file's Symptom / Cause / Do shape. Symptom: listed, but installs fail or install upstream's copy from a fork, branch or local path. Do: a literal before/after JSON for both files and the checker note that flags them; say regeneration will not fix old entries (append-only merge).
3. `SKILL.md`: only if it still describes the sibling `git-subdir` shape anywhere. Re-assemble the plugin tree before committing.
**Deliverables**: `skills/spawning-agent-plugins/references/manifests.md` (Codex marketplace and source-shape paragraphs); `skills/spawning-agent-plugins/references/traps.md` (`#marketplace-source-pinning`); `plugins/spawning-agent-plugins/` (re-assembled)
**Consistency Checks**: `grep -c '{#marketplace-source-pinning}' skills/spawning-agent-plugins/references/traps.md` prints 1 and `uv run tools/quick_validate.py skills/spawning-agent-plugins` prints "Skill is valid!" (expected: PASS)
**Commit**: `docs(spawning-agent-plugins): document relative marketplace sources and the pinning repair`

## Step 4: A generated Claude marketplace always has an owner
**Goal**: Guard G11 green: the generator never writes a Claude marketplace without `owner`, and the checker reports an existing one without it.
**Implementation Logic**:
Added by the coordinator after `live_probe` (spec defect 1): a spec without `author` makes `build_claude_marketplace` omit `owner`, and Claude Code then refuses to add, validate or install the marketplace ("owner: Invalid input: expected object, received undefined"), with no warning from the generator. Codex accepts the same file, so only Claude users see it, and only at install time.
1. G11 in `evals/test_marketplace_sources.py`, two rows: the generator refuses (exits through `_die`, writes nothing) when it would write a Claude marketplace and the spec has no `author.name`; the checker reports a `.claude-plugin/marketplace.json` lacking an `owner` object with a `name` as a problem. Mutations: M18 the generator writes the file without `owner`; M19 the checker stays silent. See it red on the adadf59 export and under each mutation; quote.
2. Generator: refuse in the one place that decides to write the Claude marketplace (inside or right before `build_claude_marketplace`, never duplicated per mode, so lane 2's local marketplace inherits it), with a message saying Claude Code refuses a marketplace without `owner` and to set `author` in the spec. Checker: one rule next to the existing Claude marketplace checks. `manifests.md`: one sentence where the Claude marketplace fields are listed.
3. Re-assemble the plugin tree before committing.
**Deliverables**: `skills/spawning-agent-plugins/evals/test_marketplace_sources.py` (`test_claude_marketplace_always_has_an_owner`); `skills/spawning-agent-plugins/scripts/spawn_plugin.py` (owner refusal); `skills/spawning-agent-plugins/scripts/check_plugin.py` (owner rule); `skills/spawning-agent-plugins/references/manifests.md` (one sentence); `plugins/spawning-agent-plugins/` (re-assembled)
**Consistency Checks**: `COLGREP_MCP_ROOT=/Users/hacker/Documents/src/CrackingShells/colgrep-mcp uv run --with pytest pytest skills/spawning-agent-plugins/evals -q` (expected: PASS)
**Commit**: `fix(spawning-agent-plugins): refuse to write a Claude marketplace without an owner`
