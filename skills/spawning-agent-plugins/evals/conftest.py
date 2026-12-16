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

import json
import os
import subprocess
import sys
from pathlib import Path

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
    "run_git",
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


def without(spec: dict, key: str) -> dict:
    """A copy of `spec` lacking `key`."""
    return {k: v for k, v in spec.items() if k != key}


def spawn_into(tmp_path: Path, spec: dict) -> Path:
    """Write `spec` as `plugin.spec.json` in a fresh repository root under `tmp_path`, run
    `spawn` on it for real, and return that root."""
    root = tmp_path / "repo"
    root.mkdir()
    spec_path = tmp_path / "plugin.spec.json"
    spec_path.write_text(json.dumps(spec))
    spawn(load_spec(spec_path), root, force=False, dry_run=False)
    return root


def run_git(repo: Path, *args: str) -> str:
    """Run `git <args>` in `repo` and return its stdout; a failing command raises."""
    done = subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)
    return done.stdout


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


def pytest_report_header(config) -> str | None:
    """Name the scripts under test when `SPAWN_SCRIPTS_DIR` moved them off the skill's own."""
    return f"spawn scripts under test: {SCRIPTS_DIR} (SPAWN_SCRIPTS_DIR)" if os.environ.get("SPAWN_SCRIPTS_DIR") else None


def pytest_configure(config) -> None:
    config.addinivalue_line("markers", "confirm: scaffolding that checks one change once; culled before merge")
