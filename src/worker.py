"""AuroraToolsTS Cloudflare Python Worker bootstrap.

Safe status-only update. This Worker does not forward requests to Township,
accept game tokens, or enable card delivery.
"""

import json
from workers import WorkerEntrypoint, Response
from urllib.parse import urlparse

APP_VERSION = "0.1.1-cloudflare-status"


def json_response(payload, status=200):
    return Response(
        json.dumps(payload, separators=(",", ":")),
        status=status,
        headers={
            "content-type": "application/json; charset=utf-8",
            "cache-control": "no-store",
        },
    )


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        method = request.method.upper()
        path = urlparse(request.url).path.rstrip("/") or "/"

        if method == "GET" and path in ("/", "/health"):
            return json_response({
                "ok": True,
                "service": "AuroraToolsTS",
                "status": "scaffold_ready",
            })

        if method == "GET" and path == "/version":
            return json_response({
                "ok": True,
                "version": APP_VERSION,
                "card_sending": "not_enabled",
            })

        if method == "GET" and path == "/cards/status":
            return json_response({
                "ok": True,
                "service": "AuroraToolsTS",
                "backend": "cloudflare",
                "card_sending": "not_enabled",
                "message": "Cloudflare online; pengiriman kartu belum diaktifkan.",
            })

        if method == "POST" and path == "/cards/send":
            return json_response({
                "ok": False,
                "error": "not_configured",
                "message": "Card Sending belum diaktifkan. Tidak ada request yang diteruskan ke Township.",
            }, status=501)

        return json_response({"ok": False, "error": "not_found"}, status=404)
