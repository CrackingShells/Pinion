# Marketplace source pinning — Findings, live trial matrix and upgrade path (v0)

Date: 2026-12-16

---
type: findings
topic: marketplace_source_pinning
round: 02
leaf: trial_matrix (`__roadmap__/marketplace_sources/relative/live/local/close/trial_matrix.md`)
feeds: R01 §Trial matrix, Verification
hosts: Claude Code 2.1.316, codex-cli 0.166.0
code under test: integration branch `claude/goofy-sanderson-b35566` at 58cce39 (both lanes); pre-fix rows: `adadf59` scripts
---

## Summary

| Quantity | Value |
|----------|-------|
| Rows run | 10 (R1-R10; R9 drives both hosts), 52 recorded phases |
| Rows with every phase as expected | 10 |
| Rows with a mismatch | 0 |
| Factor-value pairs covered | 30 of 30 |
| Upgrade-path trial (R9) | passed: checker exit 0 with 4 pinning notes on the 1.1.0 repo; both hosts installed upstream's sentinels before repair; `traps.md` text applied as written; checker exit 0 with no pinning note; both hosts installed the checkout's sentinels |
| Doc mismatch | 1 (`traps.md`: "the notes are gone" is not literally true without `--spec`), wording fix proposed, not blocking |
| Live-suite coverage gaps seen | 3 (no root layout, dev plugin never installed, `./` add form not exercised); none is a defect |
| Real-config check | no fixture name, plugin name or temp path in the three real files |

No row differs from its expected result, so no fix leaf is proposed by the rows. Everything the matrix could not observe is listed under "Nulls".

## Row plan (written before the rows ran)

The plan was saved to this file before the full run; the driver had been smoke-run once on R1 beforehand, which is why R1 appears twice in the scratch history and once here.

Factors and the pairwise rule:

| Factor | Values |
|--------|--------|
| mode | same-repo; hub+local |
| host | Claude Code; Codex |
| layout | root; siblings; siblings + dev |
| state | fresh spawn; 1.1.0-spawned then repaired |

Added-from is always a local path (`01-findings` P2/P3). "Repaired" means: same-repo, the `traps.md#marketplace-source-pinning` repair text; hub+local, a 1.1.0 hub repo (no marketplace file) whose spec then gets `marketplace.local: true` and `spawn` re-run.
Rows 1-7 are a greedy pairwise cover (30 pairs); rows 8-10 are added for named risks. Every row builds its checkout with `SENTINEL-<uuid4>` per plugin (the dev plugin included), a stand-in upstream with different sentinels for same-repo sibling layouts, fresh throwaway homes per install phase.

| Row | Mode | Host | Layout | State | Expected | Why it is in the set |
|-----|------|------|--------|-------|----------|----------------------|
| R1 | same-repo | Claude Code | root | fresh | checker exit 0, no note; both-marketplace install returns the checkout's sentinel for `solo` | pairwise |
| R2 | same-repo | Codex | siblings | 1.1.0 then repaired | 1.1.0 checker: exit 0 with 4 pinning notes; before repair Codex installs upstream's sentinels (documented failure); after traps.md repair: exit 0, no note, checkout's sentinels | pairwise |
| R3 | hub+local | Claude Code | siblings+dev | 1.1.0 then repaired | 1.1.0 hub repo: no marketplace file, `marketplace add ./` refused; after `local: true` + spawn: checker exit 0, no note, `<name>-local` installs checkout's sentinels (alpha, beta, alpha-dev) | pairwise |
| R4 | hub+local | Codex | root | fresh | fresh `solo-local` pair, ignored and untracked; `add ./` and install return the checkout's sentinel | pairwise |
| R5 | same-repo | Codex | siblings+dev | fresh | checker exit 0, no note; Codex installs checkout's alpha and beta (Codex lists no dev plugin) | pairwise |
| R6 | hub+local | Claude Code | siblings | fresh | fresh `pair-local` pair; `add ./` and install return the checkout's alpha and beta | pairwise |
| R7 | same-repo | Claude Code | root | 1.1.0 then repaired | root plugin is not pinned: no note, checkout's sentinel before and after (nothing to repair) | pairwise |
| R8 | same-repo | Claude Code | siblings+dev | 1.1.0 then repaired | 1.1.0 checker: exit 0, 5 notes; Claude installs upstream's sentinels for alpha, beta and alpha-dev before repair; checkout's after | named risk: the dev plugin's own git-subdir entry (Claude only) and its repair |
| R9 | same-repo | Claude Code + Codex | siblings | 1.1.0 then repaired | as R2 on both hosts from one repo: the upgrade-path gate, repair applied once, `check_plugin.py --root .` run as the text says | named risk: the upgrade-path gate, both hosts on one repo |
| R10 | hub+local | Codex | siblings | 1.1.0 then repaired | as R3 on Codex, siblings only | named risk: a 1.1.0 hub repo turned local on Codex |

