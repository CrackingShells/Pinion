"""Guards for the opt-in local marketplace of a hub-mode repository (`marketplace.local`).

Hub mode means another repository owns the marketplace, so this repo normally writes none.
`"marketplace": {"hub": ..., "local": true}` opts into a gitignored `<name>-local` pair that a
maintainer adds from a checkout to test it. Every test spawns into a temp dir (a real git work
tree where git matters) and reads back what a maintainer or the checker would see. See
`conftest.py` for the fixtures and for `SPAWN_SCRIPTS_DIR`, which runs the same tests against an
older export of the scripts.
"""

from __future__ import annotations

import os
import shutil

import pytest
from conftest import (
    CLAUDE_MARKETPLACE,
    CODEX_MARKETPLACE,
    HUB,
    HUB_LOCAL_DEV_SPEC,
    HUB_LOCAL_SPEC,
    HUB_NAME,
    HUB_SPEC,
    SIBLINGS_SPEC,
    changed_paths,
    collect_problems,
    commit_and_clone,
    git_repo,
    git_worktree,
    gitignore_text,
    is_git_ignored,
    marketplace_entries,
    marketplace_names,
    run_git,
    set_json_key,
    spawn_into,
    tree_digest,
    without_git_on_path,
)

TRACKED_ANCHOR = "traps.md#hub-branch-testing"
NESTED_MARKETPLACE = "plugins/alpha/.claude-plugin/marketplace.json"
SPEC_FILE = "plugin.spec.json"

# (row id, spec, marketplace files written -> their name, whether `.gitignore` is written)
LOCAL_OUTPUT_ROWS = [
    ("local-true", HUB_LOCAL_SPEC, {CLAUDE_MARKETPLACE: "pair-local", CODEX_MARKETPLACE: "pair-local"}, True),
    ("local-absent", HUB_SPEC, {}, False),
    ("local-false", {**HUB_SPEC, "marketplace": {"hub": HUB, "local": False}}, {}, False),
]


@pytest.mark.parametrize(
    "spec, expected_names, gitignore_written",
    [row[1:] for row in LOCAL_OUTPUT_ROWS],
    ids=[row[0] for row in LOCAL_OUTPUT_ROWS],
)
def test_hub_marketplace_output_follows_local(tmp_path, spec, expected_names, gitignore_written):
    """Guard. In hub mode a maintainer gets a marketplace only by opting in, and then one named
    `<name>-local`: a copy named like the hub's would replace it on the machines that add both.
    Catches a `local` key that is ignored, a local marketplace that reuses the hub's name, and
    one written without the opt-in."""
    root = spawn_into(tmp_path, spec)

    names = marketplace_names(root)

    assert names == expected_names, (
        f"hub-mode spec with marketplace {spec['marketplace']!r} (hub marketplace is named {HUB_NAME!r}): "
        f"expected marketplace files {expected_names}, found {names}"
    )
    assert (root / ".gitignore").exists() == gitignore_written, (
        f"hub-mode spec with marketplace {spec['marketplace']!r}: expected .gitignore written: {gitignore_written}"
    )


def test_regenerating_the_local_marketplace_drops_a_plugin_removed_from_the_spec(tmp_path):
    """Guard. The local pair is derived from the spec and gitignored, so a maintainer who removes
    a plugin from the spec and runs `spawn` again must not keep installing it from a stale entry.
    Catches a local marketplace merged into the old file instead of regenerated."""
    root = spawn_into(tmp_path, HUB_LOCAL_SPEC)

    spawn_into(tmp_path, {**HUB_LOCAL_SPEC, "plugins": HUB_LOCAL_SPEC["plugins"][:1]})

    listed = {eco: sorted(marketplace_entries(root, eco)) for eco in ("claude", "codex")}
    assert listed == {"claude": ["alpha"], "codex": ["alpha"]}, (
        f"spec with plugins alpha and beta, regenerated after beta was removed: expected only alpha listed, got {listed}"
    )


