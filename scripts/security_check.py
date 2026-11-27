"""Проверки безопасности запущенного API без изменения каталога."""

import json
import os
from pathlib import Path
import httpx


def main():
    try:
        base = os.getenv("API_BASE_URL", "http://127.0.0.1:8001")
        checks = []
        with httpx.Client(base_url=base, timeout=30) as client:
            cases = [
                ("GET", "/api/v1/auth/me", None, 401),
                ("POST", "/api/v1/recipes", {}, 401),
                ("GET", "/api/v1/recipes/-1", None, 422),
                (
                    "POST",
                    "/api/v1/auth/register",
                    {"username": "ab", "password": "123", "email": "bad"},
                    422,
                ),
                (
                    "POST",
                    "/api/v1/auth/login",
                    {"username": "admin' OR '1'='1", "password": "not-password"},
                    401,
                ),
            ]
            for method, path, payload, expected in cases:
                response = client.request(method, path, json=payload)
                ok = (
                    response.status_code == expected
                    and "password_hash" not in response.text
                )
                if response.status_code >= 400:
                    error = response.json()["error"]
                    ok = (
                        ok
                        and bool(error["request_id"])
                        and response.headers.get("X-Request-ID") == error["request_id"]
                    )
                checks.append(
                    {
                        "path": path,
                        "expected": expected,
                        "actual": response.status_code,
                        "passed": ok,
                    }
                )
            response = client.get("/api/v1/recipes", params={"q": "' OR 1=1 --"})
            checks.append(
                {
                    "path": "search SQL-like text",
                    "actual": response.status_code,
                    "passed": response.status_code == 200
                    and response.json()["total"] == 0,
                }
            )
        result = {
            "checks": checks,
            "passed": all(c["passed"] for c in checks),
            "scope": "Basic HTTP negative checks, not a penetration audit",
        }
        Path("artifacts/security_http.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2)
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if not result["passed"]:
            raise SystemExit(1)
    except (OSError, ValueError, httpx.HTTPError):
        raise


if __name__ == "__main__":
    main()
