# Marketplace source pinning — Findings, live probe P1-P8 (v0)

Date: 2026-12-16

---
type: findings
topic: marketplace_source_pinning
round: 01
leaf: live_probe (`__roadmap__/marketplace_sources/live_probe.md`)
feeds: R01 §Test design, Probes
hosts: codex-cli 0.166.0, 2.1.316 (Claude Code)
---

## Summary

| # | Answer | Decision |
|---|--------|----------|
| P1 | Yes. Codex installs a `{"source":"local","path":"./plugins/alpha"}` sibling from a local-path marketplace, and the installed sentinel equals the checkout's | **Codex half: A** |
| P2 | No. Codex refuses `file://<bare> --ref trial` ("invalid marketplace source format"), and `--ref` with a bare path ("only supported for git marketplace sources") | The live suite cannot observe the branch case offline for Codex |
| P3 | No. Claude refuses `<bare>#trial` ("Path does not exist") and `file://<bare>#trial` ("Invalid marketplace source format") | Same, for Claude. G9 covers the local-path form only |
| P4 | Yes. Both hosts clone a `git-subdir` whose `url` is `file://<bare>`, and both install **upstream's** sentinel | The pre-fix amber case is reproducible offline: G9's red baseline can be observed |
| P5 | Installed tree: `<home>/plugins/cache/<market>/<plugin>/<version>/` on both hosts (patterns in the P5 entry) | `live_suite` reads `<tree>/skills/<plugin>/SKILL.md` |
| P6 | Yes. Codex falls back to `.claude-plugin/marketplace.json` and installs from it | One doc sentence |
| P7 | No. Codex's `marketplace list` and `plugin list` with `cwd=repo/` show nothing, trusted or not | A gitignored `.agents/plugins/marketplace.json` does not silently appear for maintainers; lane 2 docs must say `marketplace add ./` |
| P8 | Yes. `claude plugin validate` passes the relative tree and `-local` names | `validate` stays in the verify steps |

The Codex-half verdict is in P1's entry.

## Environment

All commands ran in throwaway homes under the session scratchpad `probe/`. Every Claude command used `CLAUDE_CONFIG_DIR=<probe>/homes/<n>`; every Codex command `CODEX_HOME=<probe>/homes/<n> HOME=<probe>/homes/<n>`. A wrapper echoed the variables to stderr before each call and aborted on an empty one. `<P>` below stands for the probe dir. No network, auth or login was needed, with one exception noted under P2.

Fixture:
- `repo/` (branch `trial`): spec `name: probe`, siblings `alpha` (`plugins/alpha`) and `beta` (`plugins/beta`), ecosystems `["claude","codex","agent-plugins"]`, `repository: https://github.com/example-invalid/upstream`, `author` set (see Spec defects 1). `spawn_plugin.py --root repo spawn --spec repo/plugin.spec.json` wrote both marketplaces; both were then hand-edited to `"source": "./plugins/alpha"` (Claude) and `{"source": "local", "path": "./plugins/alpha"}` (Codex). Committed on `trial`; bare clone `repo.git` (branches `main` = init commit, `trial` = relative shapes).
- `upstream/` (branch `main`): the same generator output, git-subdir shapes untouched, different sentinels; bare clone `upstream.git`.
- Sentinels (`SENTINEL-<uuid4>` in `plugins/<n>/skills/<n>/SKILL.md`): repo alpha `…917051a1`, repo beta `…6345c525`, upstream alpha `…eba870fb`, upstream beta `…271f5cbe`.

## Findings

### P1 — Codex installs a `local` sibling from a local-path marketplace

Question: does Codex install `{"source":"local","path":"./plugins/x"}` from a local-path marketplace?

```
$ codex plugin marketplace add <P>/repo
Added marketplace `probe-marketplace` from <P>/repo.
Installed marketplace root: <P>/repo
$ codex plugin list
alpha@probe-marketplace  not installed   <P>/repo/plugins/alpha
beta@probe-marketplace   not installed   <P>/repo/plugins/beta
$ codex plugin add alpha@probe-marketplace
Added plugin `alpha` from marketplace `probe-marketplace`.
Installed plugin root: <P>/homes/codex/plugins/cache/probe-marketplace/alpha/0.1.0
$ grep SENTINEL <P>/homes/codex/plugins/cache/probe-marketplace/alpha/0.1.0/skills/alpha/SKILL.md
SENTINEL-917051a1-23b9-4f07-832c-aac91aaa5e9c
$ grep SENTINEL <P>/repo/plugins/alpha/skills/alpha/SKILL.md
SENTINEL-917051a1-23b9-4f07-832c-aac91aaa5e9c
```

