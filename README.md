# OVMS V2 (Dexters Web) für Home Assistant

Zeigt ein OVMS-Fahrzeug an, das bei dexters-web.de registriert ist, und startet beim smart EQ die
Vorklimatisierung. Genutzt wird nur das V2-Protokoll. V3/MQTT ist nicht nötig.

## Installation über den Marketplace

1. Einstellungen > Marketplace öffnen und dieses Repository als eigenes Repository vom Typ "Integration"
   hinzufügen: `https://github.com/devganny/ha-ovms-v2`
2. "OVMS V2 (Dexters Web)" herunterladen und Home Assistant neu starten.
3. Einstellungen > Geräte & Dienste > Integration hinzufügen > "OVMS V2".

Neue Versionen erscheinen danach wie andere Updates in Home Assistant.

## Installation von Hand

Den Ordner `custom_components/ovms_v2` nach `/config/custom_components/` kopieren und neu starten.

## Zugangsdaten

| Feld | Bedeutung |
|---|---|
| Benutzername, Passwort | Webseiten-Konto bei dexters-web.de, alternativ ein API-Token |
| Fahrzeugpasswort | Server-Passwort des Fahrzeugs, nur für die Vorklimatisierung |

Home Assistant speichert die Zugangsdaten unverschlüsselt in seiner Konfiguration, wie bei anderen
Integrationen auch. Sie sind damit auch in Backups enthalten.

## Verhalten

- Abgefragt wird alle 5 Minuten der letzte Stand auf dem Server (einstellbar, 1 bis 60 Minuten).
  Das Fahrzeug wird dabei nicht kontaktiert.
- Ist das Fahrzeug offline, bleiben die letzten Werte stehen. "Letzte Meldung" zeigt, wie alt sie sind.
- "Verbindung" ist an, wenn der Server das Fahrzeug als verbunden führt oder die letzte Meldung jünger als
  25 Minuten ist. Die Angabe des Servers allein ist nicht zuverlässig.
- Position: "Standort" für die Karte sowie "Breitengrad" und "Längengrad" als Sensoren. Ohne
  "GPS-Empfang" sendet das Modul womöglich die letzte bekannte Position weiter. "Letzte Positionsmeldung"
  nennt nur den Zeitpunkt der Meldung, nicht den der Ortung.
- Reifendruck bleibt "unbekannt", wenn das Modul nur 0 meldet.
- Klimabefehle werden genau einmal gesendet und gelten nur als erfolgreich, wenn das Modul sie bestätigt.

## Fahrzeugkachel

Die Kachel wird mit der Integration geladen, eine Dashboard-Ressource ist nicht nötig.
Dashboard bearbeiten > Karte hinzufügen > "OVMS Fahrzeug", dann Fahrzeug und Foto auswählen.

Alternativ in YAML, mit einem Foto aus `/config/www/pictures/Cars/`:

    type: custom:ovms-v2-card
    device: <Geräte-ID>
    image: /local/pictures/Cars/smart.png
    image_fit: contain      # cover = Foto füllt die Breite
    show_connection: true
    show_climate: true
    show_tyres: true
    show_place: true
    show_map: true

Der Abschnitt "Verbindung" zeigt den Weg vom Fahrzeug über den Server bis Home Assistant, Netzart, Anbieter
und Signalstärke, den Zeitpunkt der letzten Daten und den Netzverlauf der letzten 24 Stunden. Netzart und
Signal sendet das Modul nur bei Änderungen. Der Verlauf stammt aus der Aufzeichnung von Home Assistant und
beginnt daher erst mit der Installation. Ältere Modul-Firmware unterscheidet WLAN nicht von Mobilfunk; im
WLAN kann dann weiter die Netzart des Modems stehen.

Die Landkarte ist die von Home Assistant. Ihre Kartenbilder lädt der Browser aus dem Internet; mit
`show_map: false` lässt sie sich abschalten.

Fehlt die Kachel nach der Installation, die Seite ohne Cache neu laden (Mac: Cmd+Shift+R).
Die 12-V-Spannung wird unter 12,2 V orange und unter 11,8 V rot.

## Kompakte Übersicht

"OVMS Übersicht" zeigt Raumklima, Regen und die wichtigsten Fahrzeugwerte in zwei Zeilen, gedacht für
Wandtablets. Außer dem Fahrzeug sind alle Felder optional:

    type: custom:ovms-v2-overview-card
    device: <Geräte-ID>
    room_name: Esszimmer
    temperature: sensor.esszimmer_temperatur
    humidity: sensor.esszimmer_luftfeuchtigkeit
    rain: binary_sensor.regen
    rain_today: sensor.regen_heute
    rain_yesterday: sensor.regen_gestern
    vehicle_path: /lovelace/auto   # Seite beim Antippen des Fahrzeugs
    hide_offline: false

Der grüne Bereich der Skalen liegt bei 20 bis 23 °C und 40 bis 60 % Luftfeuchte.

## Voraussetzungen der Vorklimatisierung

- Akkustand mindestens 31 %
- CAN-Schreibzugriff im Modul (`config list xsq`, dort `canwrite: yes`)
- `canwrite.alert` darf nicht auf `yes` stehen. Das Modul setzt diese Sperre selbst, wenn der Zähler der
  HV-Schütze unerwartet springt. Dann erst die Ursache klären, nicht einfach zurücksetzen.
- Vorzeitiges Abschalten unterstützt das Fahrzeug nicht.

## Entfernen

Integration in der Oberfläche löschen, dann `/config/custom_components/ovms_v2` löschen und neu starten.

## Neue Version veröffentlichen

`version` in `custom_components/ovms_v2/manifest.json` erhöhen und auf `main` pushen. Der Workflow
"Release" legt dann automatisch ein passendes GitHub-Release an.
