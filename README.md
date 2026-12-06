# prod-backend

FastAPI job service with SQLite backend and Prometheus metrics. Includes OpenTelemetry tracing for request latency and job processing.

## Quick start (local)

```bash
# 1. Install Python 3.11+ and pip
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize database
python -c "from app.main import create_app; app = create_app(); app = create_app(); create_app();"  # actually runs migrations

# 4. Run the service
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Docker

```bash
docker compose up --build
```

## Health check

GET `/health` → `{"status":"ok","version":"1.0.0"}`

## Metrics

GET `/metrics` → Prometheus text format

## Load testing

```bash
cd loadtest
python load_test.py --base-url http://localhost:8000 --requests 500 --concurrency 10
```

## CI/CD

GitHub Actions runs tests and builds Docker image on each push to main.