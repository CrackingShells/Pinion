# Marketplace sources, both lanes — Architecture (v0)

Date: 2026-12-16. Approved by Eliott in plan mode on 2026-12-16. This is the approved plan, kept
verbatim apart from the roadmap tree (re-levelled at authoring, see the note below it). Round 00 of
this topic holds the observation, the first architecture and the first test definition; where they
differ from this document, this document wins.


## Context

`spawning-agent-plugins` 1.1.0 gives every `plugins[]` sibling a marketplace `source` of
`git-subdir` + the spec's `repository` URL. That shape was copied in `52e77ef` from Nest's
hand-written hub catalogue, where naming another repo is correct. In a **same-repo**
marketplace it pins installs to upstream's default branch. Installing from a fork, a branch or a
local checkout then fails before merge, and after merge it silently installs upstream's copy.
Two downstream repos (`mcp-biomodelling-servers`, `MCP_Hackaton`) hand-patched their Claude
files. Evidence and design: `__reports__/marketplace_source_pinning/` (round 00).

Our own repos are all in **hub mode** (Nest owns `cracking-shells`) and write no marketplace.
Their real gap is that **you can't install a branch through Nest**. Murmuration's
hand-written, gitignored `murmuration-local` marketplace is the working precedent.

Agent Plugins 1.0 defines the package only, plus §11.1: a client "can load a plugin from a
directory path". Marketplaces are per host: `.claude-plugin/marketplace.json` for Claude Code
(VS Code reads it too), and the fixed path `.agents/plugins/marketplace.json` for Codex.

**Outcome:** the generator and checker stop pinning siblings (lane 1). Hub-mode repos can opt
in to a gitignored `<name>-local` marketplace pair (lane 2). Pinion uses lane 2 on itself,
`mcp-biomodelling-servers` gets a PR, and the skill ships as 1.2.0.

**This touches public bootstrapping**, meaning generated files other people commit and hosts
install. So nothing reaches `origin` until thorough local trials in throwaway homes pass, and
every guard has been seen red against the pre-fix code. Tests follow `/designing-tests`
(software), adapted below to infrastructure, where the consumer is a host installer reading
files we generate.

**Decisions taken (Eliott, 2026-12-16):**
- Lane 2 is an opt-in spec key, `"marketplace": {"hub": "...", "local": true}`.
- Live checks run locally in throwaway homes, plus one fork-branch install that Eliott does himself.
- The downstream PR is the last leaf, pushed only after Eliott OKs the diff.
- Lane 2 is dogfooded on Pinion.

## Where the work happens

- Worktree `/Users/hacker/Documents/tmp/claude-worktrees/Pinion/busy-jennings-72e1aa`, integration branch `claude/goofy-sanderson-b35566`, based on `origin/main` `adadf59`. The local `main` checkout is 29 commits behind: never base work on it.
- Edit only `skills/spawning-agent-plugins/`. The pre-commit hook re-assembles `plugins/…` and `dist/`.
- Never hand-edit `CHANGELOG.md` or the version: semantic-release writes both from commit types on `main`.
- Python is stdlib-only. Fast suite: `uv run --with pytest pytest skills/spawning-agent-plugins/evals -q`. Live suite: the same command with `SPAWN_LIVE=1`. There is no mamba environment.
- The pre-fix code for seen-red runs is `git show adadf59:skills/spawning-agent-plugins/scripts/<f>`, exported to a scratch dir. Never use `git stash`.

## Lane 1: relative sibling sources (same-repo mode)

`scripts/spawn_plugin.py`
- `_claude_source(dir_)` returns `"./"` or `f"./{dir_}"`.
- `_codex_source(dir_)` returns `{"source": "local", "path": "./" | f"./{dir_}"}`, only if probe P1 passes. Otherwise it stays `git-subdir`, and the docs say Codex installs track upstream (option D).
- Delete `_git_clone_url` and the `repository` parameters, and update the callers in `build_claude_marketplace` (dev entries too) and `build_codex_marketplace`.
- `merge_marketplace` stays append-only.

`scripts/check_plugin.py`
- In `_collect_plugin_problems`, set Codex `expected_kind = "local"` for all entries, and keep accepting `git-subdir`.
- Add an advisory to `notes`, not `problems`, threaded into `_collect_plugin_problems`: a `git-subdir` entry whose `url` (minus `.git` and a trailing `/`) equals the plugin's own `repository` pins installs, so point to `traps.md#marketplace-source-pinning`.
- Reuse `_resolve_local_source_path` and `_source_matches`.