## Command keys

| Key | Command |
|-----|---------|
| K1 | `check_plugin.py --root .` run from the repo (the form `traps.md` names), new scripts |
| K2 | `check_plugin.py --root <repo> --spec <spec>`, new scripts |
| K3 | same-repo live install, fresh homes per phase (conftest `add_and_install`): `<host> plugin marketplace add <repo>` (absolute path), then `claude plugin install <p>@<market>` / `codex plugin add <p>@<market>` for each plugin the host lists |
| K4 | fresh spawn with the new scripts (conftest `sentinel_checkout` / `spawn_into`), then sentinels planted and committed |
| K5 | 1.1.0 spawn: `python3 <adadf59 scripts>/spawn_plugin.py --root <repo> spawn --spec <spec>`, then sentinels planted and committed |
| K6 | the `traps.md#marketplace-source-pinning` repair, applied literally to every flagged entry of both files |
| K7 | spec gets `marketplace.local: true`, then `spawn_plugin.py --root <repo> spawn --spec <spec>` (new scripts, no `--force`) |
| K8 | `<host> plugin marketplace add ./` from the 1.1.0 hub checkout, before K7 |
| K9 | hub live install, `SKILL.md` "Test a checkout" literally: from the checkout, `<host> plugin marketplace add ./`, then install `<p>@<name>-local`; fresh homes |

