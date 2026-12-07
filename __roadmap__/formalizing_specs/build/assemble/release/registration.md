# Registration and 0.x release config

**Goal**: Make the skill installable as a plugin and releasable as `formalizing-specs@0.1.0` on a 0.x line, with its standalone `.skill` archive.
**Pre-conditions**:
- [ ] `root_skill` is done
- [ ] The `spawning-agent-plugins` skill's workflow and its `references/versioning.md` read
- [ ] The commit analyzer's `releaseRules` behaviour looked up in its documentation, not recalled
**Success Gates**:
- ⬜ `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` passes
- ⬜ Re-running `uv run tools/assemble_plugin.py formalizing-specs` leaves `git status --porcelain plugins/` empty
- ⬜ With the skill's release config, the commit analyzer returns `minor` for a `feat`, `minor` for a breaking change and `patch` for a `fix`; with the other skills' config a breaking change still returns `major`
- ⬜ The tag `formalizing-specs@0.0.0` points at a commit in `main`'s history, locally and on `origin`
- ⬜ A release dry run announcing 0.1.0 for this skill and nothing for the others was run, or the reason it could not run on this branch is stated in the step 1 commit body
- ⬜ No `.lake/` directory exists under `plugins/` or in the packaged archive
**References**: [spec entry precedent](../../../../../plugin.spec.json) — the `designing-tests` entry; [release config](../../../../../release-config.js) — the shared factory

## Step 1: 0.x release line
**Goal**: Keep the skill on 0.x until the option is removed on purpose.
**Implementation Logic**:
`release-config.js` takes an optional second argument `{ preMajor: true }`. When set, the commit analyzer is configured with release rules that map a breaking change to `minor`, and leave `feat` at `minor` and `fix` at `patch`; without it the plugin list is exactly what it is today, so the other three skills are untouched. `skills/formalizing-specs/.releaserc.js` passes the option; `package.json` starts at `0.0.0`. Semantic-release has no setting for a first version, so a baseline tag `formalizing-specs@0.0.0` is created on the tip of `origin/main` and pushed: the first `feat` then releases 0.1.0. Check the analyzer directly with sample commits under both configs, then try `npx multi-semantic-release --dry-run`; a dry run may refuse a branch that is not `main` or need a token, in which case say so in the commit body.
**Deliverables**: `release-config.js` (parameter `options.preMajor`, constant `PRE_MAJOR_RULES`); `skills/formalizing-specs/.releaserc.js`; `skills/formalizing-specs/package.json`; tag `formalizing-specs@0.0.0`
**Consistency Checks**: `node -e "const c=require('./release-config.js'); const a=c('formalizing-specs',{preMajor:true}).plugins[0]; const b=c('designing-tests').plugins[0]; if(!Array.isArray(a)||!a[1].releaseRules.some(r=>r.breaking&&r.release==='minor')) process.exit(1); if(b!=='@semantic-release/commit-analyzer') process.exit(1)"` (expected: PASS)
**Consistency Checks**: `git merge-base --is-ancestor 'formalizing-specs@0.0.0' origin/main` (expected: PASS)
**Commit**: `build(release): let a skill stay on a 0.x line and start formalizing-specs there`

## Step 2: Plugin registration
**Goal**: Add the fourth sibling plugin through the generator, not by hand.
**Implementation Logic**:
Add a `plugins[]` entry to `plugin.spec.json`, copied from the `designing-tests` entry: name, `dir` `plugins/formalizing-specs`, `displayName` "Formalizing Specs", a description that starts with "Alpha.", `version_from` pointing at the skill's `package.json`, `skills`, keywords, the Codex category. Run `spawn_plugin.py --root . spawn --spec plugin.spec.json --dry-run`, read what it would write, then run it for real; it must write only the new sibling's manifests. Run `uv run tools/assemble_plugin.py formalizing-specs`. Confirm that neither the assembled tree nor the packaged archive contains `.lake/`; if the tools copy it, fix the exclusion in the tool in this step. Run `npm install` so `package-lock.json` gains the workspace entry. Validate the Claude manifest with `claude plugin validate`.
**Deliverables**: `plugin.spec.json` (entry `formalizing-specs`); `plugins/formalizing-specs/plugin.json`; `plugins/formalizing-specs/.claude-plugin/plugin.json`; `plugins/formalizing-specs/skills/formalizing-specs/`; `package-lock.json` (workspace entry `skills/formalizing-specs`)
**Consistency Checks**: `uv run skills/spawning-agent-plugins/scripts/check_plugin.py --root . --spec plugin.spec.json` (expected: PASS)
**Consistency Checks**: `uv run tools/assemble_plugin.py formalizing-specs && test -z "$(git status --porcelain plugins/)" && test -z "$(find plugins/formalizing-specs -name .lake)"` (expected: PASS)
**Commit**: `build(plugin): package formalizing-specs as a sibling plugin`

## Step 3: README and report index
**Goal**: Tell readers the skill exists and that it is an alpha.
**Implementation Logic**:
Add the row to the skills table in `README.md`, in alphabetical order, with the alpha mark, and correct the sentence that counts the skills. Update the status section of `__reports__/formal_spec_driven_dev/README.md`: the skill exists at 0.1.0; the next step is the trial.
**Deliverables**: `README.md` (row `formalizing-specs`); `__reports__/formal_spec_driven_dev/README.md` (status section)
**Consistency Checks**: `grep -q 'formalizing-specs' README.md && ! grep -q 'All three skills' README.md` (expected: PASS)
**Commit**: `docs(readme): list formalizing-specs as an alpha skill`