# (row id, `.gitignore` the repository already has, paths that file must keep ignoring)
GITIGNORE_ROWS = [
    ("no-gitignore", None, []),
    ("no-trailing-newline", "dist/", ["dist/build.js"]),
    (
        "negation-after-the-rule",
        "/.claude-plugin/marketplace.json\n/.agents/plugins/marketplace.json\n!/.claude-plugin/marketplace.json\n",
        [],
    ),
]


@pytest.mark.parametrize(
    "gitignore, kept_ignored", [row[1:] for row in GITIGNORE_ROWS], ids=[row[0] for row in GITIGNORE_ROWS]
)
def test_local_marketplace_paths_are_git_ignored(tmp_path, gitignore, kept_ignored):
    """Guard. The local pair must never be committed (it would publish a second marketplace
    beside the hub), so git itself must ignore exactly the two files at the root, and running
    `spawn` again must leave `.gitignore` as it is.
    Catches a line appended twice, a pattern that is misspelt or a bare `marketplace.json` (hiding a real
    marketplace file in a subdirectory), and a line joined onto the last line of a file that
    lacks a trailing newline (which un-ignores the rule that line held), and a rule that is
    present in the file but undone by a negation below it (git is the judge, not the text)."""
    root = git_repo(tmp_path, gitignore)
    spawn_into(tmp_path, HUB_LOCAL_SPEC)
    once = gitignore_text(root)

    spawn_into(tmp_path, HUB_LOCAL_SPEC)

    twice = gitignore_text(root)
    not_ignored = [rel for rel in (CLAUDE_MARKETPLACE, CODEX_MARKETPLACE) if not is_git_ignored(root, rel)]
    lost = [rel for rel in kept_ignored if not is_git_ignored(root, rel)]
    assert not_ignored == [], f"pre-existing .gitignore {gitignore!r}: git does not ignore {not_ignored}; .gitignore is {twice!r}"
    assert not is_git_ignored(root, NESTED_MARKETPLACE), (
        f"pre-existing .gitignore {gitignore!r}: git ignores {NESTED_MARKETPLACE}, a file the spawn never writes; .gitignore is {twice!r}"
    )
    assert lost == [], f"pre-existing .gitignore {gitignore!r}: rules it held stopped applying to {lost}; .gitignore is {twice!r}"
    assert twice == once, f"pre-existing .gitignore {gitignore!r}: a second spawn changed it from {once!r} to {twice!r}"


# (row id, the marketplace file that is tracked, whether `--force` is given)
REFUSAL_ROWS = [
    ("claude-file-tracked", CLAUDE_MARKETPLACE, False),
    ("codex-file-tracked", CODEX_MARKETPLACE, False),
    ("claude-file-tracked-with-force", CLAUDE_MARKETPLACE, True),
]


@pytest.mark.parametrize("tracked, force", [row[1:] for row in REFUSAL_ROWS], ids=[row[0] for row in REFUSAL_ROWS])
def test_spawn_refuses_to_overwrite_a_tracked_marketplace(tmp_path, capsys, tracked, force):
    """Guard. A hub-mode repo whose git index holds a marketplace file has a committed
    marketplace beside the hub's; `spawn` regenerates the local pair on every run and must not
    destroy that file, nor write anything else, but say what to do.
    `--force` overwrites generated manifests, never a committed marketplace.
    Catches a refusal that looks at only one of the two files, that fires after writing, or
    that `--force` lifts."""
    root = git_repo(tmp_path)
    committed = root / tracked
    committed.parent.mkdir(parents=True)
    committed.write_text('{"name": "hand-written"}\n')
    run_git(root, "add", "-f", tracked)
    before = tree_digest(root)

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC, force=force)

    err = capsys.readouterr().err
    changed = changed_paths(before, tree_digest(root))
    assert stopped.value.code == 2, f"{tracked} tracked (force: {force}): expected exit code 2, got {stopped.value.code!r}"
    assert changed == [], f"{tracked} tracked (force: {force}): the refused spawn still changed {changed}"
    assert tracked in err and TRACKED_ANCHOR in err, (
        f"{tracked} tracked (force: {force}): the refusal must name the file and {TRACKED_ANCHOR}, got {err!r}"
    )


