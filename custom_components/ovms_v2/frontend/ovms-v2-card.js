/* Fahrzeugkachel zur Integration OVMS V2. Keine externen Abhängigkeiten. */
(() => {
  const PLATFORM = "ovms_v2";
  const MIN_CLIMATE_SOC = 31; // Vorgabe der smart-EQ-Firmware

  const TEXT = {
    de: {
      online: "Verbunden", offline: "Offline", noMessage: "noch keine Meldung",
      range: "Reichweite", odometer: "Kilometerstand", battery12: "12-V-Batterie",
      ambient: "Außentemperatur", batteryTemp: "Akkutemperatur", parking: "Parkdauer", days: "Tage", place: "Standort", tyres: "Reifendruck",
      home: "Zuhause", away: "Unterwegs", noPlace: "Unbekannt", oldPlace: "ohne GPS, evtl. veraltet",
      parked: "Geparkt", locked: "verriegelt", unlocked: "nicht verriegelt", driving: "Zündung an", charging: "Lädt", plugged: "Ladekabel steckt",
      full: (t) => `voll in ${t}`, open: "Offen:", left: "Tür links", right: "Tür rechts", trunk: "Heckklappe",
      climate: "Vorklimatisieren", minutes: "min",
      sending: "Wird gesendet. Das kann bis zu einer Minute dauern.",
      started: (m) => `Vorklimatisierung gestartet, ${m} Minuten.`,
      failed: "Nicht gestartet:", lowSoc: `Erst ab ${MIN_CLIMATE_SOC} % Akkustand möglich.`,
      offlineClimate: "Erst möglich, wenn das Fahrzeug wieder verbunden ist.",
      addPhoto: "Fahrzeugfoto in den Karteneinstellungen auswählen",
      badPhoto: "Fahrzeugfoto konnte nicht geladen werden",
      noDevice: "Bitte in den Karteneinstellungen ein OVMS-V2-Fahrzeug auswählen.",
      soc: "Akkustand", device: "Fahrzeug", name: "Name (optional)", image: "Fahrzeugfoto", image_helper: "Bild hochladen, aus den Medien wählen oder einen Pfad wie /local/smart.jpg eingeben",
      image_fit: "Bildausschnitt", cover: "Foto füllt die Breite", contain: "Ganzes Bild (freigestelltes Fahrzeug)",
      show_climate: "Vorklimatisierung anzeigen", show_tyres: "Reifendruck anzeigen", show_place: "Standort anzeigen", show_map: "Karte mit Koordinaten anzeigen", reported: "gemeldet",
      room: "Raum", humidity: "Luftfeuchte", dry: "Trocken", raining: "Es regnet", rainToday: "Heute", rainYesterday: "Gestern",
      since: (c) => `seit ${c}`, lastPlace: (p) => `Zuletzt ${p}`, chargingWith: (p) => `Lädt mit ${p}`,
      room_name: "Name des Raums", temperature: "Temperatur", humidity_entity: "Luftfeuchtigkeit", rain: "Regensensor (regnet es gerade?)",
      rain_today: "Regenmenge heute", rain_yesterday: "Regenmenge gestern", hide_offline: "Fahrzeugzeile ausblenden, wenn offline",
      vehicle_path: "Seite beim Antippen des Fahrzeugs (z. B. /lovelace/auto)",
      show_connection: "Verbindung im Detail anzeigen", link: "Verbindung", network: "Mobilfunk", lost: "Server nicht erreichbar", module: "Fahrzeug", server: "Dexters Server",
      lastData: "Letzte Daten vom Fahrzeug", today: "heute", yesterday: "gestern", clock: (d, c) => `${d}, ${c} Uhr`,
      signal: ["kein Signal", "schwach", "ausreichend", "gut", "sehr gut"], last: "zuletzt",
      sayServer: "Home Assistant erreicht Dexters Server nicht.", sayOffline: "Das Modul meldet sich nicht. Angezeigt wird der letzte bekannte Stand.",
      saySlow: (n) => `Nur ${n}. Antworten können zu lange dauern, App und Klimabefehle dann scheitern.`,
      sayWeak: "Schwaches Signal, die Verbindung kann abreißen.", sayGood: "Bereit für App und Vorklimatisierung.", sayPlain: "Das Modul meldet sich regelmäßig.",
      day: "Letzte 24 Stunden", now: "jetzt", ago24: "vor 24 h", noRecord: "keine Aufzeichnung",
    },
    en: {
      online: "Connected", offline: "Offline", noMessage: "no message yet",
      range: "Range", odometer: "Odometer", battery12: "12 V battery",
      ambient: "Outside", batteryTemp: "Battery temperature", parking: "Parked for", days: "days", place: "Location", tyres: "Tyre pressure",
      home: "Home", away: "Away", noPlace: "Unknown", oldPlace: "no GPS, may be outdated",
      parked: "Parked", locked: "locked", unlocked: "not locked", driving: "Ignition on", charging: "Charging", plugged: "Cable plugged in",
      full: (t) => `full in ${t}`, open: "Open:", left: "left door", right: "right door", trunk: "tailgate",
      climate: "Precondition", minutes: "min",
      sending: "Sending. This can take up to a minute.",
      started: (m) => `Preconditioning started, ${m} minutes.`,
      failed: "Not started:", lowSoc: `Needs at least ${MIN_CLIMATE_SOC} % charge.`,
      offlineClimate: "Available once the vehicle is connected again.",
      addPhoto: "Choose a vehicle photo in the card settings",
      badPhoto: "The vehicle photo could not be loaded",
      noDevice: "Choose an OVMS V2 vehicle in the card settings.",
      soc: "Battery level", device: "Vehicle", name: "Name (optional)", image: "Vehicle photo", image_helper: "Upload an image, pick one from media or enter a path such as /local/car.jpg",
      image_fit: "Image crop", cover: "Photo fills the width", contain: "Whole image (cut-out vehicle)",
      show_climate: "Show preconditioning", show_tyres: "Show tyre pressure", show_place: "Show location", show_map: "Show map with coordinates", reported: "reported",
      room: "Room", humidity: "Humidity", dry: "Dry", raining: "Raining", rainToday: "Today", rainYesterday: "Yesterday",
      since: (c) => `since ${c}`, lastPlace: (p) => `Last seen: ${p}`, chargingWith: (p) => `Charging at ${p}`,
      room_name: "Room name", temperature: "Temperature", humidity_entity: "Humidity", rain: "Rain sensor (is it raining?)",
      rain_today: "Rain today", rain_yesterday: "Rain yesterday", hide_offline: "Hide vehicle row while offline",
      vehicle_path: "Page to open when tapping the vehicle (e.g. /lovelace/car)",
      show_connection: "Show connection details", link: "Connection", network: "Mobile network", lost: "Server unreachable", module: "Vehicle", server: "Dexter's server",
      lastData: "Last data from vehicle", today: "today", yesterday: "yesterday", clock: (d, c) => `${d}, ${c}`,
      signal: ["no signal", "weak", "fair", "good", "very good"], last: "last seen",
      sayServer: "Home Assistant cannot reach Dexter's server.", sayOffline: "The module is not reporting. Showing the last known state.",
      saySlow: (n) => `${n} only. Replies may take too long for the app and climate commands.`,
      sayWeak: "Weak signal, the connection may drop.", sayGood: "Ready for app and preconditioning.", sayPlain: "The module is reporting regularly.",
      day: "Last 24 hours", now: "now", ago24: "24 h ago", noRecord: "not recorded",
    },
  };
  const words = (hass) => TEXT[String(hass?.locale?.language || hass?.language || "de").startsWith("de") ? "de" : "en"];
  // Pfad, Adresse oder in Home Assistant hochgeladenes Bild
  const photoUrl = (image) => {
    const value = typeof image === "string" ? image : image?.media_content_id || "";
    const upload = value.match(/^media-source:\/\/image_upload\/([\w-]+)$/);
    return upload ? `/api/image/serve/${upload[1]}/original` : value;
  };
  const uiWords = () => words(document.querySelector("home-assistant")?.hass);

  const STYLE = `
    :host { display: block; container-type: inline-size; }
    ha-card {
      --ok: #23795a; --warn: #a36410; --bad: #b0382c;
      --ink: var(--primary-text-color, #1c2422); --soft: var(--secondary-text-color, #5c6664);
      --line: var(--divider-color, #dde1df);
      display: block; overflow: hidden; color: var(--ink); font-variant-numeric: tabular-nums;
    }
    ha-card.dark { --ok: #55b68c; --warn: #dda047; --bad: #ec7b6c; }
    button { font: inherit; color: inherit; background: none; border: 0; padding: 0; margin: 0; text-align: left; cursor: pointer; }
    button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; border-radius: 4px; }
    [hidden] { display: none !important; }
    header { display: flex; justify-content: space-between; align-items: baseline; gap: 4px 16px; flex-wrap: wrap; padding: 16px 20px 12px; }
    h2 { margin: 0; font-size: 20px; line-height: 1.25; font-weight: 600; overflow-wrap: anywhere; }
    .link { font-size: 14px; color: var(--soft); }
    .link b { font-weight: 600; color: var(--ok); }
    .antenna { height: 15px; width: 20px; margin-right: 7px; vertical-align: baseline; color: var(--ok); }
    .off .link b, .off .antenna { color: var(--bad); }

    .photo { position: relative; }
    .photo img { display: block; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }
    .photo.contain { padding: 0 20px; }
    .photo.contain img { object-fit: contain; object-position: center bottom; aspect-ratio: 2 / 1; }
    .off .photo img { filter: grayscale(.85) opacity(.75); }
    .blank { padding: 4px 20px 0; color: var(--soft); text-align: center; font-size: 14px; display: flex; flex-direction: column-reverse; }
    .blank svg { display: block; width: min(50%, 220px); margin: 0 auto -1px; }
    .blank p { margin: 0 0 14px; }

    /* Der Boden unter dem Fahrzeug ist die Akkuanzeige. */
    .ground { display: block; width: 100%; position: relative; height: 18px; background: color-mix(in srgb, var(--ink) 11%, transparent); }
    .fill { position: absolute; inset: 0 auto 0 0; background: var(--level, var(--ok)); transition: width .6s ease; }
    .marks { position: absolute; inset: 0; background: repeating-linear-gradient(90deg, transparent 0 calc(10% - 2px), var(--ha-card-background, var(--card-background-color, #fff)) calc(10% - 2px) 10%); }
    .charging .fill { animation: charge 2.4s ease-in-out infinite; }
    @keyframes charge { 50% { opacity: .55; } }

    .main { display: flex; justify-content: space-between; align-items: flex-end; gap: 12px 24px; flex-wrap: wrap; padding: 14px 20px 16px; }
    .energy { display: flex; align-items: baseline; gap: 22px; }
    .big { font-size: 42px; line-height: 1; font-weight: 600; letter-spacing: -.02em; }
    .big small { font-size: 20px; font-weight: 500; letter-spacing: 0; margin-left: 5px; }
    .big.second { font-size: 28px; font-weight: 500; }
    .big.second small { font-size: 16px; }
    .state { font-size: 15px; }
    .state .open { color: var(--warn); font-weight: 600; }

    .facts { display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid var(--line); margin: 0 20px; }
    .facts button { padding: 8px 12px 10px 0; min-width: 0; display: flex; align-items: baseline; gap: 10px; }
    .text { min-width: 0; }
    /* Unterkante der sichtbaren Form auf der Grundlinie der Überschrift.
       --gap ist der leere Rand unter der Form im 24er-Raster des Icons. */
    ha-icon { --size: 22px; --mdc-icon-size: var(--size); width: var(--size); height: var(--size); flex: none; color: var(--soft);
      contain: layout; position: relative; top: calc(var(--gap, 3) * var(--size) / 24); }
    ha-icon[icon="mdi:counter"] { --gap: 4; }
    ha-icon[icon="mdi:car-battery"] { --gap: 4; }
    ha-icon[icon="mdi:thermometer-lines"] { --gap: 2; }
    ha-icon[icon="mdi:map-marker"] { --gap: 2; }
    ha-icon[icon="mdi:parking"] { --gap: 3; }
    ha-icon[icon="mdi:lock"] { --gap: 2; }
    ha-icon[icon="mdi:lock-open-variant"] { --gap: 2; }
    ha-icon[icon="mdi:fan"] { --gap: 2; }
    ha-icon[icon="mdi:access-point-network"] { --gap: 1; }
    ha-icon[icon="mdi:tire"] { --gap: 2; }
    ha-icon[icon="mdi:ev-plug-type2"] { --gap: 3; }
    ha-icon[icon="mdi:car-key"] { --gap: 0; }
    ha-icon[icon="mdi:weather-partly-cloudy"] { --gap: 2; }
    .warn-icon ha-icon { color: var(--warn); } .bad-icon ha-icon { color: var(--bad); }
    .state ha-icon { --size: 18px; display: inline-block; margin-right: 6px; vertical-align: baseline; }
    .label { display: block; font-size: 13px; color: var(--soft); }
    .value { display: block; font-size: 17px; font-weight: 500; overflow-wrap: anywhere; }
    .value.warn { color: var(--warn); } .value.bad { color: var(--bad); }
    .hint { display: block; font-size: 13px; color: var(--warn); }

    .tyres { display: flex; align-items: center; gap: 14px; border-top: 1px solid var(--line); margin: 0 20px; padding: 14px 0; }
    .tyres { gap: 10px; }
    .tyres .name { flex: 1; display: flex; align-items: baseline; gap: 10px; }
    .tyres .label { flex: 1; }
    .axles { display: grid; grid-template-columns: auto 46px auto; gap: 14px 10px; align-items: center; font-size: 15px; font-weight: 500; }
    .axles svg { grid-column: 2; grid-row: 1 / 3; width: 46px; }
    .axles button:nth-of-type(odd) { grid-column: 1; text-align: right; }
    .axles button:nth-of-type(even) { grid-column: 3; }

    .where { margin: 0 20px 14px; }
    /* Eigener Stapel, damit die Karte nie über Menüs der Oberfläche liegt. */
    .map { isolation: isolate; border-radius: 8px; overflow: hidden; border: 1px solid var(--line);
      --ha-card-border-width: 0; --ha-card-border-radius: 0; --ha-card-box-shadow: none; }
    .map:empty { display: none; }
    .coords { font-size: 13px; color: var(--soft); padding: 6px 0 0; }

    .conn { border-top: 1px solid var(--line); margin: 0 20px; padding: 14px 0 16px; }
    .conn .title { font-size: 15px; font-weight: 500; display: flex; align-items: baseline; gap: 10px; }
    /* Strecke vom Fahrzeug über den Server bis Home Assistant */
    .path { display: grid; grid-template-columns: auto 1fr auto 1fr auto; align-items: center; margin-top: 12px; }
    .node { display: grid; place-items: center; width: 44px; height: 44px; border-radius: 50%; border: 2px solid var(--c); box-sizing: border-box; }
    .node ha-icon { --size: 24px; top: 0; color: var(--ink); }
    .hop { height: 0; border-top: 3px solid var(--c); }
    .hop.cut { border-top-style: dashed; }
    .hop.none, .node.none { --c: color-mix(in srgb, var(--ink) 30%, transparent); }
    .good { --c: var(--ok); } .fair { --c: var(--warn); } .cut { --c: var(--bad); }
    .ends { display: flex; justify-content: space-between; gap: 8px; margin-top: 5px; font-size: 13px; color: var(--soft); }
    .ends span { flex: 1; } .ends span:nth-child(2) { text-align: center; } .ends span:nth-child(3) { text-align: right; }
    .detail { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 12px; margin-top: 14px; }
    .detail button { min-width: 0; }
    .net { display: flex; align-items: center; gap: 12px; }
    .bars { display: flex; align-items: flex-end; gap: 2px; height: 26px; flex: none; }
    .bars i { width: 5px; background: color-mix(in srgb, var(--ink) 20%, transparent); border-radius: 1px; }
    .bars i:nth-child(1) { height: 6px; } .bars i:nth-child(2) { height: 11px; } .bars i:nth-child(3) { height: 16px; } .bars i:nth-child(4) { height: 24px; }
    .bars i.on { background: var(--c); }
    .sub { display: block; font-size: 13px; color: var(--soft); }
    .say { margin: 12px 0 0; font-size: 14px; }
    .day { margin-top: 14px; }
    .strip { display: flex; height: 12px; margin-top: 5px; border-radius: 3px; overflow: hidden; background: color-mix(in srgb, var(--ink) 9%, transparent); }
    .strip i { background: var(--c); min-width: 1px; }
    .strip i.none { --c: transparent; }
    .axis { display: flex; justify-content: space-between; font-size: 12px; color: var(--soft); margin-top: 3px; }
    .key { display: flex; flex-wrap: wrap; gap: 2px 14px; font-size: 13px; color: var(--soft); margin-top: 4px; }
    .key span::before { content: ""; display: inline-block; width: 9px; height: 9px; border-radius: 2px; margin-right: 6px; background: var(--c); }
    .key .none { --c: color-mix(in srgb, var(--ink) 18%, transparent); }

    .climate { border-top: 1px solid var(--line); margin: 0 20px; padding: 14px 0 16px; }
    .climate .row { display: flex; align-items: center; justify-content: space-between; gap: 10px 16px; flex-wrap: wrap; }
    .climate .title { font-size: 15px; font-weight: 500; display: flex; align-items: baseline; gap: 10px; }
    .times { display: flex; flex: 1 1 260px; border: 1px solid color-mix(in srgb, var(--ink) 38%, transparent); border-radius: 8px; overflow: hidden; }
    .times button { flex: 1; min-width: 64px; min-height: 44px; padding: 0 12px; text-align: center; font-size: 15px; font-weight: 500; }
    .times button + button { border-left: 1px solid color-mix(in srgb, var(--ink) 38%, transparent); }
    .times button:focus-visible { outline-offset: -4px; }
    .times button:hover:enabled { background: color-mix(in srgb, var(--ink) 8%, transparent); }
    .times button:disabled { color: var(--soft); opacity: .65; cursor: default; }
    .times button.active { background: var(--ink); color: var(--ha-card-background, var(--card-background-color, #fff)); opacity: 1; }
    .note { margin: 8px 0 0; font-size: 14px; color: var(--soft); overflow-wrap: anywhere; }
    .note.ok { color: var(--ok); } .note.bad { color: var(--bad); }
    .message { padding: 20px; }

    @container (min-width: 560px) {
      .facts { grid-template-columns: repeat(3, 1fr); }
      .photo:not(.contain) img { aspect-ratio: 21 / 9; }
      .times { flex: 0 1 300px; }
      .big { font-size: 50px; } .big.second { font-size: 32px; }
    }
    @media (prefers-reduced-motion: reduce) { .fill { transition: none; animation: none !important; } }
  `;

  // Neutraler Kleinwagen als Platzhalter, bis ein Foto gewählt ist.
  const SIDE = `<svg class="side" viewBox="-5 0 248 159" fill="none" stroke="currentColor" stroke-width="var(--line-width, 3.5)" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
    <path class="body" d="M8 122Q2 118 3 104L6 72Q7 60 12 50L24 24Q30 9 46 7Q90 0 126 7Q142 10 152 22L186 60Q212 63 224 74Q234 84 234 104V116Q234 124 226 124A33 34 0 0 0 160 128H74A33 34 0 0 0 8 122z"/>
    <path d="M86 24Q108 20 124 24Q134 26 140 34L164 62H86zM62 26V62H26L36 36Q40 27 50 26zM75 14V128H160M94 80H112M212 82Q222 82 226 92L212 90z"/>
    <circle cx="41" cy="130" r="25"/><circle cx="193" cy="130" r="25"/><circle cx="41" cy="130" r="8"/><circle cx="193" cy="130" r="8"/></svg>`;
  const TOP = `<svg viewBox="0 0 46 78" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">
    <rect x="8" y="3" width="30" height="72" rx="10"/><path d="M13 25q10-6 20 0l-2 8H15zM14 62q9 4 18 0l-1-7H15z"/>
    <g fill="currentColor" stroke="none"><rect x="2" y="12" width="5" height="14" rx="2"/><rect x="39" y="12" width="5" height="14" rx="2"/><rect x="2" y="52" width="5" height="14" rx="2"/><rect x="39" y="52" width="5" height="14" rx="2"/></g></svg>`;

  // Unterkante des Masts liegt auf der Unterkante des Bildes und damit auf der Schriftlinie.
  const ANTENNA = `<svg class="antenna" viewBox="0 0 24 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
    <path d="M12 7v10M7.8 3.2a5.6 5.6 0 0 0 0 7.6M16.2 3.2a5.6 5.6 0 0 1 0 7.6M4.4 1a9 9 0 0 0 0 12M19.6 1a9 9 0 0 1 0 12"/><circle cx="12" cy="7" r="1.6" fill="currentColor"/></svg>`;

  const HTML = `<ha-card>
    <div class="message" hidden></div>
    <div class="body">
      <header><h2></h2><button class="link" data-info="last_message">${ANTENNA}<b></b> <span></span></button></header>
      <div class="photo" hidden><img alt=""></div>
      <div class="blank" hidden>${SIDE}<p></p></div>
      <button class="ground" data-info="soc"><span class="fill"></span><span class="marks"></span></button>
      <div class="main">
        <div class="energy">
          <button class="big" data-info="soc"><span class="soc"></span><small>%</small></button>
          <button class="big second" data-info="range_estimated"><span class="range"></span><small></small></button>
        </div>
        <div class="state"><ha-icon class="mode"></ha-icon><span class="what"></span> <span class="open"></span></div>
      </div>
      <div class="climate"><div class="row"><span class="title"><ha-icon icon="mdi:fan"></ha-icon><span></span></span><div class="times"></div></div>
        <p class="note" role="status"></p></div>
      <div class="facts">
        <button data-info="odometer"><ha-icon icon="mdi:counter"></ha-icon><span class="text"><span class="label"></span><span class="value"></span></span></button>
        <button data-info="battery_12v"><ha-icon icon="mdi:car-battery"></ha-icon><span class="text"><span class="label"></span><span class="value"></span></span></button>
        <button data-info="battery_temperature"><ha-icon icon="mdi:thermometer-lines"></ha-icon><span class="text"><span class="label"></span><span class="value"></span></span></button>
        <button data-info="ambient_temperature"><ha-icon icon="mdi:weather-partly-cloudy"></ha-icon><span class="text"><span class="label"></span><span class="value"></span></span></button>
        <button data-info="location"><ha-icon icon="mdi:map-marker"></ha-icon><span class="text"><span class="label"></span><span class="value"></span><span class="hint"></span></span></button>
        <button data-info="parking_time"><ha-icon icon="mdi:parking"></ha-icon><span class="text"><span class="label"></span><span class="value"></span></span></button>
      </div>
      <div class="where"><div class="map"></div><button class="coords" data-info="location"></button></div>
      <div class="tyres"><span class="name"><ha-icon icon="mdi:tire"></ha-icon><span class="label"></span></span><div class="axles">${TOP}
        <button data-info="tyre_fl"></button><button data-info="tyre_fr"></button>
        <button data-info="tyre_rl"></button><button data-info="tyre_rr"></button></div></div>
      <div class="conn">
        <span class="title"><ha-icon icon="mdi:access-point-network"></ha-icon><span></span></span>
        <div class="path" aria-hidden="true"><span class="node car"><ha-icon icon="mdi:car-side"></ha-icon></span><span class="hop hop-a"></span>
          <span class="node srv"><ha-icon icon="mdi:server"></ha-icon></span><span class="hop hop-b"></span><span class="node good"><ha-icon icon="mdi:home-assistant"></ha-icon></span></div>
        <div class="ends"><span></span><span></span><span>Home Assistant</span></div>
        <div class="detail">
          <button class="net" data-info="network_mode"><span class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span class="text"><span class="label"></span><span class="value"></span><span class="sub"></span></span></button>
          <button class="last" data-info="last_message"><span class="label"></span><span class="value"></span><span class="sub"></span></button>
        </div>
        <p class="say"></p>
        <div class="day"><span class="label"></span><div class="strip" role="img"></div><div class="axis"><span></span><span></span></div><div class="key"></div></div>
      </div>
    </div></ha-card>`;

  class OvmsV2Card extends HTMLElement {
    static getStubConfig(hass) {
      const entity = Object.values(hass?.entities || {}).find((e) => e.platform === PLATFORM && e.device_id);
      return { device: entity?.device_id || "", image_fit: "cover" };
    }

    static getConfigForm() {
      const t = uiWords();
      return {
        schema: [
          { name: "device", required: true, selector: { device: { integration: PLATFORM } } },
          { name: "name", selector: { text: {} } },
          // Gleiches Feld wie in der Bildkarte von Home Assistant
          { name: "image", selector: { media: { accept: ["image/*"], clearable: true, image_upload: true, hide_content_type: true, content_id_helper: t.image_helper } } },
          { name: "image_fit", default: "cover", selector: { select: { mode: "dropdown", options: [
            { value: "cover", label: t.cover }, { value: "contain", label: t.contain }] } } },
          { name: "show_connection", default: true, selector: { boolean: {} } },
          { name: "show_climate", default: true, selector: { boolean: {} } },
          { name: "show_tyres", default: true, selector: { boolean: {} } },
          { name: "show_place", default: true, selector: { boolean: {} } },
          { name: "show_map", default: true, selector: { boolean: {} } },
        ],
        computeLabel: (field) => t[field.name] || field.name,
      };
    }

    setConfig(config) {
      if (!config || typeof config !== "object") throw new Error("Invalid configuration");
      this._config = { image_fit: "cover", show_climate: true, show_tyres: true, show_place: true, show_map: true, show_connection: true, ...config };
      this._ids = null;
      this._render();
    }

    set hass(hass) {
      const old = this._hass;
      this._hass = hass;
      if (!old || old.entities !== hass.entities) this._ids = null;
      if (this._map?.card) this._map.card.hass = hass;
      const changed = !old || !this._ids || old.locale !== hass.locale || old.themes !== hass.themes ||
        old.devices !== hass.devices || Object.values(this._ids).some((id) => old.states[id] !== hass.states[id]);
      if (changed) this._render();
    }

    connectedCallback() { this._timer = setInterval(() => this._render(), 30000); this._render(); }
    disconnectedCallback() { clearInterval(this._timer); }
    getCardSize() { return 8 + (this._config?.show_map ? 4 : 0) + (this._config?.show_connection ? 4 : 0); }
    getGridOptions() { return { columns: 12, min_columns: 6, rows: "auto" }; }

    _build() {
      const root = this.attachShadow({ mode: "open" });
      root.innerHTML = `<style>${STYLE}</style>${HTML}`;
      this._$ = (s) => root.querySelector(s);
      root.querySelectorAll("[data-info]").forEach((el) => el.addEventListener("click", () => {
        const entityId = this._ids?.[el.dataset.info];
        if (entityId) this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId } }));
      }));
      this._$("img").addEventListener("load", () => this._sharpen());
      this._$("img").addEventListener("error", () => {
        const img = this._$("img");
        if (img.getAttribute("src") !== this._photo) { img.src = this._photo; return; } // nur die Vorschau fehlt
        this._photoError = this._photo;
        this._render();
      });
      for (const minutes of [5, 10, 15]) {
        const button = document.createElement("button");
        button.dataset.minutes = minutes;
        button.addEventListener("click", () => this._climate(minutes));
        this._$(".times").append(button);
      }
    }

    /* Entitäten über das Gerät finden: unabhängig von Sprache und Umbenennungen. */
    _resolve() {
      this._ids = {};
      for (const entity of Object.values(this._hass.entities || {})) {
        if (entity.platform === PLATFORM && entity.device_id === this._config.device && entity.translation_key) {
          this._ids[entity.translation_key] = entity.entity_id;
        }
      }
    }

    /* Bilder aus der Medienbibliothek brauchen eine signierte Adresse vom Server. */
    _resolvePhoto(source) {
      if (!source.startsWith("media-source://")) return source;
      if (this._media?.source !== source) {
        const media = (this._media = { source, url: "" });
        this._hass.callWS({ type: "media_source/resolve_media", media_content_id: source })
          .then((result) => { media.url = result.url; }, () => { this._photoError = source; })
          .then(() => this._render());
      }
      return this._media.url;
    }

    /* Hochgeladene Fotos: sofort die kleine Vorschau von Home Assistant, danach das Original. */
    _showPhoto(url) {
      if (this._photo === url) return;
      this._photo = url;
      this._$("img").src = url.replace(/^(\/api\/image\/serve\/[\w-]+)\/original$/, "$1/512x512");
    }
    _sharpen() {
      const url = this._photo;
      if (this._$("img").getAttribute("src") === url) return;
      const full = new Image();
      full.onload = () => { if (this._photo === url) this._$("img").src = url; };
      full.src = url;
    }

    _state(key) {
      const state = this._hass.states[this._ids[key]];
      return state && !["unknown", "unavailable"].includes(state.state) ? state : null;
    }
    _num(key) { const s = this._state(key); const n = s ? Number(s.state) : NaN; return Number.isFinite(n) ? n : null; }
    _on(key) { return this._state(key)?.state === "on"; }
    _format(value, digits) {
      const { language, number_format } = this._hass.locale || {};
      const locale = { comma_decimal: "en-US", decimal_comma: "de", space_comma: "fr", quote_decimal: "de-CH" }[number_format] || language || "de";
      return value.toLocaleString(locale, { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: number_format !== "none" });
    }
    _shown(key, digits) {
      const n = this._num(key);
      return n === null ? "–" : `${this._format(n, digits)} ${this._state(key).attributes.unit_of_measurement || ""}`.trim();
    }
    _ago(iso) {
      const seconds = Math.min(0, (new Date(iso) - Date.now()) / 1000);
      const rtf = new Intl.RelativeTimeFormat(this._hass.locale?.language || "de", { numeric: "auto" });
      if (seconds > -60) return rtf.format(0, "second");
      if (seconds > -5400) return rtf.format(Math.round(seconds / 60), "minute");
      if (seconds > -129600) return rtf.format(Math.round(seconds / 3600), "hour");
      return rtf.format(Math.round(seconds / 86400), "day");
    }

    /* Die Karte von Home Assistant einbetten statt eine eigene mitzubringen. */
    async _showMap(entity) {
      const host = this._$(".map");
      if (this._map?.entity === entity) return;
      const map = (this._map = { entity });
      host.replaceChildren();
      if (!entity || !window.loadCardHelpers) return;
      try {
        const helpers = await window.loadCardHelpers();
        if (this._map !== map) return;
        map.card = helpers.createCardElement({
          type: "map", entities: [{ entity, label_mode: "icon" }],
          default_zoom: 17, aspect_ratio: "2:1", theme_mode: "auto",
        });
        map.card.hass = this._hass;
        host.replaceChildren(map.card);
      } catch (err) {
        console.warn("OVMS-Kachel: Karte nicht verfügbar", err);
      }
    }

    /* 0 bis 4 Balken; LTE und GSM melden dieselbe Skala (CSQ). */
    _bars() {
      const dbm = this._num("signal");
      return dbm === null ? null : dbm >= -73 ? 4 : dbm >= -83 ? 3 : dbm >= -93 ? 2 : 1;
    }
    _grade(mode) { return !mode ? "good" : /^(LTE|WLAN|5G|NR)/.test(mode) ? "good" : "fair"; }

    _clock(iso) {
      const t = words(this._hass), date = new Date(iso), lang = this._hass.locale?.language || "de";
      const midnight = new Date(); midnight.setHours(0, 0, 0, 0);
      const days = Math.ceil((midnight - date) / 864e5);
      const day = days <= 0 ? t.today : days === 1 ? t.yesterday : date.toLocaleDateString(lang, { day: "numeric", month: "short" });
      const hour12 = { 12: true, 24: false }[this._hass.locale?.time_format];
      return t.clock(day, date.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit", hour12 }));
    }

    /* Netzverlauf der letzten 24 Stunden aus der Aufzeichnung von Home Assistant. */
    async _loadDay() {
      const ids = [this._ids.network_mode, this._ids.connected].filter(Boolean);
      const key = ids.join() + this._hass.states[ids[0]]?.last_changed + this._hass.states[ids[1]]?.last_changed;
      if (!ids.length || !this._hass.callWS || (this._day?.key === key && Date.now() - this._day.at < 600000)) return;
      const day = (this._day = { key, at: Date.now(), parts: this._day?.parts || [] });
      const end = Date.now(), start = end - 864e5;
      try {
        const result = await this._hass.callWS({ type: "history/history_during_period", start_time: new Date(start).toISOString(),
          end_time: new Date(end).toISOString(), entity_ids: ids, minimal_response: true, no_attributes: true });
        if (this._day !== day) return;
        const rows = (id) => (result[id] || []).map((r) => [Math.max(start, (r.lc ?? r.lu) * 1000), r.s]);
        const modes = rows(this._ids.network_mode), links = rows(this._ids.connected);
        const at = (list, time) => list.filter(([from]) => from <= time).pop()?.[1];
        const known = (v) => (v && !["unknown", "unavailable"].includes(v) ? v : "");
        const cuts = [...new Set([start, ...modes.map((r) => r[0]), ...links.map((r) => r[0]), end])].sort((a, b) => a - b);
        day.parts = [];
        cuts.slice(0, -1).forEach((from, i) => {
          const link = known(at(links, from)), mode = known(at(modes, from));
          const name = !link ? "" : link === "off" ? "off" : mode || "on";
          const last = day.parts[day.parts.length - 1];
          if (last?.name === name) last.length += cuts[i + 1] - from;
          else day.parts.push({ name, length: cuts[i + 1] - from });
        });
      } catch (err) {
        console.warn("OVMS-Kachel: Verlauf nicht verfügbar", err);
      }
      this._render();
    }

    _connection(online, t) {
      const $ = this._$, text = (s, v) => { const el = $(s); if (el.textContent !== v) el.textContent = v; };
      const shown = this._config.show_connection;
      $(".conn").hidden = !shown;
      if (!shown) return;
      // Ohne Antwort des Servers sind alle Entitäten "nicht verfügbar".
      const server = this._hass.states[this._ids.connected]?.state !== "unavailable";
      const mode = this._state("network_mode")?.state || "", bars = this._bars();
      const weak = bars !== null && bars < 2;
      const grade = !server ? "none" : !online ? "cut" : this._grade(mode) === "fair" || weak ? "fair" : "good";
      text(".conn .title span", t.link);
      $(".car").className = `node car ${grade}`; $(".hop-a").className = `hop hop-a ${grade}`;
      $(".srv").className = `node srv ${server ? "good" : "cut"}`; $(".hop-b").className = `hop hop-b ${server ? "good" : "cut"}`;
      text(".ends span:nth-child(1)", t.module); text(".ends span:nth-child(2)", t.server);

      const provider = this._state("network_provider")?.state;
      $(".net").hidden = !mode && bars === null;
      $(".net").className = `net ${grade}`;
      text(".net .label", provider || t.network); text(".net .value", mode || "–");
      text(".net .sub", [online ? "" : t.last, bars === null ? "" : `${this._shown("signal", 0)}, ${t.signal[bars]}`].filter(Boolean).join(" "));
      [...$(".bars").children].forEach((el, i) => el.classList.toggle("on", online && i < (bars || 0)));
      $(".bars").hidden = bars === null;

      const message = this._state("last_message");
      text(".last .label", t.lastData);
      text(".last .value", message ? this._clock(message.state) : server ? t.noMessage : "–");
      text(".last .sub", message ? this._ago(message.state) : "");
      text(".say", !server ? t.sayServer : !online ? t.sayOffline : this._grade(mode) === "fair" ? t.saySlow(mode) : weak ? t.sayWeak : mode ? t.sayGood : t.sayPlain);

      this._loadDay();
      const parts = this._day?.parts || [], used = parts.some((p) => p.name);
      $(".day").hidden = !used;
      if (!used) return;
      const kind = (name) => (!name ? "none" : name === "off" ? "cut" : this._grade(name === "on" ? "" : name));
      const label = (name) => (!name ? t.noRecord : name === "off" ? t.offline : name === "on" ? t.online : name);
      const span = (ms) => { const m = Math.round(ms / 60000); return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ""}`; };
      text(".day .label", t.day); text(".axis span:first-child", t.ago24); text(".axis span:last-child", t.now);
      $(".strip").replaceChildren(...parts.map((p) => { const el = document.createElement("i"); el.className = kind(p.name); el.style.flex = `${p.length} 0 0`; el.title = `${label(p.name)}, ${span(p.length)}`; return el; }));
      const sums = {};
      for (const p of parts) sums[p.name] = (sums[p.name] || 0) + p.length;
      const lines = Object.entries(sums).sort((a, b) => !a[0] - !b[0] || b[1] - a[1]);
      $(".key").replaceChildren(...lines.map(([name, ms]) => { const el = document.createElement("span"); el.className = kind(name); el.textContent = `${label(name)} ${span(ms)}`; return el; }));
      $(".strip").setAttribute("aria-label", `${t.day}: ${lines.map(([name, ms]) => `${label(name)} ${span(ms)}`).join(", ")}`);
    }

    _timeLeft() {
      const left = this._num("charge_time_full");
      if (!left) return "";
      const unit = this._state("charge_time_full").attributes.unit_of_measurement;
      const min = Math.round(unit === "h" ? left * 60 : unit === "s" ? left / 60 : left);
      return min >= 60 ? `${Math.floor(min / 60)} h ${min % 60} min` : `${min} min`;
    }

    _parked() {
      const value = this._num("parking_time");
      if (value === null) return "–";
      const factor = { s: 1 / 60, min: 1, h: 60, d: 1440 }[this._state("parking_time").attributes.unit_of_measurement] || 1 / 60;
      const minutes = Math.round(value * factor);
      const t = words(this._hass);
      if (minutes < 60) return `${minutes} min`;
      if (minutes < 2880) return `${Math.floor(minutes / 60)} h`;
      return `${Math.floor(minutes / 1440)} ${t.days}`;
    }

    async _climate(minutes) {
      const entity_id = this._ids[`climate_${minutes}`];
      if (!entity_id || this._busy) return;
      const t = words(this._hass);
      this._busy = minutes;
      this._note = { text: t.sending };
      this._render();
      try {
        await this._hass.callService("button", "press", { entity_id });
        this._note = { text: t.started(minutes), kind: "ok" };
      } catch (err) {
        this._note = { text: `${t.failed} ${err?.message || err}`, kind: "bad" };
      }
      this._busy = null;
      this._render();
      clearTimeout(this._noteTimer);
      this._noteTimer = setTimeout(() => { this._note = null; this._render(); }, 120000);
    }

    _render() {
      if (!this._config || !this._hass) return;
      if (!this.shadowRoot) this._build();
      if (!this._ids) this._resolve();
      const $ = this._$, c = this._config, t = words(this._hass);
      const text = (selector, value) => { const el = $(selector); if (el.textContent !== value) el.textContent = value; };
      const card = $("ha-card");
      const found = Object.keys(this._ids).length > 0;
      $(".message").hidden = found; $(".body").hidden = !found;
      if (!found) { text(".message", t.noDevice); return; }

      const online = this._on("connected");
      card.classList.toggle("dark", !!this._hass.themes?.darkMode);
      card.classList.toggle("off", !online);
      card.classList.toggle("charging", online && this._on("charging"));

      const device = this._hass.devices?.[c.device];
      text("h2", c.name || device?.name_by_user || device?.name || "OVMS");
      const message = this._state("last_message");
      const lost = this._hass.states[this._ids.connected]?.state === "unavailable";
      text(".link b", lost ? t.lost : online ? t.online : t.offline);
      text(".link span", message ? this._ago(message.state) : lost ? "" : t.noMessage);

      const chosen = photoUrl(c.image);
      const image = this._resolvePhoto(chosen);
      const showPhoto = !!image && this._photoError !== image;
      $(".photo").hidden = !showPhoto; $(".blank").hidden = showPhoto;
      $(".photo").classList.toggle("contain", c.image_fit === "contain");
      if (showPhoto) this._showPhoto(image);
      $("img").alt = $("h2").textContent;
      text(".blank p", this._photoError && this._photoError === (image || chosen) ? t.badPhoto : chosen ? "" : t.addPhoto);

      const soc = this._num("soc");
      const width = Math.max(0, Math.min(100, soc ?? 0));
      $(".fill").style.width = `${width}%`;
      card.style.setProperty("--level", soc !== null && soc < 15 ? "var(--bad)" : soc !== null && soc < 30 ? "var(--warn)" : "var(--ok)");
      $(".ground").setAttribute("aria-label", `${t.soc} ${soc === null ? "–" : Math.round(soc)} %`);
      text(".soc", soc === null ? "–" : this._format(soc, 0));
      const range = this._num("range_estimated");
      text(".range", range === null ? "–" : this._format(range, 0));
      text(".second small", `${this._state("range_estimated")?.attributes.unit_of_measurement || "km"} ${t.range}`);

      let what = this._on("ignition") ? t.driving : t.parked;
      if (this._on("charging")) {
        const parts = [t.charging];
        if (this._num("charge_power") > 0) parts[0] += ` ${this._shown("charge_power", 1)}`;
        const left = this._timeLeft();
        if (left) parts.push(t.full(left));
        what = parts.join(", ");
      } else if (this._on("plugged_in")) what = t.plugged;
      const lock = this._state("unlocked");
      if (lock && !this._on("ignition")) what += `, ${lock.state === "on" ? t.unlocked : t.locked}`;
      const icon = this._on("charging") ? "ev-plug-type2" : this._on("ignition") ? "car-key" : !lock ? "parking" : lock.state === "on" ? "lock-open-variant" : "lock";
      $(".mode").setAttribute("icon", `mdi:${icon}`);
      $(".mode").icon = `mdi:${icon}`;
      const open = [["door_fl", t.left], ["door_fr", t.right], ["trunk", t.trunk]].filter(([k]) => this._on(k)).map(([, n]) => n);
      text(".what", what + (open.length ? "." : ""));
      text(".open", open.length ? `${t.open} ${open.join(", ")}` : "");

      const fact = (key, label, value, kind = "") => {
        const el = $(`.facts [data-info=${key}]`);
        el.querySelector(".label").textContent = label;
        el.querySelector(".value").textContent = value;
        el.querySelector(".value").className = `value ${kind}`;
        el.className = kind ? `${kind}-icon` : "";
      };
      const volt = this._num("battery_12v");
      fact("odometer", t.odometer, this._shown("odometer", 0));
      fact("battery_12v", t.battery12, this._shown("battery_12v", 1), volt === null ? "" : volt < 11.8 ? "bad" : volt < 12.2 ? "warn" : "");
      fact("ambient_temperature", t.ambient, this._shown("ambient_temperature", 0));
      fact("battery_temperature", t.batteryTemp, this._shown("battery_temperature", 0));
      fact("parking_time", t.parking, this._on("ignition") ? "–" : this._parked());
      const place = this._state("location");
      const located = place && place.attributes.latitude != null;
      const zone = !located ? t.noPlace : place.state === "home" ? t.home : place.state === "not_home" ? t.away : place.state;
      fact("location", t.place, zone);
      $(".facts [data-info=location]").hidden = !c.show_place;
      text(".hint", located && place.state === "not_home" && !this._on("gps_fix") ? t.oldPlace : "");

      const mapped = c.show_map && located;
      $(".where").hidden = !mapped;
      this._showMap(mapped ? this._ids.location : null);
      if (mapped) {
        const { latitude, longitude } = place.attributes;
        const time = this._state("position_time");
        text(".coords", `${latitude.toFixed(5)}, ${longitude.toFixed(5)}${time ? `, ${t.reported} ${this._ago(time.state)}` : ""}`);
      }

      const wheels = ["fl", "fr", "rl", "rr"];
      $(".tyres").hidden = !c.show_tyres || wheels.every((w) => this._num(`tyre_${w}`) === null);
      text(".tyres .label", t.tyres);
      wheels.forEach((w) => {
        const unit = this._state(`tyre_${w}`)?.attributes.unit_of_measurement;
        text(`[data-info=tyre_${w}]`, this._shown(`tyre_${w}`, unit === "bar" ? 1 : 0));
      });

      this._connection(online, t);

      $(".climate").hidden = !c.show_climate || !this._ids.climate_5;
      text(".climate .title span", t.climate);
      const blocked = !online ? t.offlineClimate : soc !== null && soc < MIN_CLIMATE_SOC ? t.lowSoc : "";
      for (const button of $(".times").children) {
        const minutes = Number(button.dataset.minutes);
        const label = `${minutes} ${t.minutes}`;
        if (button.textContent !== label) button.textContent = label;
        button.disabled = !!blocked || !!this._busy || !this._ids[`climate_${minutes}`];
        button.classList.toggle("active", this._busy === minutes);
      }
      const note = this._note || (blocked ? { text: blocked } : null);
      $(".note").hidden = !note;
      if (note) { text(".note", note.text); $(".note").className = `note ${note.kind || ""}`; }
    }
  }

  /* ---------- Kompakte Übersicht: Raum, Regen und Fahrzeug in zwei Zeilen ---------- */

  const OVERVIEW_STYLE = `
    :host { display: block; container-type: inline-size; }
    ha-card { --ok: #23795a; --comfort: #7fb8a2; --bad: #b0382c; --wet: #2f6f9f; --wet2: #9dbdd4;
      --ink: var(--primary-text-color, #1c2422); --soft: var(--secondary-text-color, #5c6664); --line: var(--divider-color, #dde1df);
      --bg: var(--ha-card-background, var(--card-background-color, #fff)); --rail: color-mix(in srgb, var(--ink) 11%, transparent);
      display: block; overflow: hidden; color: var(--ink); font-variant-numeric: tabular-nums; }
    ha-card.dark { --ok: #55b68c; --comfort: #3f7f68; --bad: #ec7b6c; --wet: #6aa9d6; --wet2: #48718e; }
    button { font: inherit; color: inherit; background: none; border: 0; padding: 0; margin: 0; text-align: left; cursor: pointer; min-width: 0; }
    button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; border-radius: 4px; }
    [hidden] { display: none !important; }
    .message { padding: 20px; }
    .top { display: grid; grid-template-columns: 1fr 1fr 2.35fr; align-items: center; min-height: 78px; }
    .top > * { padding: 10px 20px; border-left: 1px solid var(--line); }
    .top > :first-child { border-left: 0; }
    .head { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
    .head b { font-size: 26px; line-height: 30px; font-weight: 600; white-space: nowrap; }
    .head span { font-size: 14px; color: var(--soft); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .scale { display: block; position: relative; height: 8px; border-radius: 4px; background: var(--rail); margin: 8px 0 4px; }
    .zone { position: absolute; top: 0; bottom: 0; background: var(--comfort); }
    .pin { position: absolute; top: -4px; width: 4px; height: 16px; margin-left: -2px; border-radius: 2px; background: var(--ink); box-shadow: 0 0 0 2px var(--bg); }
    .rain { display: flex; align-items: center; gap: 18px; }
    .now { display: flex; align-items: center; gap: 10px; flex: none; font-size: 20px; font-weight: 600; white-space: nowrap; }
    .now svg { width: 26px; height: 30px; color: var(--soft); }
    .now.wet svg { color: var(--wet); } .now.wet path { fill: currentColor; }
    .amounts { flex: 1; display: grid; gap: 7px; }
    .amounts button { display: grid; grid-template-columns: 62px 1fr 66px; align-items: center; font-size: 15px; width: 100%; }
    .amounts i { display: block; height: 12px; border-radius: 2px; background: var(--rail); overflow: hidden; }
    .amounts i::before { content: ""; display: block; height: 100%; width: var(--w, 0%); background: var(--wet); }
    .amounts b { font-weight: 600; text-align: right; }
    .amounts .old { color: var(--soft); } .amounts .old b { font-weight: 400; } .amounts .old i::before { background: var(--wet2); }
    .car { display: grid; grid-template-columns: minmax(170px, 1fr) minmax(180px, 1.6fr) auto minmax(150px, 1fr); gap: 0 28px; align-items: center;
      width: 100%; min-height: 78px; padding: 8px 20px; box-sizing: border-box; }
    .top + .car { border-top: 1px solid var(--line); }
    .who { display: flex; align-items: center; gap: 12px; min-width: 0; }
    .who .text { min-width: 0; }
    .antenna { width: 28px; height: 21px; flex: none; color: var(--ok); }
    .who b, .who small, .where b, .where small { display: block; }
    .who b { font-size: 18px; font-weight: 600; } .who small { font-size: 14px; color: var(--soft); }
    .side { --line-width: 7; position: absolute; width: 60px; bottom: 0; margin-left: -58px; }
    .side .body { fill: var(--bg); }
    .road { display: block; position: relative; height: 38px; }
    .strip { display: block; height: 14px; position: relative; background: var(--rail); }
    .fill { position: absolute; inset: 0 auto 0 0; background: var(--ok); }
    .marks { position: absolute; inset: 0; background: repeating-linear-gradient(90deg, transparent 0 calc(10% - 2px), var(--bg) calc(10% - 2px) 10%); }
    .charging .fill { animation: charge 2.4s ease-in-out infinite; }
    @keyframes charge { 50% { opacity: .55; } }
    .numbers { display: flex; align-items: baseline; gap: 22px; white-space: nowrap; }
    .numbers b { font-size: 32px; line-height: 38px; font-weight: 600; } .numbers span { font-size: 24px; font-weight: 500; }
    .where { text-align: right; font-size: 16px; line-height: 22px; } .where b { font-weight: 500; } .where small { font-size: inherit; color: var(--soft); }
    .off .antenna, .off .who small { color: var(--bad); }
    .off .fill { background: var(--soft); opacity: .6; } .off .side, .off .numbers { color: var(--soft); }
    @container (max-width: 739px) {
      .top { grid-template-columns: 1fr 1fr; }
      .top .rain { grid-column: 1 / 3; border-left: 0; border-top: 1px solid var(--line); }
      .car { grid-template-columns: 1fr auto; gap: 8px 20px; padding: 12px 20px 14px; }
      .drive { grid-column: 1 / 3; grid-row: 2; }
      .numbers { grid-column: 1; grid-row: 3; }
    }
    @container (max-width: 459px) {
      .rain { display: grid; gap: 10px; }
      .head { display: block; } .head span { display: block; }
    }
    @media (prefers-reduced-motion: reduce) { .fill { animation: none !important; } }
  `;

  const OVERVIEW_HTML = `<ha-card>
    <div class="message" hidden></div>
    <div class="top">
      <button class="temp" data-info="x_temperature"><span class="head"><b></b><span></span></span><span class="scale"><span class="zone"></span><span class="pin"></span></span></button>
      <button class="hum" data-info="x_humidity"><span class="head"><b></b><span></span></span><span class="scale"><span class="zone"></span><span class="pin"></span></span></button>
      <div class="rain">
        <button class="now" data-info="x_rain"><svg viewBox="0 0 26 30" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M13 3C9 9 4 13.500 4 19a9 9 0 0 0 18 0c0-5.500-5-10-9-16z"/></svg><span></span></button>
        <div class="amounts"><button class="new" data-info="x_rain_today"><span></span><i></i><b></b></button><button class="old" data-info="x_rain_yesterday"><span></span><i></i><b></b></button></div>
      </div>
    </div>
    <button class="car">
      <span class="who">${ANTENNA}<span class="text"><b></b><small></small></span></span>
      <span class="drive"><span class="road">${SIDE}</span><span class="strip"><span class="fill"></span><span class="marks"></span></span></span>
      <span class="numbers"><b></b><span></span></span>
      <span class="where"><b></b><small></small></span>
    </button></ha-card>`;

  // Skala und Wohlfühlbereich
  const SCALES = { temp: { from: 16, to: 26, low: 20, high: 23 }, hum: { from: 20, to: 80, low: 40, high: 60 } };

  class OvmsV2OverviewCard extends OvmsV2Card {
    static getConfigForm() {
      const t = uiWords();
      const sensor = (name, device_class) => ({ name, selector: { entity: { filter: { domain: "sensor", ...(device_class && { device_class }) } } } });
      return {
        schema: [
          { name: "device", required: true, selector: { device: { integration: PLATFORM } } },
          { name: "name", selector: { text: {} } },
          { name: "vehicle_path", selector: { navigation: {} } },
          { name: "hide_offline", default: false, selector: { boolean: {} } },
          { name: "room_name", selector: { text: {} } },
          sensor("temperature", "temperature"), sensor("humidity", "humidity"),
          { name: "rain", selector: { entity: { filter: { domain: "binary_sensor" } } } },
          sensor("rain_today"), sensor("rain_yesterday"),
        ],
        computeLabel: (field) => (field.name === "humidity" ? t.humidity_entity : t[field.name] || field.name),
      };
    }
    static getStubConfig(hass) { return { device: OvmsV2Card.getStubConfig(hass).device }; }

    setConfig(config) {
      if (!config || typeof config !== "object") throw new Error("Invalid configuration");
      this._config = config;
      this._ids = null;
      this._render();
    }
    getCardSize() { return 3; }
    getGridOptions() { return { columns: "full", min_columns: 6, rows: "auto" }; }

    _build() {
      const root = this.attachShadow({ mode: "open" });
      root.innerHTML = `<style>${OVERVIEW_STYLE}</style>${OVERVIEW_HTML}`;
      this._$ = (s) => root.querySelector(s);
      const info = (entityId) => entityId && this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId } }));
      root.querySelectorAll("[data-info]").forEach((el) => el.addEventListener("click", () => info(this._ids?.[el.dataset.info])));
      this._$(".car").addEventListener("click", () => {
        const path = this._config.vehicle_path;
        if (!path) { info(this._ids?.soc); return; }
        history.pushState(null, "", path);
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      });
    }

    _resolve() {
      super._resolve();
      this._found = Object.keys(this._ids).length > 0;
      for (const key of ["temperature", "humidity", "rain", "rain_today", "rain_yesterday"]) {
        if (this._config[key]) this._ids[`x_${key}`] = this._config[key];
      }
    }

    _render() {
      if (!this._config || !this._hass) return;
      if (!this.shadowRoot) this._build();
      if (!this._ids) this._resolve();
      const $ = this._$, c = this._config, t = words(this._hass);
      const text = (selector, value) => { const el = $(selector); if (el.textContent !== value) el.textContent = value; };
      const card = $("ha-card");
      card.classList.toggle("dark", !!this._hass.themes?.darkMode);

      const gauge = (cls, key, label, digits) => {
        const scale = SCALES[cls], state = this._state(key), value = this._num(key);
        const at = (v) => Math.max(0, Math.min(100, ((v - scale.from) / (scale.to - scale.from)) * 100));
        $(`.${cls}`).hidden = !this._ids[key];
        text(`.${cls} .head b`, value === null ? "–" : this._shown(key, digits));
        text(`.${cls} .head span`, label);
        // Skala in °C; andere Einheiten nur als Zahl
        const fits = cls === "hum" || state?.attributes.unit_of_measurement === "°C";
        $(`.${cls} .zone`).style.cssText = `left:${at(scale.low)}%;width:${at(scale.high) - at(scale.low)}%`;
        $(`.${cls} .scale`).hidden = !fits;
        $(`.${cls} .pin`).hidden = value === null;
        $(`.${cls} .pin`).style.left = `${value === null ? 0 : at(value)}%`;
      };
      gauge("temp", "x_temperature", c.room_name || t.room, 1);
      gauge("hum", "x_humidity", t.humidity, 0);

      const rain = this._state("x_rain");
      $(".now").hidden = !this._ids.x_rain;
      $(".now").classList.toggle("wet", rain?.state === "on");
      text(".now span", !rain ? "–" : rain.state === "on" ? t.raining : t.dry);
      const amounts = ["x_rain_today", "x_rain_yesterday"].map((key) => this._num(key));
      const most = Math.max(0, ...amounts);
      const top = [5, 10, 20, 50, 100].find((limit) => most <= limit) || most;
      [["new", "x_rain_today", t.rainToday], ["old", "x_rain_yesterday", t.rainYesterday]].forEach(([cls, key, label], i) => {
        $(`.${cls}`).hidden = !this._ids[key];
        text(`.${cls} span`, label);
        text(`.${cls} b`, this._shown(key, 1));
        $(`.${cls} i`).style.setProperty("--w", `${((amounts[i] || 0) / top) * 100}%`);
      });
      $(".rain").hidden = !this._ids.x_rain && !this._ids.x_rain_today && !this._ids.x_rain_yesterday;
      $(".top").hidden = [...$(".top").children].every((el) => el.hidden);

      const online = this._on("connected");
      $(".message").hidden = this._found;
      if (!this._found) text(".message", t.noDevice);
      $(".car").hidden = !this._found || (!!c.hide_offline && !online);
      if ($(".car").hidden) return;
      const lost = this._hass.states[this._ids.connected]?.state === "unavailable";
      const charging = online && this._on("charging");
      card.classList.toggle("off", !online);
      card.classList.toggle("charging", charging);
      const device = this._hass.devices?.[c.device];
      const message = this._state("last_message");
      text(".who b", c.name || device?.name_by_user || device?.name || "OVMS");
      text(".who small", lost ? t.lost : !message ? t.noMessage : online ? this._ago(message.state) : t.since(this._clock(message.state)));

      const soc = this._num("soc"), level = Math.max(0, Math.min(100, soc ?? 0));
      $(".fill").style.width = `${level}%`;
      $(".side").style.left = `max(58px, ${level}%)`;
      text(".numbers b", `${soc === null ? "–" : this._format(soc, 0)} %`);
      text(".numbers span", this._shown("range_estimated", 0));

      const place = this._state("location");
      const zone = !place || place.attributes.latitude == null ? t.noPlace : place.state === "home" ? t.home : place.state === "not_home" ? t.away : place.state;
      const lock = this._state("unlocked");
      let first = online ? zone : t.lastPlace(zone), second = lock ? (lock.state === "on" ? t.unlocked : t.locked) : "";
      if (charging) {
        first = this._num("charge_power") > 0 ? t.chargingWith(this._shown("charge_power", 1)) : t.charging;
        const left = this._timeLeft();
        second = left ? t.full(left) : zone;
      } else if (online && this._on("ignition")) second = t.driving;
      else if (online && this._on("plugged_in")) second = t.plugged;
      text(".where b", lost ? "" : first);
      text(".where small", lost ? "" : second);
    }
  }

  if (!customElements.get("ovms-v2-card")) {
    customElements.define("ovms-v2-card", OvmsV2Card);
    window.customCards = window.customCards || [];
    window.customCards.push({ type: "ovms-v2-card", name: "OVMS Fahrzeug", preview: true,
      description: "Fahrzeugfoto, Akkustand, Reichweite, Standort, Verbindung und Vorklimatisierung" });
    customElements.define("ovms-v2-overview-card", OvmsV2OverviewCard);
    window.customCards.push({ type: "ovms-v2-overview-card", name: "OVMS Übersicht", preview: true,
      description: "Kompakt in zwei Zeilen: Raumklima, Regen und Fahrzeug" });
  }
})();
