"""Konstanten der OVMS-V2-Integration."""

from datetime import timedelta

DOMAIN = "ovms_v2"

CONF_VEHICLE_ID = "vehicle_id"
CONF_VEHICLE_PASSWORD = "vehicle_password"

DEFAULT_SCAN_INTERVAL = 300
MIN_SCAN_INTERVAL = 60
MAX_SCAN_INTERVAL = 3600

# Server-REST-API (nur lesen) und Dexters Zusatz-API (Befehle über V2)
API_BASE = "https://ovms.dexters-web.de:6869"
COMMAND_URL = "https://dexters-web.de/api/ovms/cmd"

REQUEST_TIMEOUT = 30
# Das Modul versucht bis zu 15 s lang, die Klimatisierung zu starten.
COMMAND_TIMEOUT = 60
# Im Ruhezustand sendet das Modul alle 10 Minuten. Zwei Meldungen dürfen fehlen.
REPORTING_LIMIT = timedelta(minutes=25)
REFRESH_AFTER_COMMAND = timedelta(seconds=30)
# Abruftakt, solange die Klimatisierung läuft
CLIMATE_SCAN_INTERVAL = timedelta(seconds=60)
