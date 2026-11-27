"""100 реальных GET-запросов, 5 параллельных клиентов; сохраняет измерения."""

import asyncio
import json
import os
import time
from pathlib import Path
from datetime import datetime, timezone
import httpx


async def main():
    try:
        base = os.getenv("API_BASE_URL", "http://127.0.0.1:8001")
        semaphore = asyncio.Semaphore(5)
        samples = []
        async with httpx.AsyncClient(base_url=base, timeout=30) as client:
            await client.get("/api/v1/recipes?page_size=12")

            async def request():
                try:
                    async with semaphore:
                        started = time.perf_counter()
                        response = await client.get("/api/v1/recipes?page_size=12")
                        samples.append(
                            {
                                "milliseconds": (time.perf_counter() - started) * 1000,
                                "status": response.status_code,
                            }
                        )
                except httpx.HTTPError:
                    samples.append({"milliseconds": 30000, "status": 0})

            started = time.perf_counter()
            await asyncio.gather(*(request() for _ in range(100)))
            elapsed = time.perf_counter() - started
        values = sorted(s["milliseconds"] for s in samples)
        result = {
            "date": datetime.now(timezone.utc).isoformat(),
            "clients": 5,
            "requests": 100,
            "p95_ms": round(values[94], 2),
            "rps": round(100 / elapsed, 2),
            "errors": sum(s["status"] != 200 for s in samples),
            "duration_seconds": round(elapsed, 2),
        }
        result["passed"] = (
            result["p95_ms"] <= 5000 and result["rps"] >= 1 and result["errors"] == 0
        )
        Path("artifacts/load.json").write_text(
            json.dumps(result, indent=2), encoding="utf-8"
        )
        print(json.dumps(result, indent=2))
        if not result["passed"]:
            raise SystemExit(1)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    asyncio.run(main())