Docs: `references/manifests.md` (around l.160 and l.262) and a new `references/traps.md#marketplace-source-pinning` with a literal repair instruction. The `trial_matrix` leaf runs that instruction as written on a 1.1.0-spawned repo.

## Lane 2: opt-in local dev marketplace (hub mode)

- `load_spec`: accept a bool `marketplace.local`, and reject `local` without `hub`.
- `spawn()`: in hub mode with `local: true`, write both files using the lane 1 builders, named `f"{spec['name']}-local"` (Codex displayName "`<x>` (local)").
  - Always regenerate them, since they're derived from the spec and gitignored.
  - Refuse (`_die`) when either path is tracked by git.
- `.gitignore`: append both paths idempotently under a marked comment, create the file if it's absent, and skip in `--dry-run`.
- `check_plugin.py`: a git-tracked local marketplace in hub mode is a problem. With `--spec` and `local: true`, the files must exist, be named `-local`, and use relative sources. Without git, record a note.
- Docs:
  - `SKILL.md`: layout block, decision table row, and a "test a checkout" passage with three routes: `marketplace add ./` for Claude Code and Codex, the plugin directory for Agent Plugins clients (§11.1), `--plugin-dir` for Claude Code alone.
  - `manifests.md`.
  - `traps.md#hub-branch-testing`.

## Test design (designing-tests, software, adapted to infrastructure)

**Consumers, meaning who is hurt if a behavior breaks:**
1. A host installer (Claude Code, Codex) reading the generated marketplace. This seam is the cornerstone.
2. A contributor installing from a fork, a branch or a checkout.
3. A maintainer running `spawn` on a repo: the files written, `.gitignore`, the git index.
4. A checker user reading the exit status and notes.
5. The hub and the public: nothing may get published beside Nest.

**Trust boundary:**
- Real: our generator and checker, the filesystem, `git` (subprocess, in temp repos), and in the live suite the real `claude` (2.1.316) and `codex` (0.166.0) CLIs.
- Faked: nothing of ours. There are no mocks of project code.
- Isolation: every host runs with `CLAUDE_CONFIG_DIR`, `CODEX_HOME` and `HOME` set to temp dirs under the session scratchpad, deleted on finish. The real `~/.claude` and `~/.codex` are never touched. The default suite is offline, and only Eliott's fork check uses the network.

**Oracles, derived independently of the code:**
- A **sentinel**: each scratch checkout writes a unique token into each plugin's `SKILL.md`. A live guard asserts that the token found in the host's installed tree equals the token of the checkout the marketplace was added from. That is the actual behavior, "the bytes installed came from this checkout", not a source-string shape.
- **`git check-ignore`** as the oracle for `.gitignore`, never a string match on its lines.
- **Directory resolution** as a property: a source, resolved against the marketplace root, lands on a directory holding that plugin's own manifest, stays inside the checkout (no `..`, starts with `./`), and names no URL.

**Probes** (leaf `live_probe`): scratch scripts outside the suite. Answers go in `01-findings`, then the scripts are deleted.

