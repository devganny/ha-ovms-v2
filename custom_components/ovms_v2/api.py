"""Zugriff auf den OVMS-Server von dexters-web.de über das V2-Protokoll.

Alle Lesezugriffe liefern den letzten auf dem Server gespeicherten Stand.
Sie bauen keine Verbindung zum Fahrzeug auf und belasten das Modul nicht.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any
from urllib.parse import quote, urlencode

import aiohttp
from yarl import URL

from .const import API_BASE, COMMAND_TIMEOUT, COMMAND_URL, REQUEST_TIMEOUT


class OvmsError(Exception):
    """Allgemeiner Fehler der Schnittstelle."""


class OvmsConnectionError(OvmsError):
    """Server nicht erreichbar oder unbrauchbare Antwort."""


class OvmsAuthError(OvmsError):
    """Benutzername oder Passwort wurde abgelehnt."""


class OvmsVehicleError(OvmsError):
    """Fahrzeug unbekannt oder nicht lesbar."""


class OvmsCommandError(OvmsError):
    """Befehl wurde nicht bestätigt."""


class OvmsClient:
    """Kleiner Client für Status- und Befehls-API.

    Fehlertexte enthalten bewusst nie die URL, weil diese das Passwort trägt.
    """

    def __init__(
        self, session: aiohttp.ClientSession, username: str, password: str
    ) -> None:
        self._session = session
        self._username = username
        self._password = password

    async def _get(self, *path: str) -> Any:
        # Streng kodieren: auch Leerzeichen, "+" und "/" eindeutig als %XX
        route = "/".join(quote(part, safe="") for part in path)
        login = urlencode(
            {"username": self._username, "password": self._password}, quote_via=quote
        )
        url = URL(f"{API_BASE}/api/{route}?{login}", encoded=True)
        try:
            async with self._session.get(
                url, timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
            ) as response:
                status = response.status
                body = await response.text(errors="replace")
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise OvmsConnectionError(
                f"Server nicht erreichbar ({type(err).__name__})"
            ) from None

        if status == 401:
            raise OvmsAuthError("Anmeldung abgelehnt")
        if status == 403:
            raise OvmsVehicleError("Fahrzeug gehört nicht zu diesem Konto")
        if status == 429:
            raise OvmsConnectionError("Zu viele Anfragen, Server bremst")
        if status == 502 and "paranoid" in body.lower():
            raise OvmsVehicleError("Fahrzeug sendet verschlüsselt (Paranoid Mode)")
        if status != 200:
            raise OvmsConnectionError(f"Server meldet HTTP {status}")
        try:
            return json.loads(body)
        except ValueError:
            raise OvmsConnectionError("Server lieferte kein gültiges JSON") from None

    async def vehicles(self) -> list[dict[str, Any]]:
        """Alle Fahrzeuge des Kontos mit Verbindungsstatus."""
        result = await self._get("vehicles")
        if not isinstance(result, list):
            raise OvmsConnectionError("Unerwartete Antwort der Fahrzeugliste")
        return [item for item in result if isinstance(item, dict) and "id" in item]

    async def record(self, kind: str, vehicle_id: str) -> dict[str, Any]:
        """Datensatz lesen: status, charge, tpms oder location."""
        result = await self._get(kind, vehicle_id)
        if not isinstance(result, dict):
            raise OvmsConnectionError(f"Unerwartete Antwort für {kind}")
        return result

    async def network(self, vehicle_id: str) -> dict[str, Any]:
        """Mobilfunkdaten (Typ F) und Klimazustand (Typ D) aus den Rohmeldungen.

        Typ F enthält auch die Fahrgestellnummer; sie wird hier verworfen.
        """
        result = await self._get("protocol", vehicle_id)
        if not isinstance(result, list):
            raise OvmsConnectionError("Unerwartete Antwort für protocol")
        data: dict[str, Any] = {}
        for row in result:
            if not isinstance(row, dict) or row.get("m_paranoid") not in (None, 0, "0"):
                continue
            if row.get("m_code") == "D" and "hvac" not in data:
                # Feld 18 (Türen 5), Bit 7: Klimatisierung läuft. Dexters
                # aufbereitete Daten enthalten dieses Bit nicht.
                try:
                    doors5 = int(str(row.get("m_msg") or "").split(",")[17])
                except (IndexError, ValueError):
                    continue
                data["hvac"] = int(bool(doors5 & 0x80))
            if row.get("m_code") != "F" or "csq" in data:
                continue
            fields = str(row.get("m_msg") or "").split(",")
            fields += [""] * (11 - len(fields))
            data |= {
                "csq": fields[2].strip(),
                "provider": fields[5].strip(),
                "mode": fields[9].strip(),
                "type": fields[10].strip(),
                "m_msgtime_f": row.get("m_msgtime"),
            }
        return data

    async def command(
        self, vehicle_id: str, vehicle_password: str, command: str, expect: str
    ) -> str:
        """Shell-Befehl senden. Erfolg nur, wenn `expect` in der Antwort steht."""
        try:
            async with self._session.post(
                COMMAND_URL,
                data={
                    "fn.vehicleid": vehicle_id,
                    "fn.carpass": vehicle_password,
                    "fn.cmd": command,
                },
                timeout=aiohttp.ClientTimeout(total=COMMAND_TIMEOUT),
            ) as response:
                body = await response.text(errors="replace")
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise OvmsCommandError(
                f"Keine Antwort ({type(err).__name__}). "
                "Der Befehl kann trotzdem angekommen sein."
            ) from None

        text = " ".join(body.split())
        if vehicle_password:
            text = text.replace(vehicle_password, "***")
        if expect.lower() in text.lower():
            return text
        raise OvmsCommandError(text[:200] or "Leere Antwort des Servers")
