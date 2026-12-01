"""comfy_mcp_ext — conflict-free extensions layered on top of upstream comfy-mcp.

Every module in this package is a NEW file that does not exist upstream, so
upstream's own tracked files stay byte-identical to ``Comfy-Org/comfy-mcp`` and
the upstream-sync workflow merges cleanly forever.

The launcher owns the whole isolation strategy:

* it starts the loopback forwarder (HTTPS + HTTP Basic Auth + WebSocket relay)
  for a ``COMFYUI_URL`` that upstream's ``target.py`` would reject;
* it then hands the resulting ``127.0.0.1:<port>`` to comfy-cli through
  ``COMFY_LOCAL_URL`` — a knob comfy-cli resolves itself, so no upstream code
  has to learn about proxies;
* finally it runs upstream's ``comfy_mcp.server`` unchanged.

Configure with the SAME variables upstream documents (``COMFYUI_URL`` /
``COMFYUI_HOST`` / ``COMFYUI_PORT``) plus ``COMFYUI_AUTH`` for credentials.
"""