No `[features] plugins = true` was needed: the throwaway `config.toml` written by Codex after `marketplace add` held only `[marketplaces.probe-marketplace]` (`source_type = "local"`) and `[plugins."alpha@probe-marketplace"] enabled = true`.

Also observed: Claude installs the same checkout's alpha from the relative string shape (`claude plugin marketplace add <P>/repo`, `claude plugin install alpha@probe-marketplace`): installed sentinel `…917051a1`, `plugin list` shows `Read from: <P>/repo/plugins/alpha`.

Answer: yes; the installed sentinel (`…917051a1`) equals `repo/`'s alpha sentinel.
Decision: the Codex half ships as the `local` shape.

Codex half: A

### P2 — Codex add from a local git URL with `--ref`

```
$ codex plugin marketplace add file://<P>/repo.git --ref trial
Error: invalid marketplace source format; expected owner/repo, a git URL, or a local marketplace path
$ codex plugin marketplace add <P>/repo.git --ref trial
Error: --ref is only supported for git marketplace sources
$ codex plugin marketplace add <P>/repo.git
Error: invalid marketplace source format … marketplace root does not contain a supported manifest   (bare repo treated as a plain directory)
$ codex plugin marketplace add file://<P>/repo.git          -> same "invalid marketplace source format"
$ codex plugin marketplace add git+file://<P>/repo.git --ref trial  -> same "invalid marketplace source format"
$ codex plugin marketplace add ssh://localhost<P>/repo.git --ref trial
fatal: Could not read from remote repository.   (it tried an ssh connection to localhost and failed; no auth, not retried)
```

`codex plugin marketplace add --help`: "Marketplace source: a local path, owner/repo[@ref], HTTPS Git URL, or SSH Git URL". A `file://` URL is not a "git URL" to the parser. Nothing was registered by any of these.

Answer: no offline git form with a ref exists for Codex. Decision: the live suite observes only the local-path case for Codex.

### P3 — Claude Code add from a local git path with `#ref`

```
$ claude plugin marketplace add <P>/repo.git#trial        ✘ Path does not exist: <P>/repo.git#trial
$ claude plugin marketplace add file://<P>/repo.git#trial ✘ Invalid marketplace source format. Try: owner/repo, https://..., or ./path
$ claude plugin marketplace add file://<P>/repo.git       ✘ Invalid marketplace source format. Try: owner/repo, https://..., or ./path
$ claude plugin marketplace add git+file://<P>/repo.git#trial  -> same
$ claude plugin marketplace add <P>/repo#trial            ✘ Path does not exist
$ claude plugin marketplace add <P>/repo.git@trial        ✘ Path does not exist
$ claude plugin marketplace add <P>/repo.git              Failed … Marketplace file not found at <P>/repo.git/.claude-plugin/marketplace.json
```

Answer: no. Decision: G9 covers the local-path form only; the branch case stays a manual/online trial (`trial_matrix`). Not tried: declaring a `git` source with a `file://` url through a settings file (`extraKnownMarketplaces`); not answered, out of the probe's question.

### P4 — both hosts clone a `git-subdir` whose `url` is `file://`

`repo_p4/` = a copy of `repo/` without `.git`, both marketplaces set to `{"source":"git-subdir","url":"file://<P>/upstream.git","path":"./plugins/alpha"}`; fresh homes per host.