@pytest.mark.parametrize("committed", [CLAUDE_MARKETPLACE, CODEX_MARKETPLACE], ids=["claude-file", "codex-file"])
def test_spawn_refuses_a_marketplace_file_it_cannot_tell_is_tracked(tmp_path, monkeypatch, capsys, committed):
    """Guard. When git cannot be run, whether an existing marketplace file is committed is
    unknown, and the safe answer is the refusal, not an overwrite of what may be committed work.
    Catches an unanswerable git question read as "not tracked"."""
    root = git_repo(tmp_path)
    (root / committed).parent.mkdir(parents=True)
    (root / committed).write_text('{"name": "hand-written"}\n')
    run_git(root, "add", "-f", committed)
    before = tree_digest(root)
    without_git_on_path(monkeypatch, tmp_path)

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC)

    err = capsys.readouterr().err
    changed = changed_paths(before, tree_digest(root))
    assert stopped.value.code == 2, f"git missing, {committed} present: expected exit code 2, got {stopped.value.code!r}"
    assert changed == [], f"git missing, {committed} present: the refused spawn still changed {changed}"
    assert committed in err and "git could not be run" in err, f"git missing, {committed} present: refusal must say why, got {err!r}"


def test_spawn_without_git_still_writes_the_local_marketplace_and_warns(tmp_path, monkeypatch, capsys):
    """Guard. With no file to lose, a maintainer whose git is unusable can still generate the
    local pair, but nothing then checks that git ignores it, and the output must say so.
    Catches a silent write, and a refusal where nothing was at risk."""
    git_repo(tmp_path)
    without_git_on_path(monkeypatch, tmp_path)

    root = spawn_into(tmp_path, HUB_LOCAL_SPEC)

    err = capsys.readouterr().err
    names = marketplace_names(root)
    assert sorted(names) == sorted([CLAUDE_MARKETPLACE, CODEX_MARKETPLACE]), (
        f"git missing, no marketplace files yet: expected both written, found {names}"
    )
    assert "git could not be run" in err, f"git missing, no marketplace files yet: expected a warning, got {err!r}"


@pytest.mark.skipif(os.geteuid() == 0, reason="root can write a read-only file")
def test_spawn_stops_before_writing_when_gitignore_cannot_be_written(tmp_path, capsys):
    """Guard. A marketplace pair written without its ignore rule is one `git add -A` from being
    committed, so a `.gitignore` that cannot be written must stop the run before the pair exists.
    Catches the pair written first, and a traceback in place of a message."""
    root = git_repo(tmp_path, "dist/\n")
    (root / ".gitignore").chmod(0o444)

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC)

    written = sorted(marketplace_names(root))
    assert stopped.value.code == 2, f"read-only .gitignore: expected exit code 2, got {stopped.value.code!r}"
    assert written == [], f"read-only .gitignore: marketplace files were written anyway: {written}"
    assert ".gitignore" in capsys.readouterr().err, "read-only .gitignore: the refusal must name .gitignore"


def test_local_marketplace_rules_keep_the_gitignore_line_endings(tmp_path):
    """Guard. A `.gitignore` committed with CRLF line endings must gain the rules in CRLF and
    keep every byte it had: a rewrite to LF is whole-file churn in a tracked file.
    Catches a file read and written back through newline translation."""
    root = git_repo(tmp_path, "dist/\r\nnode_modules/\r\n")
    before = (root / ".gitignore").read_bytes()

    spawn_into(tmp_path, HUB_LOCAL_SPEC)

    after = (root / ".gitignore").read_bytes()
    assert after.startswith(before), f"CRLF .gitignore {before!r}: existing bytes changed, now {after!r}"
    assert b"\n" not in after.replace(b"\r\n", b""), f"CRLF .gitignore {before!r}: appended lines use bare LF, now {after!r}"


