"""
Bearer token kapısı — yargi-mcp'yi (app.py → FastMCP http_app) saran saf ASGI katmanı.

Sunucu internete açık (SectorDash backend'i Vercel'de, özel ağ yok). Bu yüzden
/health dışındaki her HTTP isteği `Authorization: Bearer <MCP_AUTH_TOKEN>` ister.
Fork koduna dokunmaz: docker-compose.yml bu dosyayı container'da /app/auth_app.py
olarak salt-okunur bağlar ve uvicorn'u `auth_app:app` ile başlatır.
"""

import hmac
import os

from app import app as _inner  # /app/app.py → /mcp (Streamable HTTP) + /health

_TOKEN = os.environ.get("MCP_AUTH_TOKEN", "").strip()
if len(_TOKEN) < 32:
    raise RuntimeError("MCP_AUTH_TOKEN tanımlı değil veya çok kısa (en az 32 karakter).")

_EXPECTED = f"Bearer {_TOKEN}".encode()
_OPEN_PATHS = {"/health"}  # Docker HEALTHCHECK ve dış izleme için açık


async def _unauthorized(send):
    await send(
        {
            "type": "http.response.start",
            "status": 401,
            "headers": [
                (b"content-type", b"application/json"),
                (b"www-authenticate", b"Bearer"),
            ],
        }
    )
    await send({"type": "http.response.body", "body": b'{"error":"unauthorized"}'})


async def app(scope, receive, send):
    if scope["type"] == "http" and scope.get("path") not in _OPEN_PATHS:
        auth = next((v for k, v in scope.get("headers", []) if k == b"authorization"), b"")
        if not hmac.compare_digest(auth, _EXPECTED):
            await _unauthorized(send)
            return
    # lifespan + yetkili http istekleri olduğu gibi iç uygulamaya
    await _inner(scope, receive, send)
