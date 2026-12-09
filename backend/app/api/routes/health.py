"""GET /api/health — health check. GET /api/ping — solo conectividad HTTP (sin Modbus)."""
import time
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.build_info import get_build_info
from app.core.config import settings

router = APIRouter()

# Uptime aproximado (segundos desde import)
_start = time.time()


@router.get("/health", summary="Health check")
def get_health():
    """Estado OK/ERROR, versión, uptime. Sin autenticación para uso interno."""
    build = get_build_info()
    return {
        "status": "ok",
        "version": build["version"],
        "git_sha": build.get("git_sha"),
        "updated_at": build.get("updated_at"),
        "label": build["label"],
        "uptime_seconds": int(time.time() - _start),
    }


@router.get("/ping", summary="Ping front ↔ back (sin placas)")
def get_ping():
    """
    Comprueba que el navegador o el proxy llegan al backend.
    No abre puerto serie, no llama Modbus ni toca `panel`/placas.
    """
    build = get_build_info()
    return {
        "ok": True,
        "scope": "http_only",
        "modbus": False,
        "boards": False,
        "version": build["version"],
        "git_sha": build.get("git_sha"),
        "label": build["label"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