# (row id, spec key holding the hub's marketplace name)
HUB_NAME_CLASH_ROWS = [
    ("claude-name", {**HUB_LOCAL_SPEC, "claude_marketplace": {"name": "pair-local"}}),
    ("codex-name", {**HUB_LOCAL_SPEC, "codex": {"marketplace_name": "pair-local"}}),
]


@pytest.mark.parametrize("spec", [row[1] for row in HUB_NAME_CLASH_ROWS], ids=[row[0] for row in HUB_NAME_CLASH_ROWS])
def test_spec_whose_hub_marketplace_is_named_like_the_local_one_is_refused(tmp_path, capsys, spec):
    """Guard. If the hub's marketplace is itself called `<name>-local`, the local pair would
    replace it on every machine that adds both.
    Catches a spec accepted with the two names equal."""
    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, spec)

    err = capsys.readouterr().err
    assert stopped.value.code == 2, f"hub marketplace named 'pair-local': expected exit code 2, got {stopped.value.code!r}"
    assert "traps.md#marketplace-name-collision" in err, f"hub marketplace named 'pair-local': refusal must cite the trap, got {err!r}"


def test_spawn_refuses_a_tracked_marketplace_in_a_linked_worktree(tmp_path, capsys):
    """Guard. In a `git worktree` the `.git` of the root is a file, and the committed marketplace
    file is just as committed there.
    Catches a repository probe that only recognises a `.git` directory."""
    root = git_worktree(tmp_path)
    (root / CLAUDE_MARKETPLACE).parent.mkdir(parents=True)
    (root / CLAUDE_MARKETPLACE).write_text('{"name": "hand-written"}\n')
    run_git(root, "add", "-f", CLAUDE_MARKETPLACE)
    before = tree_digest(root)

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC)

    changed = changed_paths(before, tree_digest(root))
    assert stopped.value.code == 2, f"linked worktree, {CLAUDE_MARKETPLACE} tracked: expected exit code 2, got {stopped.value.code!r}"
    assert changed == [], f"linked worktree, {CLAUDE_MARKETPLACE} tracked: the refused spawn still changed {changed}"


def test_spawn_refuses_a_tracked_marketplace_when_the_environment_points_at_the_repository(tmp_path, monkeypatch, capsys):
    """Guard. `GIT_DIR` and `GIT_WORK_TREE` can make a directory without any `.git` a work tree
    whose index tracks the marketplace file; git, not the filesystem, must be asked.
    Catches a probe that trusts the absence of a `.git` and ignores the environment."""
    root = git_repo(tmp_path)
    (root / CLAUDE_MARKETPLACE).parent.mkdir(parents=True)
    (root / CLAUDE_MARKETPLACE).write_text('{"name": "hand-written"}\n')
    run_git(root, "add", "-f", CLAUDE_MARKETPLACE)
    shutil.move(root / ".git", tmp_path / "moved.git")
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "moved.git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(root))
    before = tree_digest(root)

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC)

    changed = changed_paths(before, tree_digest(root))
    assert stopped.value.code == 2, f"GIT_DIR set, {CLAUDE_MARKETPLACE} tracked: expected exit code 2, got {stopped.value.code!r}"
    assert changed == [], f"GIT_DIR set, {CLAUDE_MARKETPLACE} tracked: the refused spawn still changed {changed}"


# (row id, directory whose own .gitignore un-ignores the marketplace file inside it)
OVERRIDDEN_RULE_ROWS = [("claude-file", ".claude-plugin"), ("codex-file", ".agents/plugins")]


