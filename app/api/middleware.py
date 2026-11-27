import logging

"Идентификаторы запросов, лимит частоты и защита от повторного POST."
import asyncio
import hashlib
import json
import logging
import time
from collections import defaultdict, deque
from uuid import uuid4
from fastapi import Request
from fastapi.responses import Response
from app.api.errors import error_response
from app.core.config import RATE_LIMIT

logger = logging.getLogger("requests")


def install_middleware(app):
    """Устанавливает ограничения одного процесса учебного сервера."""
    try:
        counters = defaultdict(deque)
        cache = {}
        locks = {}
        lock_times = {}

        @app.middleware("http")
        async def request_context(request: Request, call_next):
            """Выполняет операцию request_context; ошибки передаёт вызывающему слою."""
            try:
                started = time.monotonic()
                request.state.request_id = str(uuid4())
                now = started
                peer = request.client.host if request.client else "unknown"
                if request.url.path.startswith("/api/"):
                    times = counters[peer]
                    while times and times[0] < now - 60:
                        times.popleft()
                    if len(times) >= RATE_LIMIT:
                        return error_response(
                            request,
                            429,
                            "Слишком много запросов",
                            headers={
                                "Retry-After": "60",
                                "X-Request-ID": request.state.request_id,
                            },
                        )
                    times.append(now)
                key = request.headers.get("Idempotency-Key")
                if key and (
                    request.method != "POST"
                    or "/auth/" in request.url.path
                    or request.url.path.endswith("/media")
                ):
                    return error_response(
                        request,
                        400,
                        "Idempotency-Key поддерживается для POST предметных данных",
                    )
                if key and (len(key) > 128 or not key.strip()):
                    return error_response(request, 422, "Некорректный Idempotency-Key")
                lock = None
                cache_key = None
                acquired = False
                try:
                    if key:
                        body = await request.body()
                        if len(body) > 1024 * 1024:
                            return error_response(
                                request, 413, "JSON-запрос больше 1 МБ"
                            )
                        fingerprint = hashlib.sha256(body).hexdigest()
                        from app.core.security import decode_payload

                        payload = decode_payload(
                            request.headers.get("Authorization", "").removeprefix(
                                "Bearer "
                            )
                        )
                        scope = str(payload["sub"]) if payload else peer
                        cache_key = (scope, request.url.path, key)
                        for old, created in list(lock_times.items()):
                            if created < now - 600 and (not locks[old].locked()):
                                cache.pop(old, None)
                                locks.pop(old, None)
                                lock_times.pop(old, None)
                        if cache_key not in locks and len(locks) >= 256:
                            return error_response(
                                request,
                                503,
                                "Хранилище повторных запросов заполнено; повторите позже",
                            )
                        lock = locks.setdefault(cache_key, asyncio.Lock())
                        lock_times.setdefault(cache_key, now)
                        await lock.acquire()
                        acquired = True
                        previous = cache.get(cache_key)
                        if previous:
                            if previous["fingerprint"] != fingerprint:
                                return error_response(
                                    request,
                                    409,
                                    "Этот Idempotency-Key уже использован с другим содержимым",
                                )
                            return Response(
                                previous["body"],
                                status_code=previous["status"],
                                media_type=previous["media_type"],
                                headers={
                                    "X-Request-ID": request.state.request_id,
                                    "X-Idempotent-Replay": "true",
                                },
                            )
                    response = await call_next(request)
                    if key and 200 <= response.status_code < 300:
                        content = b"".join(
                            [part async for part in response.body_iterator]
                        )
                        cache[cache_key] = {
                            "fingerprint": fingerprint,
                            "body": content,
                            "status": response.status_code,
                            "media_type": response.headers.get(
                                "content-type", "application/json"
                            ),
                            "expires": now + 600,
                        }
                        response = Response(
                            content,
                            status_code=response.status_code,
                            headers=dict(response.headers),
                        )
                    response.headers["X-Request-ID"] = request.state.request_id
                    logger.info(
                        json.dumps(
                            {
                                "request_id": request.state.request_id,
                                "method": request.method,
                                "path": request.url.path,
                                "status": response.status_code,
                                "duration_ms": round(
                                    (time.monotonic() - started) * 1000, 2
                                ),
                            },
                            ensure_ascii=False,
                        )
                    )
                    return response
                finally:
                    if acquired:
                        lock.release()
            except Exception:
                logging.getLogger(__name__).debug(
                    "Операция request_context завершилась ошибкой"
                )
                raise

    except Exception:
        logging.getLogger(__name__).debug(
            "Операция install_middleware завершилась ошибкой"
        )
        raise
