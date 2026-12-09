"""Escribe backend/data/build_info.json tras git pull (versión + SHA)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core.build_info import write_build_stamp  # noqa: E402
from app.core.config import settings  # noqa: E402


def main() -> int:
    payload = write_build_stamp(version=settings.app_version)
    print(
        f"build_stamp: v{payload.get('version')} · {payload.get('git_sha') or 'sin-git'} · {payload.get('updated_at')}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