@pytest.mark.parametrize("directory", [row[1] for row in OVERRIDDEN_RULE_ROWS], ids=[row[0] for row in OVERRIDDEN_RULE_ROWS])
def test_spawn_stops_when_git_still_does_not_ignore_a_marketplace_file(tmp_path, capsys, directory):
    """Guard. A `.gitignore` in a subdirectory beats the root one, so a rule written at the
    root can be undone from below; the run must notice and stop before the pair exists.
    Catches a run that trusts the rule it appended, or that verifies only the first path."""
    root = git_repo(tmp_path)
    (root / directory).mkdir(parents=True)
    (root / directory / ".gitignore").write_text("!marketplace.json\n")

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC)

    written = sorted(marketplace_names(root))
    err = capsys.readouterr().err
    assert stopped.value.code == 2, f"{directory}/.gitignore un-ignores the file: expected exit code 2, got {stopped.value.code!r}"
    assert written == [], f"{directory}/.gitignore un-ignores the file: marketplace files were written anyway: {written}"
    assert "still does not ignore" in err, f"{directory}/.gitignore un-ignores the file: refusal must say so, got {err!r}"


def test_spawn_refuses_a_gitignore_that_is_not_utf8(tmp_path, capsys):
    """Guard. A `.gitignore` in another encoding cannot be extended safely; the refusal is a
    message naming the file, never a traceback, and nothing is written.
    Catches a decode error escaping as a crash."""
    root = git_repo(tmp_path)
    (root / ".gitignore").write_bytes(b"caf\xe9/\n")

    with pytest.raises(SystemExit) as stopped:
        spawn_into(tmp_path, HUB_LOCAL_SPEC)

    written = sorted(marketplace_names(root))
    assert stopped.value.code == 2, f"latin-1 .gitignore: expected exit code 2, got {stopped.value.code!r}"
    assert written == [], f"latin-1 .gitignore: marketplace files were written anyway: {written}"
    assert ".gitignore" in capsys.readouterr().err, "latin-1 .gitignore: the refusal must name .gitignore"


@pytest.mark.parametrize("spec", [SIBLINGS_SPEC, HUB_LOCAL_DEV_SPEC], ids=["siblings", "hub-local-with-dev"])
def test_dry_run_writes_nothing(tmp_path, spec):
    """Guard. A maintainer previews a spawn with `--dry-run` in a repository that already holds
    files: no file may be created or changed, `.gitignore` and the dev plugin's directories
    included.
    Catches a dry run that appends to `.gitignore` or creates a directory."""
    root = git_repo(tmp_path, "dist/\n")
    (root / "README.md").write_text("# existing\n")
    before = tree_digest(root)

    spawn_into(tmp_path, spec, dry_run=True)

    changed = changed_paths(before, tree_digest(root))
    assert changed == [], f"dry run of {spec['description']!r}: expected no change under the repository, changed {changed}"


# (row id, the marketplace file that is tracked, spec file given to the checker or None)
TRACKED_ROWS = [
    ("claude-file-with-spec", CLAUDE_MARKETPLACE, SPEC_FILE),
    ("codex-file-with-spec", CODEX_MARKETPLACE, SPEC_FILE),
    ("local-named-file-without-spec", CLAUDE_MARKETPLACE, None),
]


@pytest.mark.parametrize(
    "tracked, spec_file", [row[1:] for row in TRACKED_ROWS], ids=[row[0] for row in TRACKED_ROWS]
)
def test_checker_flags_a_tracked_local_marketplace(tmp_path, tracked, spec_file):
    """Guard. A hub-mode repo that commits a marketplace file would publish a second marketplace
    beside the hub; the checker is the last place that can say so before the commit lands.
    Catches a checker that lets it through, or one that only adds a note.
    Without a spec the checker cannot tell hub mode, so it reads a `-local` name as the marker."""
    root = git_repo(tmp_path)
    spawn_into(tmp_path, HUB_LOCAL_SPEC)
    run_git(root, "add", "-f", tracked)
    spec_path = tmp_path / spec_file if spec_file else None

    problems = collect_problems(root, spec_path)

    tracked_problems = [p for p in problems if tracked in p and "tracked" in p]
    assert len(tracked_problems) == 1, (
        f"hub-mode repo tracking {tracked} (spec given: {spec_file!r}): expected one tracked-file problem, got {problems}"
    )


