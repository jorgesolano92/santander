"""
Tras restaurar panel_rules.json de sucursal, asegura winkhaus_key en cierres_mecanicos_*.

Sin el flag, flanco OFF de la llave (IN3) retrae OUT1/OUT2 (Selector/Cerrojos),
que es el bug reportado en Oficina cuando las reglas locales son antiguas.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RULES = DATA / "panel_rules.json"
EXAMPLE = DATA / "panel_rules.example.json"


def main() -> int:
    if not RULES.is_file():
        print("merge_winkhaus: sin panel_rules.json — nada que hacer")
        return 0
    try:
        rules = json.loads(RULES.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"merge_winkhaus: ERROR leyendo reglas: {exc}")
        return 1
    if not isinstance(rules, dict):
        print("merge_winkhaus: formato inesperado")
        return 1

    example_keys: set[str] = set()
    if EXAMPLE.is_file():
        try:
            ex = json.loads(EXAMPLE.read_text(encoding="utf-8"))
            if isinstance(ex, dict):
                example_keys = {
                    k
                    for k, v in ex.items()
                    if isinstance(v, dict) and v.get("winkhaus_key") is True
                }
        except Exception:  # noqa: BLE001
            pass

    changed = []
    for key, rule in rules.items():
        if not isinstance(rule, dict):
            continue
        want = key.startswith("cierres_mecanicos_") or key in example_keys
        if not want:
            continue
        if rule.get("winkhaus_key") is True:
            continue
        rule["winkhaus_key"] = True
        changed.append(key)

    if not changed:
        print("merge_winkhaus: OK (ya tenían winkhaus_key)")
        return 0

    RULES.write_text(
        json.dumps(rules, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("merge_winkhaus: activado winkhaus_key en: " + ", ".join(changed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
