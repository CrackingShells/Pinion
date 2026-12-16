"""Guards for the marketplace files `spawn` writes and `check_plugin` reads.

Every test spawns into a temp dir and reads the written files back, so each goes through the
interface a host installer or a maintainer uses. See `conftest.py` for the fixtures and for
`SPAWN_SCRIPTS_DIR`, which runs the same tests against an older export of the scripts.
"""

from __future__ import annotations

import json

import pytest
from conftest import (
    CLAUDE_MARKETPLACE,
    CODEX_MARKETPLACE,
    HUB_LOCAL_SPEC,
    NESTED_DEV_SPEC,
    ROOT_SPEC,
    SIBLINGS_SPEC,
    collect_problems,
    marketplace_entries,
    resolve_entry_dir,
    set_entry_source,
    set_json_key,
    append_marketplace_entry,
    spawn_into,
    strip_json_key,
    without,
    write_legacy_pinned_marketplaces,
)

PINNING_ANCHOR = "traps.md#marketplace-source-pinning"

# (row id, spec, ecosystem, plugin, directory it must resolve to inside the checkout, its manifest)
SAME_REPO_ENTRIES = [
    ("root-claude", ROOT_SPEC, "claude", "solo", ".", ".claude-plugin/plugin.json"),
    ("root-codex", ROOT_SPEC, "codex", "solo", ".", "plugin.json"),
    ("sibling-claude", SIBLINGS_SPEC, "claude", "beta", "plugins/beta", ".claude-plugin/plugin.json"),
    ("sibling-codex", SIBLINGS_SPEC, "codex", "beta", "plugins/beta", "plugin.json"),
    ("nested-dev-claude", NESTED_DEV_SPEC, "claude", "alpha-dev", "plugins/alpha/dev", ".claude-plugin/plugin.json"),
]


@pytest.mark.parametrize(
    "spec, ecosystem, plugin, expected_dir, manifest",
    [row[1:] for row in SAME_REPO_ENTRIES],
    ids=[row[0] for row in SAME_REPO_ENTRIES],
)
def test_same_repo_entry_resolves_inside_the_checkout(tmp_path, spec, ecosystem, plugin, expected_dir, manifest):
    """Guard. A host installer adding the marketplace from a checkout (a fork, a branch, a local
    path) must install that checkout's plugin directory, never clone another repository.
    Catches a sibling or dev entry written as a `git-subdir` that pins upstream."""
    root = spawn_into(tmp_path, spec)
    source = marketplace_entries(root, ecosystem)[plugin]["source"]

    resolved = resolve_entry_dir(root, source, ecosystem)

    assert resolved == (root / expected_dir).resolve(), (
        f"{ecosystem} marketplace entry {plugin!r} has source {source!r}: expected it to resolve to "
        f"{expected_dir!r} inside the checkout, resolved to {resolved!r}"
    )
    own_manifest = json.loads((resolved / manifest).read_text())
    assert own_manifest["name"] == plugin, (
        f"{ecosystem} entry {plugin!r} resolves to {resolved}, whose {manifest} names {own_manifest['name']!r}"
    )


@pytest.mark.parametrize(
    "spec",
    [ROOT_SPEC, SIBLINGS_SPEC, NESTED_DEV_SPEC, HUB_LOCAL_SPEC],
    ids=["root", "siblings", "nested-dev", "hub-local"],
)
def test_checker_accepts_what_the_generator_writes(tmp_path, spec):
    """Guard. A maintainer runs the generator and then the checker on the same tree: the two
    tools must agree. Catches a checker still demanding the source shape the generator dropped."""
    root = spawn_into(tmp_path, spec)

    problems = collect_problems(root, tmp_path / "plugin.spec.json")

    assert problems == [], f"checker reported problems on a tree spawned from {spec['description']!r}: {problems}"


