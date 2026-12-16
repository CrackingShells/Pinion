"""Live guard: the real host CLIs install what the marketplace was added from.

Opt-in (`SPAWN_LIVE=1`, see `conftest.live_host`): each test runs the installed `claude` and
`codex` in throwaway homes under `tmp_path`. No network is needed; the upstream is a bare
repository reached as `file://`.
"""

from __future__ import annotations

import pytest
from conftest import (
    CLAUDE_MARKETPLACE,
    CODEX_MARKETPLACE,
    HUB_LOCAL_DEV_SPEC,
    HUB_LOCAL_SPEC,
    SIBLINGS_SPEC,
    add_and_install,
    marketplace_names,
    sentinel_checkout,
    sentinel_upstream,
)

HOSTS = [("claude", "Claude Code"), ("codex", "Codex")]


# `01-findings` P2/P3: neither host accepts an offline git-branch add, so only the local-path form is here.
@pytest.mark.parametrize("live_host", [row[0] for row in HOSTS], ids=[row[1] for row in HOSTS], indirect=True)
def test_same_repo_marketplace_installs_the_checkout(tmp_path, live_host):
    """Guard. A contributor adds a marketplace from a local checkout of a fork; each host must
    install that checkout's plugins, not upstream's. The checkout and upstream carry different
    sentinels, and the spec's `repository` points at upstream. Catches a same-repo marketplace
    entry that clones `repository` instead of resolving inside the checkout."""
    upstream_url, upstream_tokens = sentinel_upstream(tmp_path, SIBLINGS_SPEC)
    root, expected = sentinel_checkout(tmp_path, SIBLINGS_SPEC, upstream_url)

    found = add_and_install(live_host, tmp_path, root, list(expected))

    assert found == expected, (
        f"{live_host}: marketplace added from {root}; expected the checkout's sentinels {expected}, "
        f"found {found} (upstream's are {upstream_tokens})"
    )


LOCAL_LAYOUTS = [("siblings", HUB_LOCAL_SPEC), ("siblings-with-dev", HUB_LOCAL_DEV_SPEC)]


@pytest.mark.parametrize("live_host", [row[0] for row in HOSTS], ids=[row[1] for row in HOSTS], indirect=True)
@pytest.mark.parametrize("spec", [row[1] for row in LOCAL_LAYOUTS], ids=[row[0] for row in LOCAL_LAYOUTS])
def test_local_marketplace_installs_the_checkout(tmp_path, live_host, spec):
    """Guard. A maintainer of a hub-mode repo opts into `marketplace.local`, adds the checkout
    as a marketplace and installs its plugins; each host must install the checkout's own copy
    from a marketplace named `<name>-local`, whatever name the hub gives its own.
    Catches a spec key that writes no marketplace, one that writes it under the hub's name, and
    a layout (a nested dev plugin) whose entries the host rejects."""
    root, expected = sentinel_checkout(tmp_path, spec, spec["repository"])

    names = marketplace_names(root)
    assert names == {CLAUDE_MARKETPLACE: "pair-local", CODEX_MARKETPLACE: "pair-local"}, (
        f"{live_host}: hub-mode spec with marketplace {spec['marketplace']!r}: expected both marketplace files "
        f"named 'pair-local', found {names}"
    )

    found = add_and_install(live_host, tmp_path, root, list(expected))

    assert found == expected, (
        f"{live_host}: marketplace added from {root}; expected the checkout's sentinels {expected}, found {found}"
    )