```
$ codex plugin list      (CODEX_HOME=homes/codex4)
alpha@probe-marketplace  not installed   file://<P>/upstream.git, path `plugins/alpha`
$ codex plugin add alpha@probe-marketplace
Installed plugin root: <P>/homes/codex4/plugins/cache/probe-marketplace/alpha/0.1.0
  -> SENTINEL-eba870fb-f766-4981-b951-49d3a1e0627a      (upstream alpha)
$ claude plugin marketplace add <P>/repo_p4
✔ Successfully added marketplace: probe-marketplace (declared in user settings)
$ claude plugin install alpha@probe-marketplace
✔ Successfully installed plugin: alpha@probe-marketplace (scope: user)
  -> <P>/homes/claude4/plugins/cache/probe-marketplace/alpha/0.1.0/skills/alpha/SKILL.md : SENTINEL-eba870fb-f766-4981-b951-49d3a1e0627a
```

Answer: yes on both hosts, and each installs upstream's copy while the marketplace was added from the checkout (`repo_p4/`, whose alpha is `…917051a1`). That is the silent wrong-tree case of R02, reproduced offline.
Decision: G9's red baseline on `adadf59` code (sibling entries `git-subdir` + a `file://` repository) yields the upstream sentinel on both hosts, so "red" is an observable sentinel mismatch. The harness needs `repository` to be a `file://` bare path for this.

### P5 — where the installed tree lives

Both hosts copy the plugin into a cache keyed marketplace / plugin / version, identically for `local`/relative sources (P1) and for `git-subdir` sources (P4).

| Host | Installed tree | Sentinel file |
|------|----------------|---------------|
| Codex | `<CODEX_HOME>/plugins/cache/<market>/<plugin>/<version>/` | `<tree>/skills/<plugin>/SKILL.md` |
| Claude Code | `<CLAUDE_CONFIG_DIR>/plugins/cache/<market>/<plugin>/<version>/` | `<tree>/skills/<plugin>/SKILL.md` |