# (row id, the spec's `repository`, the url the 1.1.0 entries cloned)
SELF_PINNED_URLS = [
    ("own-url", "https://github.com/example-invalid/upstream", "https://github.com/example-invalid/upstream"),
    ("own-url-dot-git", "https://github.com/example-invalid/upstream", "https://github.com/example-invalid/upstream.git"),
    ("own-url-trailing-slash", "https://github.com/example-invalid/upstream", "https://github.com/example-invalid/upstream/"),
    ("repository-dot-git", "https://github.com/example-invalid/upstream.git", "https://github.com/example-invalid/upstream"),
    ("repository-trailing-slash", "https://github.com/example-invalid/upstream/", "https://github.com/example-invalid/upstream.git"),
]
LEGACY_PLUGINS = {"alpha": "plugins/alpha"}
ONE_SIBLING = {**SIBLINGS_SPEC, "plugins": SIBLINGS_SPEC["plugins"][:1]}


@pytest.mark.parametrize(
    "repository, url",
    [row[1:] for row in SELF_PINNED_URLS],
    ids=[row[0] for row in SELF_PINNED_URLS],
)
def test_legacy_self_pinned_entry_is_a_note_not_a_problem(tmp_path, repository, url):
    """Guard. A repo spawned by 1.1.0 never self-heals, so the checker must keep passing it
    while telling its owner, in a note, to repair the entries that pin installs to upstream.
    Catches the advisory landing in `problems` (a green repo turns red), going missing, or
    comparing the two spellings of one repository unevenly."""
    root = spawn_into(tmp_path, {**ONE_SIBLING, "repository": repository})
    write_legacy_pinned_marketplaces(root, url, LEGACY_PLUGINS)
    notes: list[str] = []

    problems = collect_problems(root, notes=notes)

    pinning_notes = [n for n in notes if PINNING_ANCHOR in n]
    assert problems == [], f"legacy entry cloning {url!r} (repository {repository!r}) must not be a problem, got {problems}"
    assert len(pinning_notes) == 2, (
        f"legacy entries cloning {url!r} (repository {repository!r}): expected one note per marketplace file (2), got {pinning_notes}"
    )
    all_notes = "\n".join(pinning_notes)
    for fragment in ("alpha", CLAUDE_MARKETPLACE, CODEX_MARKETPLACE):
        assert fragment in all_notes, f"legacy entries cloning {url!r}: no note names {fragment!r}: {pinning_notes}"


# (row id, url a `git-subdir` entry clones): other repositories, one a near miss of the own url
OTHER_REPOSITORY_URLS = [
    ("another-repository", "https://github.com/example-invalid/another-repository.git"),
    ("near-miss-name", "https://github.com/example-invalid/upstream-tools"),
]


@pytest.mark.parametrize(
    "url", [row[1] for row in OTHER_REPOSITORY_URLS], ids=[row[0] for row in OTHER_REPOSITORY_URLS]
)
def test_cross_repo_git_subdir_entry_gets_no_pinning_note(tmp_path, url):
    """Guard. A hub catalogue legitimately lists plugins that live in other repositories as
    `git-subdir` entries; the pinning advisory is for same-repo marketplaces only.
    Catches an advisory that fires on any `git-subdir` entry, or on a url that merely starts
    like the repository's own."""
    root = spawn_into(tmp_path, ONE_SIBLING)
    write_legacy_pinned_marketplaces(root, url, LEGACY_PLUGINS)
    notes: list[str] = []

    problems = collect_problems(root, notes=notes)

    pinning_notes = [n for n in notes if PINNING_ANCHOR in n]
    assert problems == [], f"cross-repo entry cloning {url!r} must not be a problem, got {problems}"
    assert pinning_notes == [], f"cross-repo entry cloning {url!r} must get no pinning note, got {pinning_notes}"


# (row id, source of a hub-shaped entry for a plugin of another repository)
HUB_SHAPED_SOURCES = [
    ("url-with-path", {"source": "url", "url": "https://github.com/example-invalid/other.git", "path": "plugins/x"}),
    ("github", {"source": "github", "repo": "example-invalid/other"}),
]


