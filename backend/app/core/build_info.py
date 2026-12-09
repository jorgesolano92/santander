"""
Versión de software del puesto (panel PC).

Fuente de verdad semver: Settings.app_version (y APP_VERSION en entorno).
Tras `3_actualizar.bat` se escribe `backend/data/build_info.json` con git SHA y fecha.
"""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Optional

from app.core.config import settings

_BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
_BUILD_INFO_PATH = _BACKEND_ROOT / "data" / "build_info.json"


def _read_stamp_file() -> dict[str, Any]:
    try:
        if not _BUILD_INFO_PATH.is_file():
            return {}
        data = json.loads(_BUILD_INFO_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:  # noqa: BLE001
        return {}


def _git_short_sha() -> Optional[str]:
    repo = _BACKEND_ROOT.parent
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo),
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
        )
        sha = (out or "").strip()
        return sha or None
    except Exception:  # noqa: BLE001
        return None


@lru_cache(maxsize=1)
def get_build_info() -> dict[str, Any]:
    """Payload estable para health/status/UI (cacheado en proceso)."""
    stamp = _read_stamp_file()
    version = str(stamp.get("version") or settings.app_version).strip() or settings.app_version
    git_sha = str(stamp.get("git_sha") or "").strip() or _git_short_sha()
    updated_at = str(stamp.get("updated_at") or "").strip() or None
    label = f"v{version}"
    if git_sha:
        label = f"{label} · {git_sha}"
    return {
        "version": version,
        "git_sha": git_sha,
        "updated_at": updated_at,
        "label": label,
    }


def write_build_stamp(*, version: Optional[str] = None, git_sha: Optional[str] = None) -> dict[str, Any]:
    """Escribe stamp tras actualización (llamado desde script/bat)."""
    ver = (version or settings.app_version).strip()
    sha = (git_sha or _git_short_sha() or "").strip() or None
    payload = {
        "version": ver,
        "git_sha": sha,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _BUILD_INFO_PATH.parent.mkdir(parents=True, exist_ok=True)
    _BUILD_INFO_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    get_build_info.cache_clear()
    return payload