@pytest.mark.parametrize("spec_file", [SPEC_FILE, None], ids=["with-spec", "without-spec"])
def test_checker_accepts_tracked_marketplaces_in_a_same_repo_marketplace(tmp_path, spec_file):
    """Guard. A repository that owns its marketplace commits it on purpose; the hub-mode rule
    must not turn every such repository red.
    Catches the tracked-file rule applied outside hub mode."""
    root = git_repo(tmp_path)
    spawn_into(tmp_path, SIBLINGS_SPEC)
    run_git(root, "add", CLAUDE_MARKETPLACE, CODEX_MARKETPLACE)
    spec_path = tmp_path / spec_file if spec_file else None

    problems = collect_problems(root, spec_path)

    assert problems == [], f"same-repo marketplaces tracked on purpose (spec given: {spec_file!r}): got {problems}"


def test_checker_accepts_a_fresh_clone_of_a_hub_local_checkout(tmp_path):
    """Guard. The local pair is gitignored, so no clone has it, and CI runs the checker with the
    spec on exactly such a clone: a repo that opts into `marketplace.local` must still pass, the
    absent files being a note and nothing more.
    Catches a checker that demands the generated files exist."""
    root = git_repo(tmp_path)
    spawn_into(tmp_path, HUB_LOCAL_SPEC)
    shutil.copy(tmp_path / SPEC_FILE, root / SPEC_FILE)
    clone = commit_and_clone(tmp_path, root)
    notes: list[str] = []

    problems = collect_problems(clone, clone / SPEC_FILE, notes)

    generated = sorted(marketplace_names(clone))
    missing_notes = [rel for rel in (CLAUDE_MARKETPLACE, CODEX_MARKETPLACE) if any(rel in n and "not generated yet" in n for n in notes)]
    assert generated == [], f"fresh clone of a hub+local repo already holds {generated}: the situation under test is not CI's"
    assert problems == [], f"fresh clone of a hub+local repo, checked with its spec: expected no problem, got {problems}"
    assert missing_notes == [CLAUDE_MARKETPLACE, CODEX_MARKETPLACE], (
        f"fresh clone of a hub+local repo: expected a 'not generated yet' note per marketplace file, got {notes}"
    )


# (row id, how the tree is damaged, the fragment the one resulting problem must hold)
BROKEN_LOCAL_ROWS = [
    (
        "codex-named-like-the-hub",
        lambda root: set_json_key(root, CODEX_MARKETPLACE, "name", HUB_NAME),
        f"{CODEX_MARKETPLACE}: named {HUB_NAME!r}",
    ),
]


@pytest.mark.parametrize(
    "damage, fragment", [row[1:] for row in BROKEN_LOCAL_ROWS], ids=[row[0] for row in BROKEN_LOCAL_ROWS]
)
def test_checker_flags_a_local_marketplace_that_is_present_but_wrong(tmp_path, damage, fragment):
    """Guard. With `marketplace.local` in the spec, a local marketplace file that is there must be
    named `<name>-local`: a file named like the hub's replaces the hub's marketplace on the
    machine that adds both.
    Catches a checker that reads the flag from nobody."""
    root = spawn_into(tmp_path, HUB_LOCAL_SPEC)
    damage(root)

    problems = collect_problems(root, tmp_path / SPEC_FILE)

    matching = [p for p in problems if fragment in p]
    assert len(matching) == 1, f"damaged local marketplace, expected one problem holding {fragment!r}, got {problems}"