@pytest.mark.parametrize(
    "source", [row[1] for row in HUB_SHAPED_SOURCES], ids=[row[0] for row in HUB_SHAPED_SOURCES]
)
def test_hub_shaped_entry_for_another_repository_is_neither_problem_nor_note(tmp_path, source):
    """Guard. A Claude catalogue entry whose `source` names another repository (`url` with a
    `path`, or `github`) is not a path in this checkout, so the checker neither looks for a
    plugin at that path nor advises on it.
    Catches a checker that reads any dict carrying a `path` as repo-local.
    Claude only: the checker reads Codex entries solely by the names of plugins found on disk,
    so an unknown Codex entry is never inspected and a Codex row would assert nothing."""
    root = spawn_into(tmp_path, ONE_SIBLING)
    entry = {"name": "x", "source": source, "description": "A plugin of another repository."}
    append_marketplace_entry(root, CLAUDE_MARKETPLACE, entry)
    notes: list[str] = []

    problems = collect_problems(root, notes=notes)

    pinning_notes = [n for n in notes if PINNING_ANCHOR in n]
    assert problems == [], f"hub-shaped entry with source {source!r} must not be a problem, got {problems}"
    assert pinning_notes == [], f"hub-shaped entry with source {source!r} must get no pinning note, got {pinning_notes}"


# (row id, spec): none names an owner Claude Code would accept (an object with a `name`)
OWNERLESS_SPECS = [
    ("author-absent", without(SIBLINGS_SPEC, "author")),
    ("author-without-name", {**SIBLINGS_SPEC, "author": {"email": "a@b.c"}}),
]


@pytest.mark.parametrize("spec", [row[1] for row in OWNERLESS_SPECS], ids=[row[0] for row in OWNERLESS_SPECS])
def test_generator_refuses_a_claude_marketplace_without_an_owner(tmp_path, capsys, spec):
    """Guard. Claude Code refuses to add, validate or install a marketplace with no `owner`,
    and Codex accepts the same file, so only a Claude user sees it, at install time.
    Catches a generator that writes the owner-less file instead of stopping."""
    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, spec)

    err = capsys.readouterr().err
    assert stopped.value.code == 2, f"spec author {spec.get('author')!r}: expected exit code 2, got {stopped.value.code!r}"
    assert not (tmp_path / "repo" / CLAUDE_MARKETPLACE).exists(), (
        f"spec author {spec.get('author')!r}: a Claude marketplace file was written"
    )
    assert "owner" in err and "author" in err, (
        f"spec author {spec.get('author')!r}: the refusal must name `owner` and `author`, got {err!r}"
    )


def test_checker_reports_a_claude_marketplace_without_an_owner(tmp_path):
    """Guard. A marketplace file edited by hand, or written by an older generator, can lack
    `owner`; the checker is where its owner learns that Claude Code will refuse it.
    Catches a checker that stays silent."""
    root = spawn_into(tmp_path, SIBLINGS_SPEC)
    strip_json_key(root, CLAUDE_MARKETPLACE, "owner")

    problems = collect_problems(root)

    owner_problems = [p for p in problems if "owner" in p and CLAUDE_MARKETPLACE in p]
    assert len(owner_problems) == 1, f"marketplace file without owner: expected one owner problem, got {problems}"


@pytest.mark.parametrize("owner", ["x", {"email": "a@b.c"}], ids=["string", "object-without-name"])
def test_checker_reports_a_claude_marketplace_whose_owner_is_not_a_named_object(tmp_path, owner):
    """Guard. `owner` must be an object with a `name`; Claude Code refuses any other value.
    Catches a checker that accepts any truthy `owner`."""
    root = spawn_into(tmp_path, SIBLINGS_SPEC)
    set_json_key(root, CLAUDE_MARKETPLACE, "owner", owner)

    problems = collect_problems(root)

    owner_problems = [p for p in problems if "owner" in p and CLAUDE_MARKETPLACE in p]
    assert len(owner_problems) == 1, f"marketplace owner {owner!r}: expected one owner problem, got {problems}"


def test_checker_reports_a_codex_source_that_is_not_an_object(tmp_path):
    """Guard. Codex accepts only the object form of a marketplace `source`; a maintainer who
    pastes Claude's string form into the Codex file must be told, not met with a crash.
    Catches a checker that raises on a non-object `source`."""
    root = spawn_into(tmp_path, ONE_SIBLING)
    set_entry_source(root, CODEX_MARKETPLACE, "alpha", "./plugins/alpha")

    problems = collect_problems(root)

    object_problems = [p for p in problems if CODEX_MARKETPLACE in p and "must be an object" in p and "alpha" in p]
    assert len(object_problems) == 1, f"Codex source './plugins/alpha' as a string: expected one problem, got {problems}"
