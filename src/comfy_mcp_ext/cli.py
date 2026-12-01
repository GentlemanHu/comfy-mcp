"""Entry point that applies the remote-target extension, then runs upstream verbatim.

``comfy-mcp-ext`` is what the MCP client launches. It contains no tool code of
its own: the tool surface stays 100% upstream's, which is exactly what keeps the
fork mergeable. The only thing this module does before upstream starts is
rewrite the environment so comfy-cli reaches a remote ComfyUI that needs HTTPS
and/or HTTP Basic Auth.
"""

from __future__ import annotations

import os
import sys

#: Env vars that make comfy-cli talk to a custom local address. comfy-cli's
#: ``local_address.resolve_local_host_port`` ranks an explicit ``--host`` /
#: ``--port`` above this, and upstream's target helpers only forward those two
#: flags to a handful of verbs — so setting this is what reaches the verbs that
#: take no target flags at all (``system-stats``, ``free``, ``nodes``, …).
LOCAL_URL_ENV = "COMFY_LOCAL_URL"

#: Target variables shared with upstream's own target resolution.
_TARGET_ENV = ("COMFYUI_URL", "COMFYUI_HOST", "COMFYUI_PORT", "COMFYUI_AUTH")


def _configure_remote_target() -> str | None:
    """Point the process at the loopback proxy when a remote is configured.

    Returns the upstream URL that is now being proxied, or ``None`` when no
    remote is configured (in which case nothing is touched and the server behaves
    exactly like upstream's plain local default).
    """
    from .proxy import get_or_start_proxy

    raw_url = (os.environ.get("COMFYUI_URL") or "").strip()
    raw_host = (os.environ.get("COMFYUI_HOST") or "").strip()
    if not raw_url and not raw_host:
        return None

    source = raw_url or f"http://{raw_host}:{os.environ.get('COMFYUI_PORT', '') or '8188'}"

    # Once proxied, upstream must not see the original https/host value: its
    # target resolver would either reject the scheme or forward the bare host
    # around our forwarder. COMFY_LOCAL_URL is the address everything uses.
    proxy_host, proxy_port = get_or_start_proxy(source)
    local_url = f"http://{proxy_host}:{proxy_port}"

    for name in _TARGET_ENV:
        os.environ.pop(name, None)
    os.environ[LOCAL_URL_ENV] = local_url

    print(
        f"comfy-mcp-ext: forwarding {source} via {local_url}",
        file=sys.stderr,
        flush=True,
    )
    return source


def main() -> None:
    """Apply the extension, then run upstream's server unchanged."""
    _configure_remote_target()

    from comfy_mcp.server import main as upstream_main

    upstream_main()


if __name__ == "__main__":
    main()
