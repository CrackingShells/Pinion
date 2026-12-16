"""Live guard: the real host CLIs install what the marketplace was added from.

Opt-in (`SPAWN_LIVE=1`, see `conftest.live_host`): each test runs the installed `claude` and
`codex` in throwaway homes under `tmp_path`. No network is needed; the upstream is a bare
repository reached as `file://`.
"""

from __future__ import annotations

import pytest
from conftest import SIBLINGS_SPEC, add_and_install, sentinel_checkout, sentinel_upstream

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
