# prod-backend

FastAPI job service with SQLite storage (Postgres via `DATABASE_URL`). Prometheus metrics and OpenTelemetry traces are exposed. A background worker drains the job queue. API-key auth and per-IP rate limiting are included.

## Quick start (local)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Tables are created on startup. Provision an API key, then create jobs:

```bash
curl -X POST localhost:8000/api/key -H 'content-type: application/json' \
  -d '{"label":"me","key":"dev-key"}'
curl -X POST localhost:8000/api/jobs -H 'content-type: application/json' \
  -H 'X-API-Key: dev-key' -d '{"kind":"demo","payload":"hello"}'
```

## Docker

```bash
docker compose up --build   # Postgres 16 + app on :8000
```

## Live deployment

The service runs on the author's desktop behind a Cloudflare quick tunnel. The current public endpoint is `https://wilson-postcard-respond-hats.trycloudflare.com`.

- `GET /health` returns `{"status":"ok","version":"1.0.0"}`
- `GET /metrics` returns Prometheus text format
- `/api/*` requires an `X-API-Key` header, and `POST /api/key` provisions one

The tunnel URL is ephemeral and changes whenever the `cloudflared` process restarts, so this link can go stale. Ask for the current URL if it stops resolving.

## Load test

```bash
python loadtest/load_test.py --base-url https://wilson-postcard-respond-hats.trycloudflare.com \
  --requests 300 --concurrency 15
```

Latest run over the public tunnel:

```
requests=300 errors=0 elapsed=9.95s rps=30.2
p50=180.0ms p95=1415.4ms p99=2354.8ms
```

Latency is dominated by the tunnel hop. An earlier localhost run measured p50=68ms.

## CI/CD

GitHub Actions runs tests and builds a Docker image on each push to main.