Observed: `homes/codex/plugins/cache/probe-marketplace/alpha/0.1.0/{plugin.json,.claude-plugin/plugin.json,skills/alpha/SKILL.md}`; `homes/claude/plugins/cache/probe-marketplace/alpha/0.1.0/` the same files; a `-local` marketplace gives `homes/claude8/plugins/cache/probe-marketplace-local/beta/0.1.0/skills/beta/SKILL.md`. `<version>` is the plugin manifest's version (`0.1.0` here). Rather than hardcode `<version>`, read it from the host: `codex plugin add` prints `Installed plugin root: <tree>`; Claude's `<CLAUDE_CONFIG_DIR>/plugins/installed_plugins.json` holds `.plugins["<plugin>@<market>"][0].installPath` (plus `gitCommitSha`, the checkout's HEAD for a local-path marketplace). Codex's `<CODEX_HOME>/config.toml` records the marketplace (`[marketplaces.<market>]`, `source_type = "local"`, `source = "<path>"`) and `[plugins."<plugin>@<market>"] enabled = true`; Claude's `<CLAUDE_CONFIG_DIR>/plugins/known_marketplaces.json` records `{"source": {"source": "directory", "path": …}}`.
Decision: `live_suite` globs `plugins/cache/<market>/<plugin>/*/skills/<plugin>/SKILL.md` under the throwaway home, or reads the exact root as above.

### P6 — Codex fallback to a Claude-only marketplace file

`repo_p6/` = `repo/` without `.agents/` (only `.claude-plugin/marketplace.json`, relative string sources).

```
$ codex plugin marketplace add <P>/repo_p6
Added marketplace `probe-marketplace` from <P>/repo_p6.
$ codex plugin list
Marketplace `probe-marketplace`
<P>/repo_p6/.claude-plugin/marketplace.json
alpha@probe-marketplace  not installed  <P>/repo_p6/plugins/alpha
$ codex plugin add alpha@probe-marketplace
Added plugin `alpha` from marketplace `probe-marketplace`.   -> SENTINEL-917051a1-… (the checkout's alpha)
```

Answer: yes; Codex reads `.claude-plugin/marketplace.json` when `.agents/plugins/marketplace.json` is absent, and resolves the bare `"./plugins/alpha"` string.
Decision: one doc sentence: a repo that ships only the Claude marketplace is still addable in Codex; the `.agents` file takes precedence when both exist (not probed: precedence was not tested; the P1 listing showed the `.agents` path for the repo with both).

### P7 — Codex auto-discovery of a project-local marketplace from cwd

```
$ cd <P>/repo && codex plugin marketplace list     (fresh CODEX_HOME, nothing added)
No plugin marketplaces in scope.
$ cd <P>/repo && codex plugin list
No marketplace plugins found.
$ same two, with -c 'projects."<P>/repo".trust_level="trusted"'
No plugin marketplaces in scope. / No marketplace plugins found.
```

`repo/` holds `.agents/plugins/marketplace.json`. Answer: no, not through the CLI, trusted or not. Only the `plugin marketplace list` / `plugin list` commands were probed; the TUI or app server were not (not answered).
Decision: a gitignored `.agents/plugins/marketplace.json` does not appear by itself for maintainers in the CLI; the lane 2 docs tell them to run `codex plugin marketplace add ./` (as P1 does with the absolute path).

### P8 — `claude plugin validate` on relative sources and `-local` names

```
$ claude plugin validate <P>/repo
Validating marketplace manifest: <P>/repo/.claude-plugin/marketplace.json
✔ Validation passed
$ claude plugin validate <P>/repo_p8       (marketplace name "probe-local")
✔ Validation passed
$ claude plugin validate <P>/repo_p8       (name "probe-marketplace-local")
✔ Validation passed
$ claude plugin marketplace add <P>/repo_p8 ; claude plugin install beta@probe-marketplace-local
✔ Successfully installed plugin: beta@probe-marketplace-local (scope: user)   -> SENTINEL-6345c525-… (repo beta)
```

Answer: yes: relative string sources and `<x>-local` names pass validate and install.
Decision: `validate` stays in SKILL.md step 4.

## Spec defects

1. **The leaf's fixture spec has no `author`, and the generator's output then fails on Claude.** With only `name`, `description`, `repository`, `ecosystems`, `plugins[]`, `spawn` writes `.claude-plugin/marketplace.json` with no `owner`. Observed: `claude plugin marketplace add <repo>` -> `Invalid schema: … owner: Invalid input: expected object, received undefined`; `claude plugin validate` -> `owner: Invalid input: expected object, received undefined`; `claude plugin install` then -> `Plugin "alpha" not found in marketplace`. Codex accepted the same owner-less repo. The first probe run hit this; the fixture was regenerated with an `author` (all results above use that). The leaf's step 2 should list `author` in the fixture spec, and `live_suite`'s fixture must set it. Separately, the generator emits no warning for a spec without `author`, which is a finding for `relative_sources`' checker work, not something this leaf changes.
2. **CLI shape:** `spawn_plugin.py --root <dir> spawn --spec …`: `--root` precedes the subcommand (`spawn --root` is rejected). The leaf says only "run `spawn_plugin.py spawn`"; no consequence beyond an error on the first try.
3. **P2/P3 premise:** the leaf and R01 assume a `file://` or bare-path git form with a ref might work; neither host accepts one. Not a spec error (the leaf says to record accept/refuse), but R01's G9 text "and from a local git branch, if P2/P3 allow" resolves to "does not allow".

## Cleanup ledger

Created and deleted (each `ls` fails after deletion):

- `/private/tmp/claude-501/s/023802011553/scratchpad/probe/` (everything below it): `homes/claude`, `homes/claude4`, `homes/claude8`, `homes/codex`, `homes/codex4`, `homes/codex6`, `homes/codex7`, `repo/`, `repo.git/`, `upstream/`, `upstream.git/`, `repo_p4/`, `repo_p6/`, `repo_p8/`, `ol/`, scripts `mk.py`, `edit.py`, `cx.sh`, `cl.sh`, `owner_missing_marketplace.json`
- Marketplaces registered in the throwaway homes were removed with the hosts' own `marketplace remove` before deletion (`probe-marketplace` in codex, codex4, codex6, claude, claude4; `probe-marketplace-local` in claude8; a failed ssh add in P2 registered nothing).

Real configs, mtimes recorded before any host command and after cleanup (epoch seconds):

| File | Before | After |
|------|--------|-------|
| `~/.claude/plugins/known_marketplaces.json` | 1797397437 (Dec 16 14:03:57 2026) | 1797397437 |
| `~/.codex/config.toml` | 1794041698 (Nov 7 17:54:58 2026) | 1794041698 |