| # | Question | Decision it feeds |
|---|---|---|
| P1 | Does Codex install a `{"source":"local","path":"./plugins/x"}` sibling from a local-path marketplace? | Codex half ships (A) or stays `git-subdir` (D) |
| P2 | Does Codex add a marketplace from a local git URL with `--ref` (`file://`, or a bare repo)? | Whether the live suite can observe the branch case offline for Codex |
| P3 | Does Claude Code add one from a local git path with `#ref`? | The same, for Claude |
| P4 | Do both hosts clone a `git-subdir` whose `url` is `file://`? | Whether the pre-fix amber case (installs upstream's copy) can be reproduced offline as the live guard's red baseline |
| P5 | Where does each host put the installed tree under the throwaway home? | Where the sentinel assertion reads |
| P6 | Does Codex fall back to a Claude-only marketplace file? | One doc sentence |
| P7 | Does Codex auto-discover a project-local `.agents/plugins/marketplace.json` from cwd? | Lane 2 docs, and whether a gitignored file silently appears for maintainers |
| P8 | Does `claude plugin validate .` accept relative sibling sources and a `-local` marketplace? | Whether `validate` stays in the verify steps |

**Guards: the only tests that stay in the suite.** A test is kept only if a consumer relies on the behavior for as long as it stands, and it catches a bug no other kept test catches. Each guard below has its scope, the consumer that justifies it, and the plausible bug (mutation) that must turn it red. "Seen red" means red on `adadf59` code or under the named mutation, with the red output quoted in the leaf report.

| Id | Behavior (consumer) | Scope | Mutation that must turn it red |
|---|---|---|---|
| G1 | Every same-repo entry resolves inside the checkout to its own plugin dir and names no URL (host installer, contributor). Rows: root, sibling, nested dev, in both ecosystems | integration: `spawn` into a temp dir, read the written files | M1 revert to `git-subdir`; M2 Codex sibling path collapses to `"./"`; M3 path lacks `./`; M4 dev entry still pinned |
| G2 | The checker reports no problems on a tree the generator just wrote (maintainer: the two tools must agree) | integration via `collect_problems` | M5 checker still demands `git-subdir` |
| G3 | A legacy self-URL `git-subdir` entry is a note, never a problem; a hub-shaped cross-repo `url`+`path` entry gets no note (owners of 1.1.0 repos, which never self-heal; hub catalogues). Rows: own URL with or without `.git` and trailing `/`; another repo | integration | M6 advisory lands in `problems`; M7 advisory fires on any `git-subdir` |
| G4 | The hub-mode marketplace output follows `local` (maintainer, hub). Rows: `local: true` writes both files named `<name>-local`, never the hub's name; `local` absent writes nothing and leaves `.gitignore` alone; after a plugin is removed from the spec, regenerating drops its entry | integration | M8 key ignored; M9 hub name reused; M10 written by default; M11 merged instead of regenerated |
| G5 | Both local paths are ignored per `git check-ignore`, idempotently (public: nothing published beside Nest). Rows: fresh repo; second run leaves `.gitignore` byte-identical; `.gitignore` without a trailing newline | integration, real git | M12 appended twice; M13 unanchored or misspelt pattern; M14 joined onto the last line |
| G6 | `spawn` refuses, writing nothing, when either local path is git-tracked (maintainer: a committed marketplace is never overwritten). Rows: Claude file tracked; Codex file tracked | integration, real git | M15 only one file checked |
| G7 | `--dry-run` writes nothing, `.gitignore` included (maintainer). Rows: same-repo multi-plugin; hub+local | integration, tree hash before and after | M16 `.gitignore` written in dry run |
| G8 | The checker reports a git-tracked local marketplace in hub mode as a problem (public, hub) | integration, real git | M17 the check is missing, or demoted to a note |
| G9 (live) | A same-repo marketplace added from a local path (and from a local git branch, if P2/P3 allow) installs the checkout's sentinel in each host | e2e, real CLIs | `adadf59` code: red (install fails, or yields the upstream sentinel if P4 allows); M1 |
| G10 (live) | A hub+local scratch repo added from `./` installs every plugin with the checkout's sentinel in each host | e2e, real CLIs | `adadf59` code writes no file; M8 |

- **Distinct failures:**
  - G1 checks the source builders, and G4 checks the lane 2 wiring around them.
  - G2 checks the checker's side of the generator–checker seam that G1 can't see.
  - Only G9 and G10 observe host behavior: an offline guard can't catch a host rejecting a shape.
- **Why the live suite is kept:** hosts drift, so G9 and G10 stay as opt-in guards (`SPAWN_LIVE=1`, skipped when a CLI is missing) and aren't thrown away.

**Demoted, because they would not earn a place in the suite:**
- **Root output byte-identical to 1.1.0's.** This is a confirm for `relative_sources`' refactor step. Its oracle (old code) means nothing after the merge, and G1's root row plus the existing `test_regeneration` keep guarding root output. Run it once and quote the result in the leaf report.
- **The `traps.md` repair instruction, applied to a 1.1.0-spawned repo, gives a clean checker and a correct install.** This is a one-off trial in `trial_matrix`. A kept test would script the doc's steps and drift from the doc unnoticed, so the trial runs the doc text as written.
- **`load_spec` rejects `local` without `hub`.** If this regressed, `local` would be silently ignored in same-repo mode, which changes no decision. It's a confirm at most, written only if the implementer wants it, and culled.
- **Live installs on dogfooded Pinion and the trial matrix rows.** These are trials, recorded in findings reports. Pinion's own repo is not a test fixture.

**Rules for every test** (`software-writing.md`):
- the name states the behavior;
- no logic in tests: data tables only;
- failure messages name the input, the expected value and the actual value;
- each test owns a temp dir.

**Confirms** are marked `@pytest.mark.confirm` and culled before each leaf merges: `pytest -m confirm` must collect nothing at merge time. Trials and probes live outside the suite, and their results are recorded in the findings reports.

**Deliberately not tested, and why:**
- Host internals, beyond the installs above.
- VS Code, Cursor and Kiro installs. The Agent Plugins package guard, the existing checker whitelist, covers them, and we claim nothing beyond §11.1.
- Nest's catalogue: unchanged, hand-written, another repo.
- `install-snippet` for multi-plugin specs: a known separate gap.
- Windows backslash paths: specs use POSIX dirs, and the hosts refuse backslashes anyway.
- Network installs other than the one fork check.

**Must-run set:**
- G1–G8 (offline, seconds) run on every change.
- The full live suite runs before each lane merges, and again before the PR to `main`.

**Done-criteria per leaf:**
- Every guard it introduces has been seen red (on `adadf59` code or its named mutation), with the red output quoted.
- Confirms are culled.
- Probes are answered and deleted.

## Code health: one path per concern, nothing left behind

**Consolidation, a success gate on every code leaf:**
- **One source builder per ecosystem.** `_claude_source` and `_codex_source` serve same-repo entries, dev entries and the lane 2 local marketplace. Lane 2 reuses `build_claude_marketplace` / `build_codex_marketplace` with a name override, never a parallel `build_local_*`.
- **One git helper.** The "is this path tracked or ignored" logic lives once, in `check_plugin.py`. `spawn_plugin.py` already imports from `check_plugin.py` at module level (`PORTABLE_EVENTS`, `event_file_stem`), so that direction avoids the import cycle. Reuse `spawn_plugin._git` for invocation instead of adding a second subprocess wrapper.
- **No dead code.** `_git_clone_url` and the `repository` parameters go away. There are no compatibility shims, commented-out code or unused params, and no "v2" functions living beside the old ones.
- **Shared test fixtures.** One module provides the scratch repo, sentinel and throwaway homes (`evals/_fixtures.py` or a `conftest.py`), shared by the offline guards and the live suite. No setup is copy-pasted between test files.

**Leftovers, a success gate on every leaf, probes and trials included:**
- Before reporting, each agent deletes everything it created that isn't a deliverable: trial scripts, probe scripts, debug prints, scratch repos, throwaway `CLAUDE_CONFIG_DIR`/`CODEX_HOME`/`HOME` dirs, temp branches, and any marketplace it registered in a throwaway home.
- The leaf report includes the evidence:
  - `git status --porcelain` empty after the commit;
  - `git diff --stat <base>..HEAD` lists only the leaf's deliverables;
  - a search for `print(`/`breakpoint`/`TODO` in the touched files comes back clean;
  - `pytest -m confirm` collects nothing;
  - the scratch dirs it used are listed and confirmed removed.
- The coordinator removes merged leaf worktrees and branches after each merge, and at the end checks `git worktree list` and the scratchpad.

**Review duty:**
- Both verifiers also attack duplication: two functions producing a marketplace source, a second git wrapper, a copy-pasted fixture.
- The coordinator's integration review after each level includes a duplication pass over the merged diff, since leaves written in parallel are where duplicates appear.

## Roadmap sketch (`__roadmap__/marketplace_sources/`, authored in Phase 0 with `dirtree-rdm`)

Depth is ordering. Siblings run in parallel.

```
marketplace_sources/
├── live_probe.md                    L0  P1–P8 in throwaway homes → 01-findings; decides Codex A/D and the live suite's reach
└── relative/                        L1
    ├── relative_sources.md          L1  lane 1 code + G1–G3 seen red + shared evals/conftest.py, manifests.md, traps entry  [verifier]
    └── live/                        L2
        ├── live_suite.md            L2  evals/test_live_install.py: sentinel harness + G9; red on adadf59 code, green on lane 1
        ├── downstream_pr.md         L2  mcp-biomodelling-servers Codex entries → relative; stops before push
        └── local/                   L3
            ├── local_marketplace.md L3  lane 2 code + G4–G8 seen red, adds G10 to the live suite, docs             [verifier]
            └── close/               L4
                ├── trial_matrix.md  L4  full live matrix + upgrade-path trial → 02-findings
                ├── pinion_dogfood.md L4 local:true in Pinion's spec, regenerate, live install trial of all 4 plugins
                └── fork_check.md    L4  Eliott: Claude `#branch` / Codex `--ref` install from the pushed PR branch
```

Authoring note (2026-12-16): `live_suite` moved one level below `relative_sources`, and lane 2 one level
below `live_suite`, because `evals/conftest.py` (shared fixtures, owned by `relative_sources`) and
`evals/test_live_install.py` (owned by `live_suite`, extended by `local_marketplace`) would otherwise be
edited by two parallel leaves.

**Trial matrix** (`trial_matrix`), pairwise rather than the full product:
- mode: same-repo, or hub+local;
- host: Claude Code or Codex;
- added from: local path, or local git branch where P2/P3 allow;
- layout: root, siblings, siblings + dev;
- state: fresh spawn, or a 1.1.0-spawned repo then repaired.

Every row's expected result is the checkout's sentinel, or for pre-fix rows the documented failure. It records commands, versions and the outcome per row, nulls included.

## Execution model (coordinator-led team of subagents)

- **Every subagent runs Claude Sonnet 5** (`model: "sonnet"`), passed explicitly.
- **The main thread is the coordinator.** It authors the roadmap, dispatches one implementer per leaf, adjudicates and integrates. It does not write feature code. Mechanical work it does itself: the spec key flip, roadmap status, rebase conflicts.
- **Implementers** each own one leaf, on branch `task/marketplace_sources-<leaf>` in their own worktree. `relative_sources` and `live_suite` run in parallel, and so do `local_marketplace` and `downstream_pr`. Each brief carries:
  - the colgrep note: `index_build` on its own worktree path, and that path as the search scope;
  - the environment: `uv`, stdlib, both pytest commands;
  - the guard table rows it owns, with their mutations and the seen-red requirement;
  - **report spec defects instead of implementing them faithfully**;
  - the machine rules: scratch only in the scratchpad, throwaway homes deleted on finish, never touch the real `~/.claude` or `~/.codex`, no `git stash`, no push.
- **Fixes go back to the same agent** via `SendMessage`.
- **Verifiers** check `relative_sources` and `local_marketplace`. Each is told to assume the tests are tautological and prove otherwise. They:
  - independently re-inject at least three named mutations and see red;
  - hunt for a guard whose setup guarantees its assertion;
  - look for parameter rows that all fall in one class, and for expected values that copy the code;
  - attack these seams for `relative_sources`: a hub cross-repo entry misread as local, dev entries, legacy repos turning red;
  - attack these seams for `local_marketplace`: the tracked-file guard with one file tracked, `.gitignore` edge cases, `--dry-run`, name collision with the hub.
- `live_probe`, `live_suite`, `downstream_pr`, `trial_matrix` and `pinion_dogfood` merge on the implementer's report plus a findings read. The coordinator re-runs checks only to break a tie.
- **Integration review after each level:**
  - after L1, run the live suite against the merged lane 1 to confirm G9 turned green, and that it was red before;
  - after L2, lane 2 builders reuse the lane 1 source functions, and the hub-mode and same-repo checker rules don't contradict each other;
  - after L3, the dogfooded files pass the shipped checker, and the matrix has no unexplained row.
- **Deviation** is accepted only for a sound flag recorded in the Amendment Log or the reports.
- **Git discipline:** only the coordinator integrates.
  - Rebase each verified branch onto `claude/goofy-sanderson-b35566`, then re-run the must-run set and re-verify after any conflict.
  - `git merge --no-ff -F <msgfile>` with the message `Merge task/marketplace_sources-<leaf> into claude/goofy-sanderson-b35566 (<what it delivers>)`, confirmed in `git log`.
  - Remove leaf worktrees and branches after each merge.
  - Commit types: `fix(spawning-agent-plugins)`, `feat(spawning-agent-plugins)`, `test(spawning-agent-plugins)`, `docs(reports)`, `docs(roadmap)`, `build(plugin)`.
- **Nothing reaches `origin` until:**
  1. the full live suite and the trial matrix are green;
  2. both verifiers' findings are closed;
  3. Eliott has approved the PR to `main`.

  The downstream push needs its own OK. `fork_check` runs on that pushed branch.

## Phase 0 (after approval)

1. Author `__roadmap__/marketplace_sources/` with `dirtree-rdm init`/`add`. Write the leaf prose from the sections above, with each leaf's guard rows and mutations in its Success Gates. Run `dirtree-rdm validate`, then commit with `docs(roadmap)`.
2. Dispatch `live_probe`, then proceed in BFS order.

## Verification

- Fast suite green, and every guard's seen-red output quoted in its leaf report. The verifiers' independent mutation runs are recorded.
- `SPAWN_LIVE=1` live suite green on the integration branch, and red on `adadf59` code for G9 and G10.
- Trial matrix and upgrade-path trial recorded in `02-findings` with versions (codex-cli 0.166.0, Claude Code 2.1.316).
- Dogfooded Pinion:
  - `check_plugin.py --root . --spec plugin.spec.json` prints `ok`;
  - `git status` shows only `plugin.spec.json` and `.gitignore`;
  - `git check-ignore` confirms both marketplace paths are ignored;
  - the live install trial returns the checkout's sentinel for all four plugins.
- Eliott's fork-branch install from the PR branch, recorded.
- `__reports__/marketplace_source_pinning/README.md` set to closed. The macOS reminder is completed only when Eliott says so.
