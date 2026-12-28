# AuroraToolsTS-Cloudflare

Python Workers starter scaffold for the AuroraToolsTS backend migration.

## Current scope

- `GET /` and `GET /health`: health response.
- `GET /version`: reports scaffold version.
- `POST /cards/send`: deliberately returns HTTP 501 (`not_configured`). It does **not** contact Township.

## Why Card Sending is disabled

The existing PythonAnywhere backend uses WSGI, SQLite-backed license checks, `urllib.request`, and a custom Township transport. Cloudflare Python Workers run on Pyodide inside the Workers runtime, so the existing WSGI app and blocking `urllib` transport cannot simply be copied over. Before enabling card sending, the project needs a reviewed port for outbound requests, durable license/device storage (for example D1), rate limiting, secret handling, and tests. Do not put game tokens, encryption keys, license keys, or credentials in Git.

## Cloudflare setup

This project uses the official Python Workers layout:

- `src/worker.py`
- `wrangler.jsonc`
- `pyproject.toml`

With `uv` and Node.js installed locally:

```bash
uv run pywrangler dev
```

Deploy only after reviewing the source and testing locally:

```bash
uv run pywrangler deploy
```

## Smoke tests after deployment

Replace `WORKER_URL` with the deployed `*.workers.dev` URL:

```bash
curl https://WORKER_URL/health
curl https://WORKER_URL/version
```

Expected: JSON with `ok: true`. `/cards/send` is expected to return HTTP 501 until the actual backend port is completed and authorized.


## Coop preflight and Township endpoint reference

This Worker exposes `GET /coop/status` and `POST /coop/preflight` for non-destructive validation only. The endpoint supplied in the user's script is `POST https://township.playrix.com/api/1/SendChatMessage?cityId={cityId}`; it is documented as a reference and is **not** called or proxied by this Worker. No Township gift delivery is performed.
