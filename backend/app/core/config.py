"""
Configuración de la aplicación (variables de entorno y valores por defecto).
No hace falta crear .env: los valores por defecto están en la clase `Settings`.
Si existe `backend/.env`, se usa como override opcional; siempre se pueden fijar
variables de entorno del proceso (mismo nombre en MAYÚSCULAS).
"""
import os
from pathlib import Path
from typing import Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Si existe backend/.env se carga como override opcional; si no, solo defaults + variables del SO.
_BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
_ENV_PATH = _BACKEND_ROOT / ".env"
_SETTINGS_CFG: dict = {"env_file_encoding": "utf-8", "extra": "ignore"}
if _ENV_PATH.is_file():
    _SETTINGS_CFG["env_file"] = str(_ENV_PATH)


class Settings(BaseSettings):
    """Configuración: defaults en código; overrides vía variables de entorno del proceso."""

    model_config = SettingsConfigDict(**_SETTINGS_CFG)

    app_name: str = "Control de Accesos — Santander"
    # Semver del puesto: subir en cada cambio funcional desplegable (ver .cursor/rules/version-bump.mdc).
    app_version: str = "0.2.0"
    debug: bool = False

    # API (prefijo de todos los routers salvo zaguán, que usa rutas fijas /api/zaguan/...)
    api_prefix: str = "/api"

    # API tablet v1 (JWT)
    tablet_jwt_secret: str = "cambiar-en-produccion-usar-env"
    # 10080 = 7 días (si queda en 60, el WS /api/v1/ws/calls empieza a fallar con 403 al caducar)
    tablet_jwt_expire_minutes: int = 10080
    # Si está vacío: solo se permite el primer registro sin cabecera; más usuarios requieren definir token.
    # Si tiene valor: todo registro requiere cabecera X-Tablet-Setup-Token coincidente.
    tablet_setup_token: Optional[str] = None

    # Panel web / sistema (JWT distinto de tablet)
    panel_jwt_secret: str = "cambiar-panel-jwt-en-produccion"
    panel_jwt_expire_minutes: int = 10080  # 7 días
    # Si está vacío: solo el primer usuario sin cabecera; más usuarios requieren PANEL_SETUP_TOKEN + X-Panel-Setup-Token.
    # Si tiene valor: todo registro requiere cabecera coincidente.
    panel_setup_token: Optional[str] = None

    # HTTP (ESP32 zaguán y compatibilidad) + HTTPS/WSS con certificado de la CA propia (tablets).
    # Sin TLS_CERT_FILE/TLS_KEY_FILE solo se sirve HTTP. Certificados: scripts/tls_ca.py
    http_port: int = 8000
    https_port: int = 8443
    tls_cert_file: Optional[str] = None
    tls_key_file: Optional[str] = None
    # Si True, la API de tablets (/api/v1, incluido el WS) solo responde por HTTPS/WSS.
    tablet_require_tls: bool = False
    # Pulsaciones (webhook CSIP de Panphone y ESP32 zaguán) solo desde IPs de equipos configurados:
    # sin esto cualquiera en la red podría abrir puertas con un POST.
    device_webhook_known_hosts_only: bool = True

    # SQLite
    database_url: str = "sqlite:///./data/control_accesos.db"

    # Modbus ETD8A12 (por defecto; se puede sobreescribir desde boards_config en BD)
    # Defaults pensados para menos carga y menos “No response… Repeating” en log cuando no hay .env.
    modbus_timeout: float = 4.0
    # 0 = un intento por petición Modbus (menos espera duplicada y menos ruido en log que retries=1).
    modbus_retries: int = 0
    # Si false, en cada barrido de placas no se lee el holding IN↔OUT (relation_register): menos tráfico Modbus;
    # el estado del checkbox de asociación puede quedar menos al día hasta el siguiente POST o conexión.
    panel_poll_in_out_relation_register: bool = True
    modbus_mode: str = "tcp"  # tcp | rtu
    modbus_default_port: int = 5000  # Modbus TCP estándar; ETD8A12 suele usar 502 (no 5000).
    modbus_default_slave_id: int = 1
    modbus_serial_port: str = "COM7" if os.name == "nt" else "/dev/ttyUSB0"
    modbus_serial_baudrate: int = 9600
    modbus_serial_bytesize: int = 8
    modbus_serial_parity: str = "N"
    modbus_serial_stopbits: int = 1

    # ETD8A12 (Eletechsup): de fábrica suele venir en modo asociado (INx activa OUTx por firmware).
    # Si True, tras conectar Modbus TCP se escribe 0 en `relation_register` del módulo (p. ej. 250 = 0xFA
    # en panel_modules) para intentar desacoplar IN/OUT; el estado queda solo vía lecturas Modbus.
    # Otras revisiones usan registro de “modo de trabajo” distinto (p. ej. 0x0030): ver manual impreso.
    # Riesgo: algunas placas cierran el socket al escribir 0xFA; probar en banco antes de producción.
    # False = igual que software prueba_ (no escribe 0xFA al conectar). True puede cerrar el socket en algunas placas.
    etd_disable_in_out_association_on_connect: bool = True

    # Persistencia estado (alcance: cada 60 s)
    state_save_interval_seconds: int = 60

    # Retención histórico (alcance: 180 días)
    events_retention_days: int = 180

    # Evaluación automática de reglas en background (independiente del dashboard)
    auto_rules_background_enabled: bool = True
    # Intervalo entre ciclos completos (lectura placas + reglas); mayor = menos tráfico Modbus.
    auto_rules_background_interval_seconds: float = 0.5
    # Si está activo, al bajar el trigger de la regla actual se desactiva ese modo.
    auto_rules_deactivate_on_fall: bool = True

    # Lecturas I/O consecutivas fallidas antes de marcar la placa como desconectada (RTU/buses inestables).
    panel_modbus_read_failures_before_disconnect: int = 3

    # Al arrancar el backend, conectar todas las placas configuradas (sin pulsar «Conectar» en el panel).
    panel_auto_connect_on_startup: bool = True
    # Reintentar placas desconectadas en segundo plano (tras corte de red/bus).
    panel_auto_reconnect: bool = True
    # Segundos mínimos entre pasadas de reintento automático.
    panel_auto_reconnect_interval_seconds: float = 15.0

    # Si True, triggers y blocked_if_active refrescan Modbus y usan la lectura física (inputs_raw): un override
    # OFF no tapa un IN activo por hardware; un override ON sigue sirviendo para prueba sin cable. Si False,
    # el trigger sigue el IN efectivo del panel (override tristate, puede sin lectura previa).
    panel_rules_triggers_use_physical_inputs: bool = True

    # Segundos de espera antes de volver a ON los bulones tras `deactivate_outputs_temporary` (0 = al instante).
    panel_temp_deactivate_restore_delay_seconds: int = 3

    # Producción: servir build del frontend desde FastAPI (ruta a frontend/dist o backend/static)
    # Por defecto: carpeta hermana frontend/dist (repo con backend/ y frontend/).
    # Si en el servidor solo copias dist a backend/static, define STATIC_DIR=./static
    static_dir: Optional[str] = None

    # Dispositivo ESP32 zaguán (cliente HTTP saliente backend -> ESP32)
    zaguan_device_host: str = ""
    zaguan_device_port: int = 80
    zaguan_device_timeout_s: float = 0.5
    zaguan_device_port: int = 8000
    zaguan_device_timeout_s: float = 0.5
    # Polling sensores de puerta + sync LED zaguán (hilo aparte del ciclo auto-rules / IN).
    zaguan_door_poll_interval_seconds: float = 0.5

    # Canal COCE central (WebSocket saliente + heartbeat)
    coce_ws_enabled: bool = False
    coce_ws_url: str = ""
    coce_installation_id: str = ""
    coce_ingest_token: str = ""
    coce_heartbeat_interval_seconds: int = 60
    coce_reconnect_seconds: int = 5
    # Mensajes COCE → sucursal: canales de entrega (persistencia siempre en BD local).
    coce_message_send_tablet: bool = True
    coce_message_send_web: bool = True
    # Alerta COCE si sensor de puerta abierta supera este umbral (segundos).
    door_held_alert_seconds: int = 90

    # Llamada P1 → tablets (WebSocket)
    tablet_call_enabled: bool = True
    tablet_call_timeout_seconds: int = 30
    # rule_key del panel (coma-separados): horario_manual, horario_carga_cajero, …
    # Extendido: llamada tablet solo P2 (orquestador). P1 abre zaguán.
    tablet_call_modes: str = "horario_manual,horario_carga_cajero"
    tablet_call_pulsadores: str = "p1"
    # Oficina sin zaguán: en horario_extendido el videoportero P1 llama a tablet
    # en lugar de abrir. Con zaguán (caso normal) dejar false.
    extendido_p1_tablet_call_without_zaguan: bool = False

    # Panphone / CSIP custom1 (placa remota ↔ este FastAPI)
    # Base URL legacy (1 placa). Preferir CSIP_DEVICES para N placas.
    # Base URL de la placa, p. ej. https://192.168.150.50:8090/api/custom1
    csip_enabled: bool = False
    csip_base_url: str = ""
    csip_api_token: Optional[str] = None
    # JSON: {"p1":{"base_url":"http://…/api/custom1","token":"…","led":"p1"}, "p2":{…}, …}
    # Permite N Panphones. Si vacío, se usa CSIP_BASE_URL (p1+p2 en la misma placa).
    csip_devices: str = ""
    csip_timeout_s: float = 5.0
    # Timeout corto solo para led_control (evitar que una placa caída bloquee la otra).
    csip_led_timeout_s: float = 4.0
    # Si se define, los webhooks /api/csip/notify* exigen Bearer o X-API-Key.
    csip_webhook_token: Optional[str] = None
    # Reenviar pulsaciones CSIP al orquestador zaguán (misma lógica que ESP32).
    csip_forward_pulsacion_to_zaguan: bool = False
    # Brillo LED Panphone en led_control (escala CSIP 1–9). None = no enviar el campo.
    # Default 5 alineado con el tester / payload de referencia de la placa.
    csip_led_brightness: Optional[int] = 5
    # Interfaz web de la placa (puerto 8090): ajuste de volumen altavoz/micrófono desde la tablet.
    panphone_web_user: str = "admin"
    panphone_web_password: str = ""
    panphone_web_timeout_s: float = 8.0

    # Locuciones Panphone (audio_play.php) en extendido/autoservicio.
    # Desactivado por defecto: las locuciones se configuran en el panel (relés OUT2–4).
    # Pon true solo si quieres el audio automático del Panphone (pase_por_favor, etc.).
    csip_panphone_locutions_enabled: bool = False
    # INs de «cajero ocupado» (presencia) de los 3 módulos, coma-separados.
    csip_atm_occupied_inputs: str = "IN_01_11,IN_02_10,IN_03_10"
    # Dispositivo CSIP donde se reproducen (videoportero exterior = p1 / .80).
    csip_locution_device_id: str = "p1"
    # Segundos de ocupación continua antes de «demora_operacion».
    csip_atm_delay_locution_seconds: int = 300
    csip_audio_timeout_s: float = 8.0

    # Tras aplicar una actualización del SRC, salir del proceso para que el supervisor
    # (systemd con Restart=always) lo relance con el código nuevo. Por defecto solo bajo systemd.
    panel_restart_after_update: Optional[bool] = None

    @model_validator(mode="after")
    def normalize_api_prefix(self) -> "Settings":
        """Evita API_PREFIX vacío o con barras dobles que rompen el match con el proxy Vite (/api/...)."""
        p = (self.api_prefix or "/api").strip()
        if not p:
            p = "/api"
        if not p.startswith("/"):
            p = "/" + p
        p = p.rstrip("/") or "/api"
        object.__setattr__(self, "api_prefix", p)
        return self


# Ruta base del proyecto backend (para resolver paths relativos)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

settings = Settings()
