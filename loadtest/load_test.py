"""Load test for prod-backend.

Run against a live server:
    mamba run -n prod-backend python loadtest/load_test.py --base-url http://localhost:8000 --requests 2000 --concurrency 50
"""

from __future__ import annotations

import argparse
import asyncio
import statistics
import time

import httpx


async def worker(client: httpx.AsyncClient, base_url: str, api_key: str, count: int, latencies: list[float], errors: list[str]) -> None:
    for _ in range(count):
        start = time.perf_counter()
        try:
            resp = await client.post(
                f"{base_url}/api/jobs",
                json={"kind": "load", "payload": "x" * 128},
                headers={"X-API-Key": api_key},
            )
            if resp.status_code != 201:
                errors.append(f"status {resp.status_code}")
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))
        latencies.append((time.perf_counter() - start) * 1000)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--requests", type=int, default=2000)
    parser.add_argument("--concurrency", type=int, default=50)
    parser.add_argument("--api-key", default="loadtest-key")
    args = parser.parse_args()

    async with httpx.AsyncClient(timeout=30.0) as client:
        # provision key
        r = await client.post(f"{args.base_url}/api/key", json={"label": "load", "key": args.api_key})
        r.raise_for_status()

        per_worker = max(1, args.requests // args.concurrency)
        latencies: list[float] = []
        errors: list[str] = []
        start = time.perf_counter()
        await asyncio.gather(
            *[
                worker(client, args.base_url, args.api_key, per_worker, latencies, errors)
                for _ in range(args.concurrency)
            ]
        )
        elapsed = time.perf_counter() - start

    total = len(latencies)
    latencies.sort()
    p50 = latencies[int(total * 0.50)] if total else 0
    p95 = latencies[int(total * 0.95)] if total else 0
    p99 = latencies[int(total * 0.99)] if total else 0
    rps = total / elapsed if elapsed else 0

    print(f"requests={total} errors={len(errors)} elapsed={elapsed:.2f}s rps={rps:.1f}")
    print(f"p50={p50:.1f}ms p95={p95:.1f}ms p99={p99:.1f}ms")
    if errors:
        print("sample errors:", errors[:5])


if __name__ == "__main__":
    asyncio.run(main())