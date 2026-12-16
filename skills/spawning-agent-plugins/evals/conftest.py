"""Shared fixtures for every test module in `evals/`.

One module, so nothing is copy-pasted between test files.

`SCRIPTS_DIR` is where `spawn_plugin` and `check_plugin` are imported from: this skill's
`scripts/` by default, or the directory named by the env var `SPAWN_SCRIPTS_DIR`. The switch
exists to see a guard red against an older export of the scripts, for example
`git show <rev>:skills/spawning-agent-plugins/scripts/spawn_plugin.py` written next to its
`check_plugin.py`. Test modules import the two scripts through this module, never from their
own `sys.path` edits, so one switch moves the whole suite.

Every spec built here sets `author`: Claude Code refuses a marketplace without an `owner`.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(os.environ.get("SPAWN_SCRIPTS_DIR") or SKILL_ROOT / "scripts").resolve()

sys.path.insert(0, str(SCRIPTS_DIR))
from check_plugin import collect_problems  # noqa: E402  (needs the sys.path.insert above)
from spawn_plugin import load_spec, spawn  # noqa: E402

__all__ = [
    "SCRIPTS_DIR",
    "SKILL_ROOT",
    "collect_problems",
    "load_spec",
    "spawn",
    "spawn_into",
    "git_repo",
    "without_git_on_path",
    "git_worktree",
    "commit_and_clone",
    "run_git",
    "is_git_ignored",
    "tree_digest",
    "changed_paths",
    "marketplace_names",
    "gitignore_text",
    "live_host",
    "throwaway_homes",
    "host",
    "sentinel_upstream",
    "sentinel_checkout",
    "installed_token",
    "add_and_install",
    "marketplace_entries",
    "resolve_entry_dir",
    "write_legacy_pinned_marketplaces",
    "strip_json_key",
    "set_json_key",
    "append_marketplace_entry",
    "set_entry_source",
    "without",
    "CLAUDE_MARKETPLACE",
    "CODEX_MARKETPLACE",
    "ROOT_SPEC",
    "SIBLINGS_SPEC",
    "NESTED_DEV_SPEC",
    "HUB",
    "HUB_NAME",
    "HUB_SPEC",
    "HUB_LOCAL_SPEC",
    "HUB_LOCAL_DEV_SPEC",
]

CLAUDE_MARKETPLACE = ".claude-plugin/marketplace.json"
CODEX_MARKETPLACE = ".agents/plugins/marketplace.json"
_MARKETPLACE_FILES = {"claude": CLAUDE_MARKETPLACE, "codex": CODEX_MARKETPLACE}

_AUTHOR = {"name": "Example Maintainer", "email": "maintainer@example.invalid"}
_REPOSITORY = "https://github.com/example-invalid/upstream"

# Equivalence classes of same-repo marketplace entries.
# A single plugin rooted at the repository root.
ROOT_SPEC = {
    "name": "solo",
    "description": "A plugin rooted at the repository root.",
    "author": _AUTHOR,
    "repository": _REPOSITORY,
}
# Two sibling plugins under `plugins/`.
SIBLINGS_SPEC = {
    "name": "pair",
    "description": "Two sibling plugins in one repository.",
    "author": _AUTHOR,
    "repository": _REPOSITORY,
    "plugins": [
        {"name": "alpha", "dir": "plugins/alpha", "description": "First sibling."},
        {"name": "beta", "dir": "plugins/beta", "description": "Second sibling."},
    ],
}
# A sibling that carries a maintainer dev plugin nested inside its own directory.
NESTED_DEV_SPEC = {
    "name": "pair",
    "description": "A sibling plugin with a nested dev plugin.",
    "author": _AUTHOR,
    "repository": _REPOSITORY,
    "plugins": [
        {
            "name": "alpha",
            "dir": "plugins/alpha",
            "description": "First sibling.",
            "dev": {"name": "alpha-dev", "description": "Maintainer skills for alpha."},
        },
    ],
}
# Hub mode: another repository owns the marketplace named HUB_NAME, so this repo writes none of
# its own, unless `marketplace.local` opts into the `<name>-local` pair.
HUB = "https://github.com/example-invalid/hub"
HUB_NAME = "example-hub"
HUB_SPEC = {
    **SIBLINGS_SPEC,
    "marketplace": {"hub": HUB},
    "claude_marketplace": {"name": HUB_NAME},
    "codex": {"marketplace_name": HUB_NAME},
}
HUB_LOCAL_SPEC = {**HUB_SPEC, "marketplace": {"hub": HUB, "local": True}}
HUB_LOCAL_DEV_SPEC = {**HUB_LOCAL_SPEC, "plugins": [*NESTED_DEV_SPEC["plugins"], SIBLINGS_SPEC["plugins"][1]]}


def without(spec: dict, key: str) -> dict:
    """A copy of `spec` lacking `key`."""
    return {k: v for k, v in spec.items() if k != key}


def spawn_into(tmp_path: Path, spec: dict, name: str = "repo", *, force: bool = False, dry_run: bool = False) -> Path:
    """Write `spec` as `plugin.spec.json` (`<name>.spec.json` for a `name` other than the
    default) beside the repository root `tmp_path/<name>` (created unless it exists), run `spawn`
    on it (really, or as a dry run; with `force` or not), and return that root."""
    root = tmp_path / name
    root.mkdir(exist_ok=True)
    spec_path = tmp_path / ("plugin.spec.json" if name == "repo" else f"{name}.spec.json")
    spec_path.write_text(json.dumps(spec))
    spawn(load_spec(spec_path), root, force=force, dry_run=dry_run)
    return root


def git_repo(tmp_path: Path, gitignore: str | None = None, name: str = "repo") -> Path:
    """A fresh git work tree at `tmp_path/<name>`, holding a `.gitignore` with exactly the text
    `gitignore` when that is not None. Returns its root."""
    root = tmp_path / name
    root.mkdir()
    run_git(root, "init", "-q", "-b", "main")
    if gitignore is not None:
        (root / ".gitignore").write_text(gitignore)
    return root


def git_worktree(tmp_path: Path, name: str = "repo") -> Path:
    """A linked work tree at `tmp_path/<name>` of a repository kept at `tmp_path/origin`: its `.git`
    is a file, not a directory. Returns its root."""
    origin = git_repo(tmp_path, name="origin")
    run_git(origin, *_GIT_IDENTITY, "commit", "-q", "--allow-empty", "-m", "fixture")
    root = tmp_path / name
    run_git(origin, "worktree", "add", "-q", "--detach", str(root))
    return root


def commit_and_clone(tmp_path: Path, root: Path, name: str = "clone") -> Path:
    """Commit everything git does not ignore in the work tree `root` and `git clone` it to
    `tmp_path/<name>`, the checkout a CI job starts from. Returns the clone's root."""
    run_git(root, "add", "-A")
    run_git(root, *_GIT_IDENTITY, "commit", "-q", "-m", "fixture")
    run_git(tmp_path, "clone", "-q", str(root), str(tmp_path / name))
    return tmp_path / name


