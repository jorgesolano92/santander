# Presupuesto 25 h — placa central virtual + incendio

## Alcance acordado
- Check en placa: **virtual / solo software** (sin TCP/Modbus).
- Modos desde panel/tablet/horarios; UI sin activaciones «reales» en la central.
- Remap **Incendio** `IN_01_09` → **P2 IN11** (`IN_03_11`); ICR2 de ese pin deja de usarse.
- Locuciones: **Panphone/CSIP** (no dependen de la placa central).

## Baseline de reglas
`panel_rules.baseline_winkhaus_2026-12-09.json`

Estado correcto **antes** del cambio de incendio/placa virtual:
- Incluye `"winkhaus_key": true` en `cierres_mecanicos_puerta_oficina` y `cierres_mecanicos_puerta_calle`.
- Incendio sigue en `IN_01_09` (se cambia al ejecutar el presupuesto).

Al aceptar el presupuesto, partir de este JSON y aplicar el remap + placa virtual.
