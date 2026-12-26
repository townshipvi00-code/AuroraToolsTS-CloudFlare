"""AuroraToolsTS Cloudflare Python Worker bootstrap.

This is a safe deployment scaffold only. It deliberately does not forward
requests to Township or accept game tokens until the transport, licensing
storage, and authorization layers have been ported and reviewed.
"""

import json
from workers import WorkerEntrypoint, Response
from urllib.parse import urlparse


APP_VERSION = "0.1.0-cloudflare-scaffold"


def json_response(payload, status=200):
    return Response(
        json.dumps(payload, separators=(",", ":")),
        status=status,
        headers={"content-type": "application/json; charset=utf-8", "cache-control": "no-store"},
    )


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        method = request.method.upper()
        path = urlparse(request.url).path.rstrip("/") or "/"

        if method == "GET" and path in ("/", "/health"):
            return json_response({"ok": True, "service": "AuroraToolsTS", "status": "scaffold_ready"})

        if method == "GET" and path == "/version":
            return json_response({"ok": True, "version": APP_VERSION, "card_sending": "not_enabled"})

        if method == "POST" and path == "/cards/send":
            # Intentionally disabled: no Township request is made by this scaffold.
            return json_response(
                {
                    "ok": False,
                    "error": "not_configured",
                    "message": "Card Sending belum diaktifkan. Backend perlu porting dan pengujian keamanan terlebih dahulu.",
                },
                status=501,
            )

        return json_response({"ok": False, "error": "not_found"}, status=404)