def without_git_on_path(monkeypatch, tmp_path: Path) -> None:
    """Make `git` unfindable for the rest of the test: `PATH` becomes one empty directory."""
    empty = tmp_path / "empty-bin"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))


def run_git(repo: Path, *args: str) -> str:
    """Run `git <args>` in `repo` and return its stdout; a failing command raises."""
    done = subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)
    return done.stdout


def is_git_ignored(repo: Path, rel: str) -> bool:
    """Whether git, run in the work tree `repo`, ignores the path `rel` (`git check-ignore`'s
    own verdict); any other outcome of the command raises."""
    done = subprocess.run(["git", "check-ignore", "-q", "--", rel], cwd=repo, capture_output=True, text=True)
    return {0: True, 1: False}[done.returncode]


def tree_digest(root: Path) -> dict[str, str]:
    """Every path under `root` except git's own directory, mapped to the sha256 of its bytes
    (`<dir>` for a directory): two digests are equal exactly when nothing was written, changed,
    created or removed in between."""
    digest = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" not in rel.parts:
            digest[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "<dir>"
    return digest


def changed_paths(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """The paths whose entry differs between two `tree_digest` results, added or removed ones included."""
    return sorted(rel for rel in before.keys() | after.keys() if before.get(rel) != after.get(rel))


def gitignore_text(root: Path) -> str:
    """The text of `root`'s `.gitignore`, empty when it has none."""
    path = root / ".gitignore"
    return path.read_text() if path.exists() else ""


def marketplace_names(root: Path) -> dict[str, str]:
    """The `name` of each marketplace file `root` holds, keyed by its path relative to `root`."""
    return {
        rel: json.loads((root / rel).read_text())["name"]
        for rel in (CLAUDE_MARKETPLACE, CODEX_MARKETPLACE)
        if (root / rel).exists()
    }


def marketplace_entries(root: Path, ecosystem: str) -> dict:
    """The `plugins[]` entries of `root`'s `ecosystem` marketplace file ("claude" or
    "codex"), keyed by plugin name."""
    data = json.loads((root / _MARKETPLACE_FILES[ecosystem]).read_text())
    return {entry["name"]: entry for entry in data["plugins"]}


def resolve_entry_dir(root: Path, source, ecosystem: str) -> Path | None:
    """Where the `ecosystem` host ("claude" or "codex") would look for a plugin whose marketplace
    `source` is `source`, for a marketplace added from the checkout `root`; None when the source
    does not resolve to a directory inside that checkout.

    Written from the hosts' documented shapes, not from the checker. Claude Code accepts a
    `"./x"` string, or a dict whose `source` is `local` with a `path`. Codex accepts only the
    dict. Anything else, `git-subdir` or any dict carrying a `url`, clones another repository
    and so is not local.
    """
    is_dict = isinstance(source, dict)
    if isinstance(source, str) and ecosystem == "claude":
        rel = source
    elif is_dict and source.get("source") == "local" and "url" not in source:
        rel = source.get("path")
    else:
        return None
    if not isinstance(rel, str) or not rel.startswith("./"):
        return None
    resolved = (root / rel).resolve()
    inside = resolved == root.resolve() or root.resolve() in resolved.parents
    return resolved if inside else None


def write_legacy_pinned_marketplaces(root: Path, url: str, plugins: dict[str, str]) -> None:
    """Overwrite both marketplace files of `root` in the shape spawning-agent-plugins 1.1.0
    wrote: each plugin in `plugins` (name -> dir) a `git-subdir` entry cloning `url`."""
    claude = {
        "name": "legacy-marketplace",
        "description": "Marketplace written by 1.1.0.",
        "owner": _AUTHOR,
        "plugins": [
            {
                "name": name,
                "source": {"source": "git-subdir", "url": url, "path": f"./{dir_}"},
                "description": f"{name} plugin.",
            }
            for name, dir_ in plugins.items()
        ],
    }
    codex = {
        "name": "legacy-marketplace",
        "interface": {"displayName": "legacy"},
        "plugins": [
            {
                "name": name,
                "source": {"source": "git-subdir", "url": url, "path": f"./{dir_}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Developer Tools",
            }
            for name, dir_ in plugins.items()
        ],
    }
    (root / CLAUDE_MARKETPLACE).write_text(json.dumps(claude, indent=2) + "\n")
    (root / CODEX_MARKETPLACE).write_text(json.dumps(codex, indent=2) + "\n")


def strip_json_key(root: Path, rel: str, key: str) -> None:
    """Rewrite the JSON object at `root/rel` without its top-level `key`."""
    path = root / rel
    data = json.loads(path.read_text())
    del data[key]
    path.write_text(json.dumps(data, indent=2) + "\n")


def set_json_key(root: Path, rel: str, key: str, value) -> None:
    """Rewrite the JSON object at `root/rel` with its top-level `key` set to `value`."""
    path = root / rel
    data = json.loads(path.read_text())
    data[key] = value
    path.write_text(json.dumps(data, indent=2) + "\n")


def append_marketplace_entry(root: Path, rel: str, entry: dict) -> None:
    """Append `entry` to the `plugins` list of the marketplace file at `root/rel`."""
    path = root / rel
    data = json.loads(path.read_text())
    data["plugins"].append(entry)
    path.write_text(json.dumps(data, indent=2) + "\n")


def set_entry_source(root: Path, rel: str, name: str, source) -> None:
    """Rewrite the marketplace file at `root/rel` so plugin `name` has `source`."""
    path = root / rel
    data = json.loads(path.read_text())
    for entry in data["plugins"]:
        if entry["name"] == name:
            entry["source"] = source
    path.write_text(json.dumps(data, indent=2) + "\n")


# Live suite: the real `claude` and `codex` CLIs, in throwaway homes, never the user's own.
HOST_TIMEOUT_SECONDS = 120
_HOST_HOME_VARS = {"claude": ("CLAUDE_CONFIG_DIR",), "codex": ("CODEX_HOME", "HOME")}
_GIT_IDENTITY = ("-c", "user.name=Live Suite", "-c", "user.email=live@example.invalid")


@pytest.fixture
def live_host(request) -> str:
    """The host name ("claude" or "codex") a test is parametrized with (`indirect=True`);
    skips the test unless `SPAWN_LIVE=1` is set and that host's CLI is on `PATH`."""
    name = request.param
    if os.environ.get("SPAWN_LIVE") != "1":
        pytest.skip("live install tests drive the real host CLIs: set SPAWN_LIVE=1 to run them")
    if shutil.which(name) is None:
        pytest.skip(f"the `{name}` CLI is not on PATH, so its live install test cannot run")
    return name


def throwaway_homes(tmp_path: Path) -> dict[str, str]:
    """An environment for a host command whose config, caches and `HOME` all live under
    `tmp_path/home`, so the user's own `~/.claude` and `~/.codex` are never read or written."""
    home = tmp_path / "home"
    claude, codex = home / ".claude", home / ".codex"
    for path in (claude, codex):
        path.mkdir(parents=True)
    return {**os.environ, "HOME": str(home), "CLAUDE_CONFIG_DIR": str(claude), "CODEX_HOME": str(codex)}


def host(name: str, *args: str, env: dict, cwd: Path, tmp_path: Path) -> subprocess.CompletedProcess:
    """Run `<name> <args>` (`name` is "claude" or "codex") in `cwd` with `env`, and return the
    finished process; a non-zero exit fails with host, command and both output streams.

    Refuses to run at all unless every home variable that host reads is set to a path under
    `tmp_path`: one missing variable would send the command to the user's real configuration.
    """
    root = tmp_path.resolve()
    for var in _HOST_HOME_VARS[name]:
        value = env.get(var)
        if not value or root not in Path(value).resolve().parents:
            raise RuntimeError(f"refusing to run `{name}`: {var}={value!r} is not a path under {root}")
    done = subprocess.run(
        [name, *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=HOST_TIMEOUT_SECONDS, stdin=subprocess.DEVNULL
    )
    if done.returncode != 0:
        raise RuntimeError(
            f"`{name} {' '.join(args)}` exited {done.returncode}\nstdout: {done.stdout}\nstderr: {done.stderr}"
        )
    return done


def _plant_sentinels(root: Path, spec: dict) -> dict[str, str]:
    """Write `SENTINEL-<uuid4>` into each `plugins[]` plugin's `skills/<name>/SKILL.md` under
    `root`, a git work tree, commit the tree, and return the tokens by plugin name."""
    tokens = {}
    for plugin in spec["plugins"]:
        token = f"SENTINEL-{uuid.uuid4()}"
        skill = root / plugin["dir"] / "skills" / plugin["name"] / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text(f"---\nname: {plugin['name']}\ndescription: Carries {token}.\n---\n\n{token}\n")
        tokens[plugin["name"]] = token
    run_git(root, "add", "-A")
    run_git(root, *_GIT_IDENTITY, "commit", "-q", "-m", "fixture")
    return tokens


def sentinel_upstream(tmp_path: Path, spec: dict) -> tuple[str, dict[str, str]]:
    """The stand-in for the repository `spec` names as upstream: a bare repository holding
    `spec`'s plugin layout with its own sentinels. Returns its `file://` URL and the tokens."""
    bare = tmp_path / "upstream.git"
    url = bare.as_uri()
    git_repo(tmp_path, name="upstream")
    work = spawn_into(tmp_path, {**spec, "repository": url}, name="upstream")
    tokens = _plant_sentinels(work, spec)
    run_git(work, "clone", "-q", "--bare", ".", str(bare))
    return url, tokens


def sentinel_checkout(tmp_path: Path, spec: dict, repository: str) -> tuple[Path, dict[str, str]]:
    """The checkout a contributor adds the marketplace from: `spec` spawned with `repository`
    as its upstream URL, each plugin carrying its own sentinel. Returns its root and the tokens."""
    git_repo(tmp_path)
    root = spawn_into(tmp_path, {**spec, "repository": repository})
    return root, _plant_sentinels(root, spec)


def installed_token(name: str, env: dict, market: str, plugin: str) -> str | None:
    """The sentinel in the `plugin` tree host `name` installed from `market` into its throwaway
    home, or None when nothing is installed there. Both hosts keep the tree at
    `<home>/plugins/cache/<market>/<plugin>/<version>/` (`01-findings` P5)."""
    home = Path(env[_HOST_HOME_VARS[name][0]])
    for skill in sorted(home.glob(f"plugins/cache/{market}/{plugin}/*/skills/{plugin}/SKILL.md")):
        return next(line for line in skill.read_text().splitlines() if line.startswith("SENTINEL-"))
    return None


def add_and_install(name: str, tmp_path: Path, root: Path, plugins: list[str]) -> dict[str, str | None]:
    """Add the checkout `root` as a marketplace to host `name` in throwaway homes, install each
    of `plugins`, and return the sentinel each installed tree carries (None: nothing installed)."""
    env = throwaway_homes(tmp_path)
    market = marketplace_names(root)[_MARKETPLACE_FILES[name]]
    add, install = {
        "claude": (("plugin", "marketplace", "add"), ("plugin", "install")),
        "codex": (("plugin", "marketplace", "add"), ("plugin", "add")),
    }[name]
    host(name, *add, str(root), env=env, cwd=tmp_path, tmp_path=tmp_path)
    for plugin in plugins:
        host(name, *install, f"{plugin}@{market}", env=env, cwd=tmp_path, tmp_path=tmp_path)
    return {plugin: installed_token(name, env, market, plugin) for plugin in plugins}


def pytest_report_header(config) -> str | None:
    """Name the scripts under test when `SPAWN_SCRIPTS_DIR` moved them off the skill's own."""
    return f"spawn scripts under test: {SCRIPTS_DIR} (SPAWN_SCRIPTS_DIR)" if os.environ.get("SPAWN_SCRIPTS_DIR") else None


def pytest_configure(config) -> None:
    config.addinivalue_line("markers", "confirm: scaffolding that checks one change once; culled before merge")