Every host command carried throwaway `CLAUDE_CONFIG_DIR` (Claude) or `CODEX_HOME` and `HOME` (Codex) under the scratch dir; the conftest `host()` helper refused to run otherwise. Same-repo rows add the checkout by absolute path from a neutral cwd (the probe's accepted form); hub rows add `./` from the checkout.

## Results, one row per trial

Each row builds its checkout with one sentinel per plugin and a stand-in upstream (same-repo sibling layouts) with different sentinels, so a pinned install shows upstream's token. "Phases" lists what was compared; the per-phase table follows.

| Row | Mode | Host | Layout | State | Commands | Expected | Observed | Verdict |
|-----|------|------|--------|-------|----------|----------|----------|---------|
| R1 | same-repo | Claude Code | root | fresh | K4, K2, K3 | checker exit 0, no note; `solo` = checkout's sentinel | exit 0, 0 notes; `solo` = checkout's | PASS |
| R2 | same-repo | Codex | siblings | 1.1.0 then repaired | K5, K1, K2, K3, K6, K1, K2, K3 | before: exit 0 + 4 pinning notes, Codex installs upstream's alpha/beta (documented failure); after: 0 pinning notes, checkout's | as expected on all 7 phases | PASS |
| R3 | hub+local | Claude Code | siblings+dev | 1.1.0 then repaired | K5, K8, K7, K2, K9 | 1.1.0 hub repo has no marketplace file and `add ./` is refused; after K7: exit 0, no note, `pair-local` pair ignored and untracked, checkout's alpha, beta, alpha-dev | as expected on all 6 phases | PASS |
| R4 | hub+local | Codex | root | fresh | K4, K2, K9 | `solo-local` pair, ignored, untracked; checkout's `solo` | as expected | PASS |
| R5 | same-repo | Codex | siblings+dev | fresh | K4, K2, K3 | exit 0, no note; Codex installs checkout's alpha and beta (it lists no dev plugin) | as expected | PASS |
| R6 | hub+local | Claude Code | siblings | fresh | K4, K2, K9 | `pair-local` pair, ignored, untracked; checkout's alpha, beta | as expected | PASS |
| R7 | same-repo | Claude Code | root | 1.1.0 then repaired | K5, K1, K2, K3, K6, K1, K2, K3 | nothing pinned: 0 pinning notes, checkout's `solo` before and after, repair rewrites 0 entries | as expected (1.1.0 wrote `"./"` for the root plugin) | PASS |
| R8 | same-repo | Claude Code | siblings+dev | 1.1.0 then repaired | K5, K1, K2, K3, K6, K1, K2, K3 | before: 5 pinning notes (alpha, beta, alpha-dev in Claude; alpha, beta in Codex), upstream's three sentinels; after: 0, checkout's | as expected on all 7 phases | PASS |
| R9 | same-repo | Claude Code + Codex | siblings | 1.1.0 then repaired | K5, K1, K2, K3 (both hosts), K6, K1, K2, K3 (both hosts) | as R2 on both hosts from one repo | as expected on all 9 phases | PASS |
| R10 | hub+local | Codex | siblings | 1.1.0 then repaired | K5, K8, K7, K2, K9 | as R3 on Codex, no dev plugin | as expected on all 6 phases | PASS |

### Phase detail

Sentinel tokens are shown by their first eight hex digits after `SENTINEL-`. "checkout's" and "upstream's" are decided by equality with the token planted in that tree, not by this column's label.

| Row | Phase | Expected | Observed | Verdict |
|-----|-------|----------|----------|---------|
| R1 | checker | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R1 | install claude | checkout's sentinel for solo | checkout's sentinel: solo=…c2d713ea | PASS |
| R2 | checker before repair (`--root .`) | exit 0, 4 pinning notes | exit 0, 4 pinning notes | PASS |
| R2 | checker before repair (`--spec`) | exit 0, 4 notes | exit 0, 4 notes | PASS |
| R2 | install codex before repair | upstream's sentinel for alpha, beta | upstream's sentinel: alpha=…e86bf14f, beta=…24218c4e | PASS |
| R2 | repair (traps.md text) | 4 entries | 4 source entries rewritten | PASS |
| R2 | checker after repair (`--root .`) | exit 0, 0 pinning notes | exit 0, 0 pinning notes | PASS |
| R2 | checker after repair (`--spec`) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R2 | install codex after repair | checkout's sentinel for alpha, beta | checkout's sentinel: alpha=…04891348, beta=…4a6b21a0 | PASS |
| R3 | 1.1.0 hub repo has no marketplace file | no marketplace file | no marketplace file | PASS |
| R3 | `claude plugin marketplace add ./` before local | add refused | add refused | PASS |
| R3 | spawn with marketplace.local after 1.1.0 | exit 0 | exit 0 | PASS |
| R3 | checker (with --spec) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R3 | local pair: names, ignored, untracked | both named <name>-local, ignored, untracked | both files named {'pair-local'}, ignored=True, tracked=[] | PASS |
| R3 | install claude | checkout's sentinel for alpha, beta, alpha-dev | checkout's sentinel: alpha=…52280989, beta=…2d6eca20, alpha-dev=…8710375f | PASS |
| R4 | checker (with --spec) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R4 | local pair: names, ignored, untracked | both named <name>-local, ignored, untracked | both files named {'solo-local'}, ignored=True, tracked=[] | PASS |
| R4 | install codex | checkout's sentinel for solo | checkout's sentinel: solo=…5ba2d618 | PASS |
| R5 | checker | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R5 | install codex | checkout's sentinel for alpha, beta | checkout's sentinel: alpha=…55794f9e, beta=…d14ba6bc | PASS |
| R6 | checker (with --spec) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R6 | local pair: names, ignored, untracked | both named <name>-local, ignored, untracked | both files named {'pair-local'}, ignored=True, tracked=[] | PASS |
| R6 | install claude | checkout's sentinel for alpha, beta | checkout's sentinel: alpha=…9e43ffa1, beta=…040e71c3 | PASS |
| R7 | checker before repair (`--root .`) | exit 0, 0 pinning notes | exit 0, 0 pinning notes | PASS |
| R7 | checker before repair (`--spec`) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R7 | install claude before repair | checkout's sentinel for solo | checkout's sentinel: solo=…8b6a9662 | PASS |
| R7 | repair (traps.md text) | 0 entries | 0 source entries rewritten | PASS |
| R7 | checker after repair (`--root .`) | exit 0, 0 pinning notes | exit 0, 0 pinning notes | PASS |
| R7 | checker after repair (`--spec`) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R7 | install claude after repair | checkout's sentinel for solo | checkout's sentinel: solo=…8b6a9662 | PASS |
| R8 | checker before repair (`--root .`) | exit 0, 5 pinning notes | exit 0, 5 pinning notes | PASS |
| R8 | checker before repair (`--spec`) | exit 0, 5 notes | exit 0, 5 notes | PASS |
| R8 | install claude before repair | upstream's sentinel for alpha, beta, alpha-dev | upstream's sentinel: alpha=…48a726c4, beta=…f42c8685, alpha-dev=…5c70a306 | PASS |
| R8 | repair (traps.md text) | 5 entries | 5 source entries rewritten | PASS |
| R8 | checker after repair (`--root .`) | exit 0, 0 pinning notes | exit 0, 0 pinning notes | PASS |
| R8 | checker after repair (`--spec`) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R8 | install claude after repair | checkout's sentinel for alpha, beta, alpha-dev | checkout's sentinel: alpha=…000887d6, beta=…50d75508, alpha-dev=…3f0e4f18 | PASS |
| R9 | checker before repair (`--root .`) | exit 0, 4 pinning notes | exit 0, 4 pinning notes | PASS |
| R9 | checker before repair (`--spec`) | exit 0, 4 notes | exit 0, 4 notes | PASS |
| R9 | install claude before repair | upstream's sentinel for alpha, beta | upstream's sentinel: alpha=…0cd56a08, beta=…69834ad0 | PASS |
| R9 | install codex before repair | upstream's sentinel for alpha, beta | upstream's sentinel: alpha=…0cd56a08, beta=…69834ad0 | PASS |
| R9 | repair (traps.md text) | 4 entries | 4 source entries rewritten | PASS |
| R9 | checker after repair (`--root .`) | exit 0, 0 pinning notes | exit 0, 0 pinning notes | PASS |
| R9 | checker after repair (`--spec`) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R9 | install claude after repair | checkout's sentinel for alpha, beta | checkout's sentinel: alpha=…8d175041, beta=…5c05957d | PASS |
| R9 | install codex after repair | checkout's sentinel for alpha, beta | checkout's sentinel: alpha=…8d175041, beta=…5c05957d | PASS |
| R10 | 1.1.0 hub repo has no marketplace file | no marketplace file | no marketplace file | PASS |
| R10 | `codex plugin marketplace add ./` before local | add refused | add refused | PASS |
| R10 | spawn with marketplace.local after 1.1.0 | exit 0 | exit 0 | PASS |
| R10 | checker (with --spec) | exit 0, 0 notes | exit 0, 0 notes | PASS |
| R10 | local pair: names, ignored, untracked | both named <name>-local, ignored, untracked | both files named {'pair-local'}, ignored=True, tracked=[] | PASS |
| R10 | install codex | checkout's sentinel for alpha, beta | checkout's sentinel: alpha=…04347bf8, beta=…f3ac7a3e | PASS |

Two further checks on the repaired trees: R8's and R9's marketplace files are byte-identical to what the new scripts write for the same spec into an empty directory (`diff -q`), so the repair text converges on the generator's output.

## Pair coverage

All 30 pairs of factor values are covered, each by at least one row that ran and passed.

| Factor value | Factor value | Rows (verdict) |
|--------------|--------------|----------------|
| mode: same-repo | host: Claude Code | R1 (PASS), R7 (PASS), R8 (PASS), R9 (PASS) |
| mode: same-repo | host: Codex | R2 (PASS), R5 (PASS), R9 (PASS) |
| mode: hub+local | host: Claude Code | R3 (PASS), R6 (PASS) |
| mode: hub+local | host: Codex | R4 (PASS), R10 (PASS) |
| mode: same-repo | layout: root | R1 (PASS), R7 (PASS) |
| mode: same-repo | layout: siblings | R2 (PASS), R9 (PASS) |
| mode: same-repo | layout: siblings+dev | R5 (PASS), R8 (PASS) |
| mode: hub+local | layout: root | R4 (PASS) |
| mode: hub+local | layout: siblings | R6 (PASS), R10 (PASS) |
| mode: hub+local | layout: siblings+dev | R3 (PASS) |
| mode: same-repo | state: fresh | R1 (PASS), R5 (PASS) |
| mode: same-repo | state: 1.1.0 then repaired | R2 (PASS), R7 (PASS), R8 (PASS), R9 (PASS) |
| mode: hub+local | state: fresh | R4 (PASS), R6 (PASS) |
| mode: hub+local | state: 1.1.0 then repaired | R3 (PASS), R10 (PASS) |
| host: Claude Code | layout: root | R1 (PASS), R7 (PASS) |
| host: Claude Code | layout: siblings | R6 (PASS), R9 (PASS) |
| host: Claude Code | layout: siblings+dev | R3 (PASS), R8 (PASS) |
| host: Codex | layout: root | R4 (PASS) |
| host: Codex | layout: siblings | R2 (PASS), R9 (PASS), R10 (PASS) |
| host: Codex | layout: siblings+dev | R5 (PASS) |
| host: Claude Code | state: fresh | R1 (PASS), R6 (PASS) |
| host: Claude Code | state: 1.1.0 then repaired | R3 (PASS), R7 (PASS), R8 (PASS), R9 (PASS) |
| host: Codex | state: fresh | R4 (PASS), R5 (PASS) |
| host: Codex | state: 1.1.0 then repaired | R2 (PASS), R9 (PASS), R10 (PASS) |
| layout: root | state: fresh | R1 (PASS), R4 (PASS) |
| layout: root | state: 1.1.0 then repaired | R7 (PASS) |
| layout: siblings | state: fresh | R6 (PASS) |
| layout: siblings | state: 1.1.0 then repaired | R2 (PASS), R9 (PASS), R10 (PASS) |
| layout: siblings+dev | state: fresh | R5 (PASS) |
| layout: siblings+dev | state: 1.1.0 then repaired | R3 (PASS), R8 (PASS) |

## Upgrade-path trial (R9)

Repo: two siblings (`alpha`, `beta`) spawned by the `adadf59` scripts with `repository` set to a `file://` bare upstream carrying different sentinels, committed with sentinels in the checkout.

| Step | Command | Expected | Observed | Verdict |
|------|---------|----------|----------|---------|
| 1 | integration branch checker, `--root .` (K1) | exit 0, with the pinning note | exit 0; 4 notes naming `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` entries for alpha and beta and `references/traps.md#marketplace-source-pinning`, plus 1 unrelated advisory (dev-plugin validation skipped, no `--spec`) | PASS |
| 2 | same with `--spec` (K2) | exit 0, the pinning notes only | exit 0, 4 notes, no advisory | PASS |
| 3 | add the 1.1.0 checkout and install alpha and beta, Claude Code then Codex, fresh homes each | documented failure: upstream's sentinels | both hosts installed upstream's alpha and beta, not the checkout's | PASS |
| 4 | the repair text of `traps.md#marketplace-source-pinning` ("Do"), applied to the flagged entries of both files | followable as written | followed as written: Claude `"source": "./plugins/<x>"`, Codex `{"source": "local", "path": "./plugins/<x>"}`, each `path` kept, `url` dropped; 4 entries; nothing else in the text needed interpretation except which entries to rewrite, which the checker's notes named (all four had this repository's `url`) | PASS |
| 5 | `check_plugin.py --root .` (the text's own command) | exit 0, "the notes are gone" | exit 0, 0 pinning notes, 1 advisory note remains (dev-plugin validation skipped, no `--spec`) | PASS with doc finding D1 |
| 6 | `check_plugin.py --root . --spec <spec>` | exit 0, no note | exit 0, no note, `ok: plugin structure is consistent` | PASS |
| 7 | add the repaired checkout and install alpha and beta in both hosts, fresh homes | the checkout's sentinels | both hosts installed the checkout's alpha and beta | PASS |

The same sequence ran on Codex alone (R2), Claude Code alone with a dev plugin (R8) and a 1.1.0 root repo (R7); each behaved the same way.

## Nulls: what was not run

| Cell | Why |
|------|-----|
| Added from a local git branch (either host) | refused by both hosts offline (`01-findings` P2/P3); the remote branch case is `fork_check`'s |
| Codex with a dev plugin | the Codex marketplace lists no dev plugin by design; R5 records that Codex installs alpha and beta and nothing more |
| Agent Plugins 1.0 clients | load the plugin directory directly; no marketplace involved |
| Full product (24 combinations) | pairwise by design; 10 distinct combinations ran, 14 did not |
| Pre-fix (`adadf59`) run of a fresh same-repo row | the 1.1.0 rows' "before repair" phases are the pre-fix observation (R2, R8, R9) |

## Other observations

| Check | Result |
|-------|--------|
| `claude plugin validate .` on R3, R6 (hub `pair-local`, with and without dev), R8, R9 (same-repo) | `Validation passed` each. R4 (root hub) also passed; the plugin-directory advisory block it printed (README, LICENSE, icon missing) concerns the fixture, not the generator |
| Nothing added, cwd = the R6 checkout holding the `pair-local` pair | Claude: `marketplace list` shows only the built-in directory, `plugin list` no plugins; Codex: no marketplaces, no plugins. Confirms `SKILL.md`'s "Neither host picks the local pair up on its own" for both hosts |
| 1.1.0 hub checkout, `marketplace add ./` | Claude: `Marketplace file not found at <repo>/.claude-plugin/marketplace.json`; Codex: `marketplace root does not contain a supported manifest`. Exit 1 on both |
| `spawn` re-run on a 1.1.0 hub repo with `local: true` | exit 0 without `--force`; wrote `.gitignore`, both marketplace files; kept the dev README. `git status --porcelain` afterwards listed only `.gitignore` (untracked): the pair itself is ignored |

## Doc findings

| # | Where | Text as it stands | Observed | Proposed fix | Blocks? |
|---|-------|-------------------|----------|--------------|---------|
| D1 | `references/traps.md`, `#marketplace-source-pinning`, last sentence of **Do** | "Then run `check_plugin.py --root .`: the notes are gone." | The pinning notes are gone and the exit is 0, but a spec-less run prints one more note on every repo (dev-plugin validation skipped: no `--spec`), so the output is not note-free | "Then run `check_plugin.py --root . --spec plugin.spec.json`: the pinning notes are gone and nothing else is printed (without `--spec` the checker still prints one advisory about skipped dev-plugin validation)." | No: the claim holds for the notes the section is about |

No mismatch in `SKILL.md` "Test a checkout": its commands ran as written from the checkout on both hosts (R3, R4, R6, R10), `--spec` silenced the checker, and the statements about discovery and `validate` held.

## Live-suite coverage gaps seen (not defects)

| Gap | Evidence | Covered here by |
|-----|---------|-----------------|
| `evals/test_live_install.py` never installs the dev plugin (`alpha-dev`) in its siblings-with-dev layouts | `add_and_install` is called with `list(expected)`, and conftest plants sentinels only for `spec["plugins"]` | R3, R8 (installed from `./plugins/alpha/dev`, and from upstream before repair) |
| No root layout in the live suite, and `sentinel_upstream` / `sentinel_checkout` cannot plant one (they read `spec["plugins"]`) | `ROOT_SPEC` has no `plugins` | R1, R4, R7 (planted with `conftest._plant_sentinels`, a private helper) |
| `add_and_install` adds by absolute path from a neutral cwd; `SKILL.md` tells maintainers to run `add ./` from the checkout | `conftest.add_and_install` | R3, R4, R6, R10 |

Proposed follow-up if the coordinator wants the suite to carry these: one parametrized row for the dev plugin install and one for root, and a `cwd=root`, `./` variant in `add_and_install`. None blocks the campaign.

## Environment and cleanup

Hosts: Claude Code 2.1.316, codex-cli 0.166.0. Code under test: `claude/goofy-sanderson-b35566` at 58cce39; pre-fix scripts exported with `git show adadf59:...` into the scratch dir, with an `assets` symlink to the worktree's assets.

Real configuration, grep for any fixture marketplace (`pair-marketplace`, `pair-local`, `solo-local`, `solo-marketplace`), plugin (`solo`, `alpha`, `beta`, `alpha-dev` as `<plugin>@`), `example-invalid` or this session's temp path, run after the last host command and before deleting the scratch dir. Claude Code's own marketplace auto-update rewrites `known_marketplaces.json`, so mtimes are recorded for the record only; the gate is the match count.

| File | Fixture matches | mtime before (epoch s) | mtime after |
|------|-----------------|------------------------|-------------|
| `~/.claude/plugins/known_marketplaces.json` | 0 | 1797400680 | 1797400680 |
| `~/.claude/plugins/installed_plugins.json` | 0 | 1797388626 | 1797388626 |
| `~/.codex/config.toml` | 0 | 1794041698 | 1794041698 |

Created and deleted (each `ls` fails after deletion):

| Item | Content |
|------|---------|
| `/private/tmp/claude-501/s/023802011553/scratchpad/tm_scratch/` (4.8 MB) | the driver (`tm.py`, `rows.py`, `gen.py`, `extra.py`, `extra2.py`, `probe_shapes.py`, `realcheck.sh`), the `adadf59` script export and `assets` symlink, `results/` JSON, `work/rows/R1`-`R10` (scratch repos, bare upstreams, one `home/` per install phase), `work/cmp_R8`, `work/cmp_R9`, `work/shapes` |

No marketplace was registered outside those throwaway homes, so no `marketplace remove` was needed. No host process was left running. The worktree holds only this report.
