/**
 * Shared semantic-release config factory for per-skill releases.
 *
 * Usage in skills/<name>/.releaserc.js:
 *   module.exports = require('../../release-config')('my-skill');
 *
 * A skill that is not ready for 1.0 stays on a 0.x line:
 *   module.exports = require('../../release-config')('my-skill', { preMajor: true });
 * With preMajor, a breaking change bumps the minor version instead of the major; feat and
 * fix keep their usual bumps. Semantic-release has no setting for a first version, so such
 * a skill also needs a baseline tag `my-skill@0.0.0` on a commit of main before its first
 * release; without it the first release is 1.0.0. Remove the option to release 1.0.0.
 */

// A commit that matches one of these is not passed to the analyzer's default rules, so a
// breaking change is no longer a major bump. The other types match no rule here and keep
// the defaults (feat: minor; fix and perf: patch).
const PRE_MAJOR_RULES = [{ breaking: true, release: "minor" }];

module.exports = function releaseConfig(skillName, options = {}) {
  const commitAnalyzer = options.preMajor
    ? ["@semantic-release/commit-analyzer", { releaseRules: PRE_MAJOR_RULES }]
    : "@semantic-release/commit-analyzer";
  return {
    branches: ["main"],
    plugins: [
      commitAnalyzer,
      "@semantic-release/release-notes-generator",
      ["@semantic-release/changelog", {
        changelogFile: "CHANGELOG.md"
      }],
      ["@semantic-release/exec", {
        prepareCmd: `uv run ../../tools/package_skill.py . ../../dist/`
      }],
      ["@semantic-release/exec", {
        prepareCmd: `uv run ../../tools/set_plugin_version.py ${skillName} \${nextRelease.version}`
      }],
      ["@semantic-release/github", {
        assets: [{ path: `../../dist/${skillName}.skill`, label: `${skillName} skill package` }]
      }],
      ["@semantic-release/git", {
        assets: [
          "package.json",
          "CHANGELOG.md",
          `../../plugins/${skillName}/plugin.json`,
          `../../plugins/${skillName}/.claude-plugin/plugin.json`,
          `../../plugins/${skillName}/skills/${skillName}/**`
        ],
        message: `chore(release): ${skillName}@\${nextRelease.version} [skip ci]`
      }]
    ]
  };
};
