"""AuroraToolsTS Cloudflare Worker: status and non-destructive preflight only.

This Worker does not forward requests to Township, accept game tokens,
or enable card delivery. The preflight endpoint validates input syntax only.
"""

import json
import re
from workers import WorkerEntrypoint, Response
from urllib.parse import urlparse

APP_VERSION = "0.1.2-cloudflare-preflight"
MAX_BODY_BYTES = 2048


def json_response(payload, status=200):
    return Response(
        json.dumps(payload, separators=(",", ":")),
        status=status,
        headers={
            "content-type": "application/json; charset=utf-8",
            "cache-control": "no-store",
            "x-content-type-options": "nosniff",
        },
    )


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        method = request.method.upper()
        path = urlparse(request.url).path.rstrip("/") or "/"

        if method == "GET" and path in ("/", "/health"):
            return json_response({"ok": True, "service": "AuroraToolsTS", "status": "scaffold_ready"})

        if method == "GET" and path == "/version":
            return json_response({"ok": True, "version": APP_VERSION, "card_sending": "not_enabled"})

        if method == "GET" and path == "/cards/status":
            return json_response({
                "ok": True, "service": "AuroraToolsTS", "backend": "cloudflare",
                "card_sending": "not_enabled",
                "message": "Cloudflare online; pengiriman kartu belum diaktifkan.",
            })

        if method == "POST" and path == "/cards/preflight":
            # Only accept two public identifiers; never accept or log game tokens.
            try:
                content_length = int(request.headers.get("content-length", "0") or "0")
            except ValueError:
                content_length = MAX_BODY_BYTES + 1
            if content_length > MAX_BODY_BYTES:
                return json_response({"ok": False, "error": "payload_too_large"}, 413)
            try:
                payload = await request.json()
            except Exception:
                return json_response({"ok": False, "error": "invalid_json"}, 400)
            if not isinstance(payload, dict) or set(payload.keys()) != {"toCityId", "cardId"}:
                return json_response({"ok": False, "error": "invalid_fields",
                                      "message": "Hanya toCityId dan cardId yang diperbolehkan."}, 400)
            city_id = payload.get("toCityId")
            card_id = payload.get("cardId")
            if not isinstance(city_id, str) or not re.fullmatch(r"[A-Za-z0-9]{4,24}", city_id.strip()):
                return json_response({"ok": False, "error": "invalid_city_id"}, 400)
            if not isinstance(card_id, str) or not re.fullmatch(r"card_(?:0[1-9]|[1-9][0-9]|1[0-4][0-9]|15[01])", card_id.strip().lower()):
                return json_response({"ok": False, "error": "invalid_card_id"}, 400)
            return json_response({
                "ok": True, "preflight": "syntax_valid", "delivery": "not_performed",
                "message": "Format City ID dan ID kartu valid. Keberadaan kota/kartu dan ketersediaan pengiriman belum diverifikasi.",
            })

        if method == "POST" and path == "/cards/send":
            return json_response({
                "ok": False, "error": "not_configured",
                "message": "Card Sending belum diaktifkan. Tidak ada request yang diteruskan ke Township.",
            }, status=501)

        return json_response({"ok": False, "error": "not_found"}, 404)
