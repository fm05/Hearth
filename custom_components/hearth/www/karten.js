/* Hearth: eine fertige Karte pro Modul. Kompakt, beim Antippen klappen die Einstellungen auf. */

const STIL = `
  :host { display: block; }
  ha-card { container-type: inline-size; overflow: hidden; }
  .karte { padding: 12px 14px; color: var(--primary-text-color);
    --linie: color-mix(in srgb, var(--primary-text-color) 14%, transparent);
    --flaeche: color-mix(in srgb, var(--primary-text-color) 7%, transparent);
    --ton: var(--primary-color); font-variant-numeric: tabular-nums; }
  .wecker { --ton: #f2a33a; }
  .blutdruck { --ton: #e8616d; }
  .astro { --ton: #93a0f5; }
  .raumklima { --ton: #4fb286; }
  .leise { color: var(--secondary-text-color); font-size: 14px; line-height: 1.4; }
  [hidden] { display: none !important; }
  .kopf { display: flex; align-items: center; gap: 6px; }
  .kopf button { background: none; }
  .kopf .auf { flex: 1; min-width: 0; display: flex; align-items: center; gap: 12px; min-height: 48px;
    padding: 0; text-align: start; }
  .symbol { flex: none; display: grid; place-items: center; width: 44px; height: 44px; border-radius: 14px;
    color: var(--zustand, var(--ton)); background: color-mix(in srgb, var(--zustand, var(--ton)) 20%, transparent); }
  .auf .text { flex: 1; min-width: 0; }
  .oben { display: flex; align-items: baseline; gap: 8px; }
  .gross { font-size: 24px; line-height: 1.15; font-weight: 600; letter-spacing: -0.01em; white-space: nowrap; }
  .oben .leise { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .auf .unten { display: block; font-size: 13px; }
  .kopf .schnell { flex: none; width: 44px; height: 44px; padding: 0; color: var(--secondary-text-color);
    background: var(--flaeche); }
  .schnell[aria-pressed="true"] { color: #1b1210; background: var(--ton); }
  .kopf .pfeil { flex: none; width: 32px; height: 44px; padding: 0; color: var(--secondary-text-color); }
  .pfeil ha-icon { transition: transform 0.25s; }
  .offen .pfeil ha-icon { transform: rotate(180deg); }
  .falte { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.25s ease; }
  .offen .falte { grid-template-rows: 1fr; }
  .falte > div { overflow: hidden; min-height: 0; margin: 0 -4px; padding: 0 4px; }
  .inhalt { display: grid; gap: 20px; padding: 20px 0 6px; }
  .nacht { display: grid; gap: 6px; }
  .nacht .leise { display: flex; justify-content: space-between; gap: 12px; }
  .nacht b { color: var(--primary-text-color); font-weight: 600; }
  .himmel { display: flex; gap: 2px; height: 14px; }
  .himmel i { flex: 1; border-radius: 4px; background: var(--linie); }
  .himmel .klar { background: #58b368; }
  .angaben { display: grid; grid-template-columns: auto 1fr; gap: 10px 16px; margin: 0; font-size: 14px; }
  .angaben dt { color: var(--secondary-text-color); }
  .angaben dd { margin: 0; text-align: right; }
  .weckzeit { display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; }
  .weckzeit .uhr { display: block; font-size: 56px; line-height: 1.05; font-weight: 700; letter-spacing: -0.02em;
    color: var(--ton); }
  .weckzeit .rechts { text-align: right; padding-bottom: 6px; }
  .wecker.block { display: grid; gap: 14px; }
  .wecker .laeuft { display: grid; }
  .sieben { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; margin: 0; padding: 0;
    list-style: none; }
  .sieben li { display: grid; justify-items: center; gap: 2px; padding: 8px 0; border-radius: 10px;
    background: var(--flaeche); font-size: 12px; color: var(--secondary-text-color); }
  .sieben b { font-size: 13px; color: var(--primary-text-color); }
  .sieben .an { background: var(--ton); color: #1b1210; }
  .sieben .an b { color: #1b1210; }
  .reihe { border-top: 1px solid var(--linie); padding-top: 10px; display: grid; gap: 14px; }
  .reihe .titel button { flex: 1; min-width: 0; min-height: 44px; display: flex; align-items: center; gap: 8px;
    padding: 0; background: none; text-align: start; }
  .reihe .titel button > ha-icon { flex: none; color: var(--secondary-text-color); transition: transform 0.25s; }
  .reihe.auf .titel button > ha-icon { transform: rotate(180deg); }
  .luft { display: grid; gap: 16px; margin-top: 14px; }
  .luft button { padding: 0; background: none; text-align: start; }
  .messung { display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; }
  .co2 b { font-size: 42px; line-height: 1; font-weight: 700; color: var(--zustand, var(--ton)); }
  .co2 { white-space: nowrap; }
  .trend { text-align: right; }
  .verlauf svg { display: block; width: 100%; height: 96px; overflow: visible; }
  .verlauf polyline, .verlauf path { fill: none; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round;
    vector-effect: non-scaling-stroke; }
  .verlauf path { stroke-width: 10; }
  .flaeche { position: relative; touch-action: pan-y; cursor: crosshair; }
  .zeiger { position: absolute; top: 0; bottom: 0; width: 1px; background: var(--secondary-text-color); pointer-events: none; }
  .zeiger i { position: absolute; left: -5px; width: 11px; height: 11px; margin-top: -6px; border-radius: 50%;
    background: var(--primary-text-color); }
  .zeiger span { position: absolute; bottom: 100%; margin-bottom: 4px; white-space: nowrap; font-size: 13px;
    font-weight: 600; padding: 2px 8px; border-radius: 8px; background: var(--card-background-color, #222); }
  .achse { display: flex; justify-content: space-between; gap: 8px; font-size: 12px;
    color: var(--secondary-text-color); }
  .rat { padding: 11px 14px; border-radius: 14px;
    background: color-mix(in srgb, var(--zustand, var(--ton)) 14%, transparent); }
  .rat b { display: block; font-weight: 600; }
  .luft .werte { border-block: 1px solid var(--linie); padding-block: 10px; }
  .luft .kachel { display: grid; justify-items: start; min-width: 0; }
  .kachel strong { font-size: 18px; font-weight: 600; white-space: nowrap; }
  .kachel span, .kachel em { font-size: 12px; font-style: normal; }
  .neben { background: var(--flaeche); min-height: 48px; width: 100%; font-weight: 600; }
  section { display: grid; gap: 14px; }
  section:not(.reihe) + section { border-top: 1px solid var(--linie); padding-top: 20px; }
  .titel { display: flex; align-items: center; gap: 12px; min-height: 44px; }
  .titel ha-icon { color: var(--ton); }
  .titel .text { flex: 1; min-width: 0; }
  .titel b { display: block; font-size: 16px; font-weight: 600; }
  .liste { display: grid; gap: 8px; }
  .eintrag { display: flex; align-items: center; gap: 12px; padding: 4px 14px; border-radius: 14px;
    background: var(--flaeche); min-height: 56px; }
  .eintrag .wahl { flex: 1; min-width: 0; min-height: 48px; padding: 0; background: none; text-align: start; }
  .eintrag b { display: block; font-size: 22px; line-height: 1.2; font-weight: 500; }
  .eintrag strong { display: block; font-weight: 600; }
  .eintrag.still b, .eintrag.still strong { opacity: 0.5; }
  .entwurf { display: grid; gap: 14px; padding: 14px; border-radius: 14px; background: var(--flaeche); }
  .entwurf input[type="time"] { font-size: 28px; min-height: 60px; text-align: center; }
  .tage { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px; }
  .tage button { min-height: 44px; padding: 0; font-size: 14px; }
  .tage button[aria-pressed="true"] { background: var(--ton); color: #1b1210; font-weight: 600; }
  .art { display: grid; grid-template-columns: minmax(0, 1fr) 116px 48px; gap: 8px; }
  .entwurf .art input { font-size: 16px; min-height: 48px; min-width: 0; padding: 0 8px; }
  .art input::-webkit-calendar-picker-indicator { display: none; }
  .art button { min-height: 48px; padding: 0; }
  .rhythmus { display: grid; grid-template-columns: repeat(auto-fill, minmax(64px, 1fr)); gap: 6px; }
  .rhythmus button { min-height: 52px; padding: 4px; font-size: 14px; overflow: hidden; text-overflow: ellipsis; }
  .rhythmus small { display: block; font-size: 12px; font-weight: 400; opacity: 0.75; }
  .rhythmus .dienst { background: var(--ton); color: #1b1210; font-weight: 600; }
  .entwurf label { display: grid; gap: 6px; }
  .paar { display: flex; gap: 8px; }
  .paar button { flex: 1; min-height: 48px; }
  .paar .haupt { padding: 0 12px; }
  .aus .rest { opacity: 0.45; }
  .rest { display: grid; gap: 14px; transition: opacity 0.2s; }
  .zeile { display: grid; grid-template-columns: 104px 1fr; align-items: center; gap: 12px;
    min-height: 44px; font-size: 14px; }
  .regler { display: grid; grid-template-columns: 1fr 52px; align-items: center; gap: 12px; }
  .regler output { text-align: right; }
  button, input, select { font: inherit; color: inherit; }
  button { border: 0; cursor: pointer; background: var(--flaeche); border-radius: 12px; }
  button:disabled { cursor: default; opacity: 0.5; }
  :focus-visible { outline: 2px solid var(--ton); outline-offset: 2px; }
  .schalter { appearance: none; width: 52px; height: 32px; margin: 6px 0; border-radius: 16px; flex: none;
    background: var(--linie); position: relative; cursor: pointer; transition: background 0.2s; }
  .schalter::before { content: ""; position: absolute; inset: 4px auto 4px 4px; width: 24px;
    border-radius: 50%; background: #fff; box-shadow: 0 1px 3px #0005; transition: transform 0.2s; }
  .schalter:checked { background: var(--ton); }
  .schalter:checked::before { transform: translateX(20px); }
  input[type="range"] { appearance: none; width: 100%; height: 44px; margin: 0; background: none;
    touch-action: pan-y; cursor: pointer; }
  ::-webkit-slider-runnable-track { height: 8px; border-radius: 4px;
    background: linear-gradient(90deg, var(--ton) var(--anteil), var(--linie) var(--anteil)); }
  ::-moz-range-track { height: 8px; border-radius: 4px;
    background: linear-gradient(90deg, var(--ton) var(--anteil), var(--linie) var(--anteil)); }
  ::-webkit-slider-thumb { appearance: none; width: 24px; height: 24px; margin-top: -8px; border-radius: 50%;
    background: #fff; box-shadow: 0 1px 4px #0006; }
  ::-moz-range-thumb { width: 24px; height: 24px; border: 0; border-radius: 50%; background: #fff;
    box-shadow: 0 1px 4px #0006; }
  select, input[type="time"], .entwurf input { width: 100%; box-sizing: border-box; min-height: 44px; padding: 0 12px;
    border: 1px solid var(--linie); border-radius: 12px; background: var(--flaeche); font-size: 16px;
    color-scheme: inherit; }
  option { background: var(--card-background-color, #222); color: var(--primary-text-color); }
  .stufen { display: flex; align-items: center; justify-content: space-between; border-radius: 12px;
    background: var(--flaeche); }
  .stufen button { width: 48px; height: 44px; background: none; font-size: 20px; }
  .bahn { display: grid; gap: 8px; }
  .balken { display: flex; gap: 3px; height: 12px; }
  .balken i { border-radius: 6px; min-width: 12px; }
  .balken .licht { background: linear-gradient(90deg, #5b2c1d, #d9702b 55%, #ffd38a); }
  .balken .musik { background: color-mix(in srgb, var(--ton) 45%, transparent); }
  .marken { display: flex; justify-content: space-between; gap: 8px; font-size: 13px;
    color: var(--secondary-text-color); }
  .laeuft { margin-top: 12px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 12px 12px 16px; border-radius: 14px;
    background: color-mix(in srgb, var(--ton) 20%, transparent); }
  .laeuft button, .haupt { background: var(--ton); color: #1b1210; font-weight: 600; min-height: 48px;
    padding: 0 20px; }
  .haupt { width: 100%; font-size: 16px; }
  .werte { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .wert { display: grid; justify-items: center; gap: 4px; padding: 14px 4px 6px; border-radius: 16px;
    background: var(--flaeche); min-width: 0; }
  .wert label { font-size: 13px; color: var(--secondary-text-color); }
  .wert input { width: 100%; box-sizing: border-box; border: 0; background: none; text-align: center; padding: 0;
    font-size: 34px; font-weight: 500; letter-spacing: -0.02em; appearance: textfield; -moz-appearance: textfield; }
  .wert input::-webkit-inner-spin-button { appearance: none; }
  .wert .knoepfe { display: flex; width: 100%; }
  .wert .knoepfe button { flex: 1; height: 44px; background: none; font-size: 22px; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; }
  .chips button { display: flex; align-items: center; gap: 8px; min-height: 44px; padding: 0 14px;
    border-radius: 22px; font-size: 14px; border: 1px solid transparent; }
  .chips button[aria-pressed="true"] { border-color: var(--ton);
    background: color-mix(in srgb, var(--ton) 24%, transparent); }
  .chips ha-icon { --mdc-icon-size: 20px; }
  .zeiten { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .zeiten label { display: grid; gap: 6px; font-size: 13px; color: var(--secondary-text-color); }
  .zeiten input { color: var(--primary-text-color); }
  .meldung { font-size: 14px; text-align: center; }
  .fehler { color: var(--error-color, #db4437); }
  @container (max-width: 330px) { .zeile { grid-template-columns: 1fr; gap: 4px; }
    .wert input { font-size: 28px; } .kopf .schnell { display: none; } }
  @media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
`;

/** Element bauen: Text landet immer als Text, nie als HTML. */
function h(tag, eigenschaften = {}, ...kinder) {
  const el = document.createElement(tag);
  for (const [name, wert] of Object.entries(eigenschaften)) {
    if (name.startsWith("on")) el.addEventListener(name.slice(2), wert);
    else if (name in el && name !== "list") el[name] = wert;
    else el.setAttribute(name, wert);
  }
  el.append(...kinder);
  return el;
}

/** Jüngstes Lüften: CO₂ fällt binnen 20 Minuten um 20 % und mindestens 200 ppm. */
function zuletzt_gelueftet(punkte) {
  for (let i = punkte.length - 1; i > 0; i--) {
    const [zeit, wert] = punkte[i];
    if (wert >= punkte[i - 1][1]) continue; // nur das Ende eines Abfalls zählt
    for (let j = i - 1; j >= 0 && zeit - punkte[j][0] <= 20 * 60000; j--) {
      if (punkte[j][1] - wert >= Math.max(200, 0.2 * punkte[j][1])) return zeit;
    }
  }
  return null;
}

/** Richtung der letzten halben Stunde und Minuten bis zur nächsten Schwelle. */
function co2_trend(punkte, jetzt, wert, schwellen) {
  const alt = punkte.find(([zeit]) => jetzt - zeit <= 35 * 60000);
  if (!alt || jetzt - alt[0] < 10 * 60000) return null;
  const je_minute = (wert - alt[1]) / ((jetzt - alt[0]) / 60000);
  const richtung = je_minute > 1 ? "steigt" : je_minute < -1 ? "fällt" : "stabil";
  const ziel = schwellen.find((s) => s > wert);
  const minuten = richtung === "steigt" && ziel ? (ziel - wert) / je_minute : null;
  return { richtung, ziel, minuten: minuten !== null && minuten <= 180 ? minuten : null };
}

/** Wasser in der Luft in g/m³: nur so sind drinnen und draußen vergleichbar. */
function absolute_feuchte(grad, prozent) {
  return (216.7 * (prozent / 100) * 6.112 * Math.exp((17.62 * grad) / (243.12 + grad))) / (273.15 + grad);
}

/**
 * Die nächsten sieben Tage mit dem jeweils frühesten Wecker.
 * `heute` ist "JJJJ-MM-TT", `jetzt` "HH:MM", `fremde` sind Wecker eines Geräts als { datum, zeit }.
 * Heute zählt nur mit, wenn noch etwas klingelt.
 */
function wochenplan(heute, jetzt, eigene, schicht, fremde) {
  const tagnummer = (datum) => Date.parse(datum) / 864e5;
  const tag = (nummer) => {
    const datum = new Date(nummer * 864e5).toISOString().slice(0, 10);
    const wochentag = (new Date(nummer * 864e5).getUTCDay() + 6) % 7;
    const zeiten = [];
    for (const w of eigene ?? []) {
      if (w.an && (w.tage.length ? w.tage.includes(TAGE[wochentag]) : w.am === datum)) {
        zeiten.push({ zeit: w.zeit, quelle: "eigen" });
      }
    }
    let frei = false;
    const seit = schicht?.an ? nummer - tagnummer(schicht.ab) : -1;
    if (seit >= 0) {
      const art = schicht.rhythmus[seit % schicht.rhythmus.length];
      const zeit = art === null ? null : schicht.schichten[art].zeit;
      if (zeit) zeiten.push({ zeit, quelle: "schicht" });
      else frei = true;
    }
    for (const f of fremde) if (f.datum === datum) zeiten.push({ zeit: f.zeit, quelle: "geraet" });
    const offen = zeiten.filter((z) => datum !== heute || z.zeit > jetzt).sort((a, b) => a.zeit.localeCompare(b.zeit));
    return { datum, wochentag, zeit: offen[0]?.zeit ?? null, quelle: offen[0]?.quelle ?? null, frei };
  };
  const start = tagnummer(heute) + (tag(tagnummer(heute)).zeit ? 0 : 1);
  return Array.from({ length: 7 }, (_, i) => tag(start + i));
}

const setzen = (el, text) => {
  if (el.textContent !== text) el.textContent = text;
};

class HearthKarte extends HTMLElement {
  static getConfigForm() {
    return {
      schema: [
        { name: "person", selector: { entity: { filter: { domain: "person" } } } },
        ...(this.typ === "raumklima"
          ? [
              { name: "raum", selector: { text: {} } },
              { name: "wetter", selector: { entity: { filter: { domain: "weather" } } } },
            ]
          : []),
        ...(this.typ === "lichtwecker" ? [] : [{ name: "offen", selector: { boolean: {} } }]),
      ],
      computeLabel: ({ name }) =>
        ({ person: "Person", raum: "Raum", wetter: "Wetter draußen", offen: "Immer aufgeklappt starten" })[name],
      computeHelper: ({ name }) =>
        ({
          person: "Leer: die Person, die gerade angemeldet ist",
          raum: "Nur nötig, wenn du mehrere Räume angelegt hast",
          wetter: "Zeigt, ob Lüften gerade trocknet oder Feuchte hereinbringt",
        })[name],
    };
  }

  static getStubConfig() {
    return {};
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._anzeigen = []; // zeichnen je einen Teil neu
    this._offen = new Map(); // Entität -> noch nicht gesendeter Wert
    this._uhren = new Map();
    this._fremde = []; // eingebaute Karten von Home Assistant
  }

  setConfig(config) {
    this._config = config;
    this._auf = Boolean(config.offen);
    this._modul = null;
    if (this._hass) this._laden();
  }

  getCardSize() {
    return 2;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 9 };
  }

  connectedCallback() {
    this._takt = setInterval(() => this._zeichnen(), 30000);
    if (this._hass && !this._modul) this._laden();
  }

  disconnectedCallback() {
    clearInterval(this._takt);
    this._senden().catch(() => {}); // die Fehlermeldung zeigt Home Assistant selbst
  }

  set hass(hass) {
    const alt = this._hass;
    this._hass = hass;
    for (const karte of this._fremde) karte.hass = hass;
    // Beim Neustart fehlen die Entitäten kurz, danach neu nachsehen
    if (!alt || (!this._modul && alt.config?.state !== hass.config?.state)) this._laden();
    else if (this._modul && this._ids.some((id) => alt.states[id] !== hass.states[id])) {
      this._zeichnen();
    }
  }

  async _laden() {
    const lauf = (this._lauf = Symbol("laden"));
    let module;
    try {
      module = await this._hass.callWS({ type: "hearth/module" });
    } catch {
      if (lauf === this._lauf) this._hinweis("Hearth ist gerade nicht erreichbar. Bitte die Seite neu laden.");
      return;
    }
    if (lauf !== this._lauf) return;
    const passend = module.filter(
      (m) => m.typ === this.constructor.typ && (!this._config.raum || m.titel === this._config.raum),
    );
    const ich = Object.values(this._hass.states).find(
      (s) => s.entity_id.startsWith("person.") && s.attributes.user_id === this._hass.user?.id,
    )?.entity_id;
    const person = this._config.person || ich;
    // Ohne Auswahl darf es auch die einzige Person mit diesem Modul sein
    this._modul =
      passend.find((m) => m.person === person) ||
      (!this._config.person && passend.length === 1 ? passend[0] : null);
    if (!this._modul) {
      this._hinweis(
        `Für ${this._hass.states[person]?.attributes.friendly_name || "diese Person"} gibt es noch kein Modul ` +
          `„${this.constructor.titel}“. Du legst es unter Einstellungen → Geräte & Dienste → Hearth an.`,
      );
      return;
    }
    this._ids = [...Object.values(this._modul.entitaeten), ...Object.values(this._modul.quellen), "sun.sun", this._config.wetter];
    this._anzeigen = [];
    this._fremde = [];
    this._rahmen(this._bauen());
    this._zeichnen();
  }

  _rahmen(inhalt) {
    this.shadowRoot.replaceChildren(h("style", { textContent: STIL }), h("ha-card", {}, inhalt));
  }

  _hinweis(text) {
    this._modul = null;
    this._anzeigen = [];
    this._rahmen(h("div", { className: "karte leise" }, text));
  }

  _zeichnen() {
    if (this._modul) for (const anzeige of this._anzeigen) anzeige();
  }

  _id(key) {
    return this._modul.entitaeten[key];
  }

  _state(key) {
    return this._hass.states[this._id(key)];
  }

  _wert(key) {
    const id = this._id(key);
    return this._offen.has(id) ? this._offen.get(id).wert : this._state(key)?.state;
  }

  _ist_an(key) {
    return this._wert(key) === "on";
  }

  /** Sofort anzeigen, kurz sammeln, dann senden. */
  _aendern(key, wert, dienst, daten, warten = 400) {
    const id = this._id(key);
    if (!id) return;
    clearTimeout(this._uhren.get(id));
    const eintrag = { wert: String(wert), dienst, daten };
    this._offen.set(id, eintrag);
    this._uhren.set(id, setTimeout(() => this._absenden(id).catch(() => {}), warten));
    this._zeichnen();
  }

  async _absenden(id) {
    clearTimeout(this._uhren.get(id));
    const eintrag = this._offen.get(id);
    if (!eintrag) return;
    // Läuft der Aufruf schon, auf ihn warten statt doppelt zu senden
    eintrag.versand ??= this._rufen(id.split(".")[0], eintrag.dienst, id, eintrag.daten);
    try {
      await eintrag.versand;
    } finally {
      if (this._offen.get(id) === eintrag) this._offen.delete(id);
      this._zeichnen();
    }
  }

  /** Alles Offene senden; wirft, wenn etwas nicht ankam. */
  _senden() {
    return Promise.all([...this._offen.keys()].map((id) => this._absenden(id)));
  }

  _rufen(domain, dienst, id, daten = {}, fehler_melden = true) {
    return this._hass.callService(domain, dienst, { entity_id: id, ...daten }, undefined, fehler_melden);
  }

  _druecken(key, fehler_melden) {
    return this._rufen("button", "press", this._id(key), {}, fehler_melden);
  }

  // Bausteine

  /**
   * Kopfzeile, die man antippt, und darunter der Rest.
   * `kopf` liefert { gross, daneben, unten, farbe }, `immer` bleibt auch zugeklappt sichtbar.
   */
  _klappkarte(klasse, icon, kopf, { schnell = [], immer = [], spaeter }, ...inhalt) {
    const gross = h("span", { className: "gross" });
    const daneben = h("span", { className: "leise" });
    const unten = h("span", { className: "leise unten" });
    const innen = h("div", { className: "inhalt" }, ...inhalt);
    const falte = h("div", { className: "falte" }, h("div", {}, innen));
    const stellen = () => {
      karte.classList.toggle("offen", this._auf);
      haupt.setAttribute("aria-expanded", String(this._auf));
      falte.inert = !this._auf;
      if (this._auf && spaeter) {
        spaeter(innen); // Diagramme erst zeichnen, wenn sie Platz haben
        spaeter = null;
      }
    };
    const klappen = () => {
      this._auf = !this._auf;
      stellen();
    };
    const haupt = h(
      "button",
      { type: "button", className: "auf", onclick: klappen },
      h("span", { className: "symbol" }, h("ha-icon", { icon })),
      h("span", { className: "text" }, h("span", { className: "oben" }, gross, daneben), unten),
    );
    const pfeil = h(
      "button",
      { type: "button", className: "pfeil", tabIndex: -1, "aria-hidden": "true", onclick: klappen },
      h("ha-icon", { icon: "mdi:chevron-down" }),
    );
    const karte = h(
      "div",
      { className: `karte ${klasse}` },
      h("div", { className: "kopf" }, haupt, ...schnell, pfeil),
      ...immer,
      falte,
    );
    this._anzeigen.push(() => {
      const k = kopf();
      setzen(gross, k.gross);
      setzen(daneben, k.daneben ?? "");
      setzen(unten, k.unten);
      karte.style.setProperty("--zustand", k.farbe ?? "var(--ton)");
    });
    stellen();
    return karte;
  }

  /** Kleiner Ein/Aus-Knopf im Kopf. */
  _schnell(key, name, icon) {
    const el = h(
      "button",
      {
        type: "button",
        className: "schnell",
        "aria-label": name,
        title: name,
        onclick: () => this._umschalten(key, !this._ist_an(key)),
      },
      h("ha-icon", { icon }),
    );
    this._anzeigen.push(() => el.setAttribute("aria-pressed", String(this._ist_an(key))));
    return el;
  }

  /** Name und Wert untereinander; leere Werte fallen weg. */
  _angaben(...zeilen) {
    return h(
      "dl",
      { className: "angaben" },
      ...zeilen.flatMap(([name, wert]) => {
        const [dt, dd] = [h("dt", {}, name), h("dd")];
        this._anzeigen.push(() => {
          const text = wert();
          dt.hidden = dd.hidden = !text;
          setzen(dd, text || "");
        });
        return [dt, dd];
      }),
    );
  }

  async _einbauen(platz, configs) {
    if (!window.loadCardHelpers) return;
    const helfer = await window.loadCardHelpers();
    for (const config of configs) {
      const karte = helfer.createCardElement(config);
      karte.hass = this._hass;
      this._fremde.push(karte);
      platz.append(karte);
    }
  }

  _quelle_state(name) {
    return this._hass.states[this._modul.quellen[name]];
  }

  /** Zahl mit Einheit, oder nichts, wenn der Wert fehlt. */
  _mit_einheit(state, stellen = 1) {
    if (!state || state.state === "" || !Number.isFinite(Number(state.state))) return "";
    const einheit = state.attributes.unit_of_measurement;
    return `${this._runden(state.state, stellen)}${einheit ? ` ${einheit}` : ""}`;
  }

  _runden(wert, stellen = 0) {
    return new Intl.NumberFormat(this._hass.locale?.language || "de", {
      maximumFractionDigits: stellen,
    }).format(Number(wert));
  }

  _schalter(key, name) {
    const el = h("input", {
      type: "checkbox",
      className: "schalter",
      role: "switch",
      "aria-label": name,
      onchange: () => this._umschalten(key, el.checked),
    });
    this._anzeigen.push(() => {
      el.checked = this._ist_an(key);
    });
    return el;
  }

  _umschalten(key, an) {
    this._aendern(key, an ? "on" : "off", an ? "turn_on" : "turn_off", {}, 0);
  }

  _zahl(key, wert) {
    const { min, max } = this._state(key)?.attributes ?? {};
    if (!Number.isFinite(wert)) return this._zeichnen();
    const neu = Math.min(max ?? wert, Math.max(min ?? wert, wert));
    return this._aendern(key, neu, "set_value", { value: neu });
  }

  _schritt(key, richtung) {
    this._zahl(key, Number(this._wert(key)) + richtung * (this._state(key)?.attributes.step ?? 1));
  }

  _regler(key, name) {
    const el = h("input", {
      type: "range",
      "aria-label": name,
      oninput: () => this._zahl(key, Number(el.value)),
    });
    const text = h("output");
    this._anzeigen.push(() => {
      const { min, max, step } = this._state(key)?.attributes ?? {};
      Object.assign(el, { min, max, step });
      el.value = this._wert(key);
      el.style.setProperty("--anteil", `${((el.value - min) / (max - min)) * 100}%`);
      setzen(text, `${Number(this._wert(key))} %`);
    });
    return this._zeile(name, h("div", { className: "regler" }, el, text));
  }

  _stufen(key, name, anzeige) {
    const text = h("span");
    this._anzeigen.push(() => setzen(text, anzeige(Number(this._wert(key)))));
    return this._zeile(
      name,
      h(
        "div",
        { className: "stufen" },
        h("button", { "aria-label": `${name} verringern`, onclick: () => this._schritt(key, -1) }, "−"),
        text,
        h("button", { "aria-label": `${name} erhöhen`, onclick: () => this._schritt(key, 1) }, "+"),
      ),
    );
  }

  _uhrzeit(key, name) {
    const el = h("input", {
      type: "time",
      "aria-label": name,
      onchange: () => el.value && this._aendern(key, el.value, "set_value", { time: el.value }, 0),
    });
    this._anzeigen.push(() => {
      if (this.shadowRoot.activeElement !== el) el.value = (this._wert(key) || "").slice(0, 5);
    });
    return el;
  }

  _zeile(name, inhalt) {
    return h("div", { className: "zeile" }, h("span", { className: "leise" }, name), inhalt);
  }

  /** Abschnitt mit Hauptschalter; was dazugehört, wird blass, wenn er aus ist. */
  _abschnitt(icon, name, schalter, unterzeile, ...inhalt) {
    const zweite = h("span", { className: "leise" });
    const el = h(
      "section",
      {},
      h(
        "div",
        { className: "titel" },
        h("ha-icon", { icon }),
        h("div", { className: "text" }, h("b", {}, name), zweite),
        this._schalter(schalter, name),
      ),
      ...(inhalt.length ? [h("div", { className: "rest" }, ...inhalt)] : []),
    );
    this._anzeigen.push(() => {
      const an = this._ist_an(schalter);
      el.classList.toggle("aus", !an);
      setzen(zweite, unterzeile(an));
    });
    return el;
  }

  _format(datum, optionen) {
    return new Intl.DateTimeFormat(this._hass.locale?.language || "de", {
      timeZone: this._hass.config?.time_zone,
      ...optionen,
    }).format(datum);
  }

  _uhr(datum) {
    return this._format(datum, { hour: "2-digit", minute: "2-digit" });
  }

  _tag(datum) {
    const tag = (d) => this._format(d, { year: "numeric", month: "2-digit", day: "2-digit" });
    const jetzt = new Date();
    if (tag(datum) === tag(jetzt)) return "heute";
    if (tag(datum) === tag(new Date(jetzt.getTime() + 864e5))) return "morgen";
    if (tag(datum) === tag(new Date(jetzt.getTime() - 864e5))) return "gestern";
    return this._format(datum, { weekday: "long", day: "numeric", month: "long" });
  }
}

const TAGE = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
const TAGE_KURZ = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];

/** ["sun","mon","tue"] -> "So–Di", auch über das Wochenende hinweg. */
function tageText(tage) {
  const an = TAGE.map((t) => tage.includes(t));
  if (an.every(Boolean)) return "jeden Tag";
  const gruppen = [];
  for (let i = 0; i < 7; i++) {
    if (!an[i] || an[(i + 6) % 7]) continue;
    let ende = i;
    while (an[(ende + 1) % 7]) ende++;
    const [a, b] = [TAGE_KURZ[i], TAGE_KURZ[ende % 7]];
    gruppen.push(ende === i ? a : ende === i + 1 ? `${a}, ${b}` : `${a}–${b}`);
  }
  return gruppen.join(", ");
}

class HearthLichtwecker extends HearthKarte {
  static typ = "lichtwecker";
  static titel = "Lichtwecker";

  _bauen() {
    const laeuft = h(
      "div",
      { className: "laeuft", role: "status" },
      h("span", {}, "Der Wecker läuft gerade"),
      h("button", { onclick: () => this._druecken("button.stopp").catch(() => {}) }, "Ausschalten"),
    );
    this._anzeigen.push(() => {
      laeuft.hidden = this._state("binary_sensor.laeuft")?.state !== "on";
    });
    return h(
      "div",
      { className: "karte wecker block" },
      this._kopf(),
      laeuft,
      this._ablauf(),
      this._woche(),
      this._eigene(),
      this._schicht(),
      this._einstellungen(),
    );
  }

  /** Die nächste Weckzeit groß, daneben wie lange noch und woher sie kommt. */
  _kopf() {
    const wann = h("span", { className: "leise" });
    const uhr = h("span", { className: "uhr" });
    const dauer = h("span");
    const quelle = h("span", { className: "leise" });
    this._anzeigen.push(() => {
      const zeit = this._weckzeit();
      const minuten = zeit ? Math.max(0, Math.round((zeit - Date.now()) / 6e4)) : 0;
      const tag = zeit ? this._tag(zeit) : "";
      setzen(wann, zeit ? tag[0].toUpperCase() + tag.slice(1) : "Kein Wecker gestellt");
      setzen(uhr, zeit ? this._uhr(zeit) : "Aus");
      setzen(dauer, !zeit ? "" : minuten < 60 ? `in ${minuten} Min.` : minuten < 2880 ? `in ${Math.round(minuten / 60)} Std.` : `in ${Math.round(minuten / 1440)} Tagen`);
      const art = zeit && this._plan().find((t) => t.datum === this._datum_iso(zeit) && t.zeit === this._hm(zeit))?.quelle;
      const garmin = this._modul.quellen.wecker?.includes("garmin");
      setzen(quelle, { eigen: "eigener Wecker", schicht: "Schichtdienst", geraet: garmin ? "von deiner Garmin" : "von deinem Gerät" }[art] ?? "");
    });
    return h(
      "div",
      { className: "weckzeit" },
      h("div", {}, wann, uhr),
      h("div", { className: "rechts" }, dauer, h("br"), quelle),
    );
  }

  _datum_iso(zeit) {
    return new Intl.DateTimeFormat("sv-SE", { timeZone: this._hass.config?.time_zone }).format(zeit);
  }

  _hm(zeit) {
    return new Intl.DateTimeFormat("sv-SE", { timeZone: this._hass.config?.time_zone, hour: "2-digit", minute: "2-digit" }).format(zeit);
  }

  _plan() {
    const { eigene, schicht } = this._state("sensor.weckzeit")?.attributes ?? {};
    const geraet = this._quelle_state("wecker");
    const fremde = [geraet?.state, ...(geraet?.attributes.next_alarms ?? [])]
      .map((wert) => new Date(wert))
      .filter((zeit) => zeit > Date.now())
      .map((zeit) => ({ datum: this._datum_iso(zeit), zeit: this._hm(zeit) }));
    const jetzt = new Date();
    return wochenplan(this._datum_iso(jetzt), this._hm(jetzt), eigene, schicht, fremde);
  }

  /** Sieben Tage nebeneinander. */
  _woche() {
    const liste = h("ul", { className: "sieben", "aria-label": "Wecker der nächsten sieben Tage" });
    let gezeichnet;
    this._anzeigen.push(() => {
      const plan = this._plan();
      const stand = JSON.stringify(plan);
      if (stand === gezeichnet) return;
      gezeichnet = stand;
      liste.replaceChildren(
        ...plan.map((t) =>
          h("li", { className: t.zeit ? "an" : "" }, h("span", {}, TAGE_KURZ[t.wochentag]), h("b", {}, t.zeit ?? (t.frei ? "frei" : "–"))),
        ),
      );
    });
    return liste;
  }

  _weckzeit() {
    const zeit = new Date(this._state("sensor.weckzeit")?.state);
    return Number.isNaN(zeit.getTime()) ? null : zeit;
  }

  /** Balken: erst Licht, dann Musik. */
  _ablauf() {
    const licht = h("i", { className: "licht" });
    const musik = h("i", { className: "musik" });
    const marken = h("div", { className: "marken" });
    const bahn = h("div", { className: "bahn" }, h("div", { className: "balken" }, licht, musik), marken);
    this._anzeigen.push(() => {
      const weckzeit = this._weckzeit();
      const vorlauf = this._ist_an("switch.licht") ? Number(this._wert("number.vorlauf")) : 0;
      const mitMusik = this._modul.musik && this._ist_an("switch.musik");
      const dauer = mitMusik ? Number(this._wert("number.musik_dauer")) : 0;
      bahn.hidden = !weckzeit || (!vorlauf && !mitMusik);
      if (bahn.hidden) return;
      licht.hidden = !vorlauf;
      musik.hidden = !mitMusik;
      licht.style.flex = `${vorlauf} 0 0`;
      musik.style.flex = `${dauer || 60} 0 0`;
      const teile = [];
      if (vorlauf) teile.push(`Licht ab ${this._uhr(new Date(weckzeit - vorlauf * 6e4))}`);
      if (mitMusik) {
        teile.push(dauer ? `Musik bis ${this._uhr(new Date(+weckzeit + dauer * 6e4))}` : "Musik ohne Ende");
      }
      marken.replaceChildren(...teile.map((t) => h("span", {}, t)));
    });
    return bahn;
  }

  /** Eigene Wecker: antippen zum Ändern, unten einen neuen anlegen. */
  _eigene() {
    const liste = h("div", { className: "liste" });
    const meldung = h("div", { className: "meldung fehler", role: "alert" });
    const hinweis = h("div", { className: "leise" }, "Licht und Musik sind aus, so weckt dich nichts.");
    const lesen = () => this._state("sensor.weckzeit")?.attributes.eigene;
    const gleich = (a, b) => a.zeit === b.zeit && `${a.tage}` === `${b.tage}`;
    let entwurf = null; // { alt, zeit, tage }
    let gezeichnet;

    const senden = async (aendern) => {
      const alle = lesen();
      setzen(meldung, "");
      try {
        if (!alle) throw new Error();
        await this._hass.callWS({
          type: "hearth/wecker",
          modul: this._modul.id,
          wecker: aendern(alle).map(({ zeit, tage, an }) => ({ zeit, tage, an })),
        });
        return true;
      } catch {
        setzen(meldung, "Das hat nicht geklappt. Bitte nochmal versuchen.");
        neu();
        return false;
      }
    };
    const schliessen = () => {
      entwurf = null;
      neu();
    };
    const oeffnen = (alt) => {
      entwurf = { alt, zeit: alt?.zeit ?? "07:00", tage: [...(alt?.tage ?? [])] };
      setzen(meldung, "");
      neu();
      liste.querySelector("input[type=time]")?.focus();
    };

    const formular = () => {
      const wann = h("span", { className: "leise" });
      const text = () => setzen(wann, entwurf.tage.length ? `Klingelt ${tageText(entwurf.tage)}` : "Klingelt einmal");
      text();
      const knopf = (tag, i) => {
        const el = h(
          "button",
          {
            type: "button",
            "aria-label": this._format(new Date(2024, 0, i + 1, 12), { weekday: "long", timeZone: undefined }),
            "aria-pressed": String(entwurf.tage.includes(tag)),
            onclick: () => {
              const an = !entwurf.tage.includes(tag);
              entwurf.tage = TAGE.filter((t) => (t === tag ? an : entwurf.tage.includes(t)));
              el.setAttribute("aria-pressed", String(an));
              text();
            },
          },
          TAGE_KURZ[i],
        );
        return el;
      };
      const speichern = async () => {
        const { alt, zeit, tage } = entwurf;
        if (!zeit) return;
        const fertig = await senden((alle) => {
          const wecker = { zeit, tage, an: true };
          return [...alle.filter((w) => !gleich(w, wecker) && !(alt && gleich(w, alt))), wecker];
        });
        if (fertig) schliessen();
      };
      const loeschen = async () => {
        const { alt } = entwurf;
        const fertig = await senden((alle) => alle.filter((w) => !gleich(w, alt)));
        if (fertig) schliessen();
      };
      return h(
        "div",
        { className: "entwurf" },
        h("input", {
          type: "time",
          "aria-label": "Weckzeit",
          value: entwurf.zeit,
          oninput: (e) => (entwurf.zeit = e.target.value),
        }),
        h("div", { className: "tage", role: "group", "aria-label": "Wochentage" }, ...TAGE.map(knopf)),
        wann,
        h(
          "div",
          { className: "paar" },
          h("button", { type: "button", onclick: schliessen }, "Abbrechen"),
          ...(entwurf.alt ? [h("button", { type: "button", onclick: loeschen }, "Löschen")] : []),
          h("button", { type: "button", className: "haupt", onclick: speichern }, "Speichern"),
        ),
      );
    };

    const eintrag = (w) => {
      const wann = w.tage.length
        ? tageText(w.tage)
        : w.an && w.am
          ? `einmal, ${this._tag(new Date(`${w.am}T12:00`))}`
          : "einmal";
      const schalter = h("input", {
        type: "checkbox",
        className: "schalter",
        role: "switch",
        checked: w.an,
        "aria-label": `Wecker ${w.zeit}, ${wann}`,
        onchange: () => senden((alle) => alle.map((a) => (gleich(a, w) ? { ...a, an: schalter.checked } : a))),
      });
      return h(
        "div",
        { className: w.an ? "eintrag" : "eintrag still" },
        h(
          "button",
          { type: "button", className: "wahl", "aria-label": `Wecker ${w.zeit} ändern`, onclick: () => oeffnen(w) },
          h("b", {}, w.zeit),
          h("span", { className: "leise" }, wann),
        ),
        schalter,
      );
    };

    const neu = () => {
      const eigene = [...(lesen() ?? [])].sort((a, b) => a.zeit.localeCompare(b.zeit));
      liste.replaceChildren(
        ...eigene.map((w) => (entwurf?.alt && gleich(w, entwurf.alt) ? formular() : eintrag(w))),
        entwurf && !(entwurf.alt && eigene.some((w) => gleich(w, entwurf.alt)))
          ? formular()
          : h("button", { type: "button", className: "neben", onclick: () => oeffnen(null) }, "Wecker hinzufügen"),
      );
    };
    this._anzeigen.push(() => {
      hinweis.hidden = this._ist_an("switch.licht") || this._ist_an("switch.musik");
      // Nur bei Änderungen neu bauen, sonst verliert das Formular beim Tippen den Fokus
      const stand = JSON.stringify([lesen(), this._tag(new Date())]);
      if (stand === gezeichnet) return;
      gezeichnet = stand;
      neu();
    });
    return h("div", { className: "liste" }, liste, meldung, hinweis);
  }

  /** Schichtrhythmus: Schichten mit Weckzeit, dazu eine Folge von Tagen, die sich wiederholt. */
  _schicht() {
    const box = h("div", { className: "liste" });
    const meldung = h("div", { className: "meldung fehler", role: "alert" });
    const lesen = () => this._state("sensor.weckzeit")?.attributes.schicht;
    const datum = (d) => new Intl.DateTimeFormat("sv-SE", { timeZone: this._hass.config?.time_zone }).format(d);
    let entwurf = null;
    let gezeichnet;

    const senden = async (schicht) => {
      setzen(meldung, "");
      try {
        await this._hass.callWS({ type: "hearth/wecker", modul: this._modul.id, schicht });
        entwurf = null;
      } catch {
        setzen(meldung, "Das hat nicht geklappt. Bitte nochmal versuchen.");
      }
      neu();
    };
    const oeffnen = () => {
      entwurf = structuredClone(lesen()) ?? {
        an: true,
        ab: datum(new Date()),
        schichten: [
          { name: "Früh", zeit: "04:30" },
          { name: "Spät", zeit: "10:00" },
          { name: "Nacht", zeit: "18:00" },
        ],
        rhythmus: [0, 0, 1, 1, 2, 2, null, null],
      };
      setzen(meldung, "");
      neu();
    };

    const formular = () => {
      const { schichten, rhythmus } = entwurf;
      const arten = schichten.map((s, i) =>
        h(
          "div",
          { className: "art" },
          h("input", {
            type: "text",
            maxLength: 20,
            value: s.name,
            "aria-label": `Name der Schicht ${i + 1}`,
            oninput: (e) => (s.name = e.target.value),
            onchange: () => tage(),
          }),
          h("input", {
            type: "time",
            value: s.zeit ?? "",
            "aria-label": `Weckzeit der Schicht ${i + 1}`,
            oninput: (e) => (s.zeit = e.target.value || null),
          }),
          h(
            "button",
            {
              type: "button",
              "aria-label": `Schicht ${s.name} löschen`,
              onclick: () => {
                schichten.splice(i, 1);
                entwurf.rhythmus = rhythmus.map((n) => (n === null || n === i ? null : n > i ? n - 1 : n));
                neu();
              },
            },
            "✕",
          ),
        ),
      );
      const raster = h("div", { className: "rhythmus", role: "group", "aria-label": "Rhythmus" });
      const text = (el, i) => {
        const n = rhythmus[i];
        el.className = n === null ? "" : "dienst";
        el.replaceChildren(h("small", {}, `Tag ${i + 1}`), n === null ? "Frei" : schichten[n].name || "?");
      };
      const tage = () =>
        raster.replaceChildren(
          ...rhythmus.map((_, i) => {
            const el = h("button", {
              type: "button",
              onclick: () => {
                const n = rhythmus[i] === null ? 0 : rhythmus[i] + 1;
                rhythmus[i] = n < schichten.length ? n : null;
                text(el, i);
              },
            });
            text(el, i);
            return el;
          }),
        );
      tage();
      const laenge = (aendern) => () => {
        aendern();
        tage();
      };
      const speichern = () => {
        if (schichten.some((s) => !s.name.trim())) return setzen(meldung, "Bitte jeder Schicht einen Namen geben.");
        if (!entwurf.ab) return setzen(meldung, "Bitte ein Datum für Tag 1 wählen.");
        senden({ ...entwurf, an: true });
      };
      return h(
        "div",
        { className: "entwurf" },
        h("span", { className: "leise" }, "Schichten mit Weckzeit. Ohne Uhrzeit klingelt nichts."),
        ...arten,
        ...(schichten.length < 10
          ? [
              h(
                "button",
                {
                  type: "button",
                  className: "neben",
                  onclick: () => {
                    schichten.push({ name: `Schicht ${schichten.length + 1}`, zeit: "07:00" });
                    neu();
                  },
                },
                "Schicht hinzufügen",
              ),
            ]
          : []),
        h("span", { className: "leise" }, "Rhythmus: Tag antippen, um die Schicht zu wechseln. Danach beginnt er von vorn."),
        raster,
        h(
          "div",
          { className: "paar" },
          h("button", { type: "button", onclick: laenge(() => rhythmus.length > 1 && rhythmus.pop()) }, "Tag weniger"),
          h("button", { type: "button", onclick: laenge(() => rhythmus.length < 84 && rhythmus.push(null)) }, "Tag mehr"),
        ),
        h(
          "label",
          {},
          h("span", { className: "leise" }, "Tag 1 ist am"),
          h("input", { type: "date", value: entwurf.ab, oninput: (e) => (entwurf.ab = e.target.value) }),
        ),
        h(
          "div",
          { className: "paar" },
          h("button", { type: "button", onclick: () => ((entwurf = null), setzen(meldung, ""), neu()) }, "Abbrechen"),
          h("button", { type: "button", className: "haupt", onclick: speichern }, "Speichern"),
        ),
      );
    };

    const uebersicht = (plan) => {
      if (!plan) return h("button", { type: "button", className: "neben", onclick: oeffnen }, "Schichtdienst einrichten");
      const tag = (plus) => {
        const vergangen = Math.round((Date.parse(datum(new Date())) - Date.parse(plan.ab)) / 864e5) + plus;
        if (vergangen < 0) return null;
        const n = plan.rhythmus[vergangen % plan.rhythmus.length];
        return n === null ? "frei" : `${plan.schichten[n].name}${plan.schichten[n].zeit ? ` ${plan.schichten[n].zeit}` : ""}`;
      };
      const [heute, morgen] = [tag(0), tag(1)];
      const wann = !plan.an
        ? "aus"
        : heute
          ? `heute ${heute}, morgen ${morgen}`
          : `ab ${this._tag(new Date(`${plan.ab}T12:00`))}`;
      const schalter = h("input", {
        type: "checkbox",
        className: "schalter",
        role: "switch",
        checked: plan.an,
        "aria-label": "Schichtdienst",
        onchange: () => senden({ ...plan, an: schalter.checked }),
      });
      return h(
        "div",
        { className: plan.an ? "eintrag" : "eintrag still" },
        h(
          "button",
          { type: "button", className: "wahl", "aria-label": "Schichtdienst ändern", onclick: oeffnen },
          h("strong", {}, "Schichtdienst"),
          h("span", { className: "leise" }, wann),
        ),
        schalter,
      );
    };

    const neu = () => box.replaceChildren(entwurf ? formular() : uebersicht(lesen()));
    this._anzeigen.push(() => {
      const stand = JSON.stringify([lesen(), datum(new Date())]);
      if (stand === gezeichnet) return;
      gezeichnet = stand;
      if (!entwurf) neu();
    });
    return h("div", { className: "liste" }, box, meldung);
  }

  _einstellungen() {
    const zahl = (key) => Number(this._wert(key));
    const teile = [
      this._reihe(
        "mdi:weather-sunset-up",
        "Licht",
        "switch.licht",
        () => `${zahl("number.vorlauf")} Min. vorher, bis ${zahl("number.helligkeit")} %`,
        this._stufen("number.vorlauf", "Beginnt", (n) => `${n} Min. vorher`),
        this._regler("number.helligkeit", "Helligkeit"),
      ),
    ];
    if (this._modul.musik) {
      teile.push(
        this._reihe(
          "mdi:music",
          "Musik",
          "switch.musik",
          () =>
            [
              this._wert("select.quelle"),
              `${zahl("number.lautstaerke")} %`,
              zahl("number.musik_dauer") ? `${zahl("number.musik_dauer")} Min.` : "ohne Ende",
            ]
              .filter((t) => t && t !== "unknown")
              .join(", "),
          this._zeile("Playlist", this._quelle()),
          this._regler("number.lautstaerke", "Lautstärke"),
          this._stufen("number.musik_dauer", "Spielt", (n) => (n ? `${n} Min.` : "ohne Ende")),
        ),
      );
    }
    teile.push(
      this._reihe(
        "mdi:bell-alert-outline",
        "Warnung ohne Wecker",
        "switch.warnung",
        () => `${tageText(this._modul.warntage)} um ${(this._wert("time.warnzeit") ?? "").slice(0, 5)}`,
        this._zeile("Um", this._uhrzeit("time.warnzeit", "Uhrzeit der Warnung")),
      ),
    );
    return h("div", { style: "display:grid;gap:10px" }, ...teile);
  }

  /** Eine Zeile mit Schalter; Antippen zeigt die Regler. */
  _reihe(icon, name, schalter, zusammen, ...inhalt) {
    const zweite = h("span", { className: "leise" });
    const rest = h("div", { className: "rest", hidden: true }, ...inhalt);
    const knopf = h(
      "button",
      {
        type: "button",
        "aria-expanded": "false",
        onclick: () => {
          rest.hidden = !rest.hidden;
          knopf.setAttribute("aria-expanded", String(!rest.hidden));
          el.classList.toggle("auf", !rest.hidden);
        },
      },
      h("span", { className: "text" }, h("b", {}, name), zweite),
      h("ha-icon", { icon: "mdi:chevron-down" }),
    );
    const el = h(
      "section",
      { className: "reihe" },
      h("div", { className: "titel" }, h("ha-icon", { icon }), knopf, this._schalter(schalter, name)),
      rest,
    );
    this._anzeigen.push(() => {
      const an = this._ist_an(schalter);
      el.classList.toggle("aus", !an);
      setzen(zweite, an ? zusammen() : "aus");
    });
    return el;
  }

  _quelle() {
    const el = h("select", {
      "aria-label": "Playlist",
      onchange: () => this._aendern("select.quelle", el.value, "select_option", { option: el.value }, 0),
    });
    this._anzeigen.push(() => {
      const optionen = this._state("select.quelle")?.attributes.options ?? [];
      if (el.dataset.liste !== JSON.stringify(optionen)) {
        el.dataset.liste = JSON.stringify(optionen);
        el.replaceChildren(...optionen.map((o) => h("option", { value: o }, o)));
      }
      el.value = this._wert("select.quelle");
      el.disabled = !optionen.length;
    });
    return el;
  }
}

const UMSTAENDE = [
  ["koffein", "Koffein", "mdi:coffee"],
  ["sport", "Sport", "mdi:run"],
  ["gegessen", "Gegessen", "mdi:silverware-fork-knife"],
  ["nicht_geruht", "Nicht geruht", "mdi:timer-sand"],
  ["schlecht_geschlafen", "Schlecht geschlafen", "mdi:sleep-off"],
  ["krank", "Krank oder Schmerzen", "mdi:emoticon-sick-outline"],
  ["alkohol", "Gestern Alkohol oder Salz", "mdi:glass-wine"],
  ["stress", "Stress oder Ärger", "mdi:emoticon-angry-outline"],
];

class HearthBlutdruck extends HearthKarte {
  static typ = "blutdruck";
  static titel = "Blutdruck";

  _bauen() {
    return this._klappkarte(
      "blutdruck",
      "mdi:heart-pulse",
      () => {
        const letzte = this._letzte();
        if (!letzte) return { gross: "–", unten: "Blutdruck, noch keine Messung" };
        return {
          gross: letzte.wert,
          daneben: letzte.puls ? `Puls ${letzte.puls}` : "",
          unten: `Blutdruck, ${this._tag(letzte.zeit)} ${this._uhr(letzte.zeit)}`,
        };
      },
      { spaeter: (innen) => this._diagramm(innen) },
      this._eingabe(),
      this._abschnitt(
        "mdi:bell-outline",
        "Ans Messen erinnern",
        "switch.erinnerung",
        (an) => (an ? "als Nachricht aufs Handy" : "aus"),
        h(
          "div",
          { className: "zeiten" },
          h("label", {}, "Morgens", this._uhrzeit("time.morgens", "Morgens")),
          h("label", {}, "Abends", this._uhrzeit("time.abends", "Abends")),
        ),
      ),
    );
  }

  /** Neueste Messung, egal ob hier oder direkt bei Garmin eingetragen. */
  _letzte() {
    const hier = this._state("sensor.letzte");
    const { systolisch, diastolisch, puls } = this._modul.quellen;
    const garmin = systolisch && this._hass.states[systolisch];
    const liste = [];
    if (hier?.attributes.gemessen) {
      liste.push({ wert: hier.state, puls: hier.attributes.puls, zeit: new Date(hier.attributes.gemessen) });
    }
    if (garmin?.attributes.measurement_time && Number(garmin.state)) {
      liste.push({
        wert: `${garmin.state}/${this._hass.states[diastolisch]?.state}`,
        puls: this._hass.states[puls]?.state,
        zeit: new Date(garmin.attributes.measurement_time),
      });
    }
    return liste.sort((a, b) => b.zeit - a.zeit)[0];
  }

  _feld(key, name) {
    const el = h("input", {
      type: "number",
      inputMode: "numeric",
      id: key,
      onfocus: () => el.select(),
      onchange: () => this._zahl(key, el.value === "" ? NaN : Math.round(Number(el.value))),
    });
    this._anzeigen.push(() => {
      if (this.shadowRoot.activeElement !== el || this._offen.has(this._id(key))) {
        el.value = Number(this._wert(key));
      }
    });
    return h(
      "div",
      { className: "wert" },
      h("label", { htmlFor: key }, name),
      el,
      h(
        "div",
        { className: "knoepfe" },
        h("button", { "aria-label": `${name} verringern`, onclick: () => this._schritt(key, -1) }, "−"),
        h("button", { "aria-label": `${name} erhöhen`, onclick: () => this._schritt(key, 1) }, "+"),
      ),
    );
  }

  _eingabe() {
    const meldung = h("div", { className: "meldung", role: "status" });
    const knopf = h("button", { className: "haupt" }, "Messung speichern");
    const melden = (text, fehler) => {
      meldung.classList.toggle("fehler", fehler);
      setzen(meldung, text);
    };
    knopf.addEventListener("click", async () => {
      knopf.disabled = true;
      setzen(knopf, "Speichert …");
      melden("", false);
      try {
        await this._senden(); // sonst speichert Hearth noch den alten Wert
        await this._druecken("button.speichern", false);
        melden("Gespeichert", false);
        setTimeout(() => meldung.textContent === "Gespeichert" && melden("", false), 5000);
      } catch (fehler) {
        melden(fehler?.message || "Das hat nicht geklappt. Bitte noch einmal versuchen.", true);
      } finally {
        knopf.disabled = false;
        setzen(knopf, "Messung speichern");
      }
    });
    const chips = UMSTAENDE.filter(([key]) => this._id(`switch.${key}`)).map(([key, name, icon]) => {
      const el = h(
        "button",
        { type: "button", onclick: () => this._umschalten(`switch.${key}`, !this._ist_an(`switch.${key}`)) },
        h("ha-icon", { icon }),
        name,
      );
      this._anzeigen.push(() => el.setAttribute("aria-pressed", String(this._ist_an(`switch.${key}`))));
      return el;
    });
    return h(
      "section",
      {},
      h(
        "div",
        { className: "werte" },
        this._feld("number.systolisch", "Systolisch"),
        this._feld("number.diastolisch", "Diastolisch"),
        this._feld("number.puls", "Puls"),
      ),
      h("div", { className: "chips", role: "group", "aria-label": "Umstände" }, ...chips),
      knopf,
      meldung,
    );
  }

  /** Das eingebaute Diagramm von Home Assistant mit den Garmin-Werten. */
  _diagramm(innen) {
    const { systolisch, diastolisch, puls } = this._modul.quellen;
    if (!systolisch) return;
    const platz = h(
      "section",
      { style: "--ha-card-background:none;--ha-card-border-width:0;--ha-card-box-shadow:none" },
      h("div", { className: "titel" }, h("ha-icon", { icon: "mdi:chart-line" }), h("b", {}, "Letzte 30 Tage")),
    );
    innen.append(platz);
    this._einbauen(platz, [
      {
        type: "statistics-graph",
        chart_type: "line",
        days_to_show: 30,
        period: "day",
        stat_types: ["mean"],
        entities: [
          [systolisch, "Systolisch"],
          [diastolisch, "Diastolisch"],
          [puls, "Puls"],
        ]
          .filter(([entity]) => entity)
          .map(([entity, name]) => ({ entity, name })),
      },
    ]);
  }
}

const GUT = "#58b368";
const MITTEL = "#f2b23a";
const SCHLECHT = "#e8616d";

class HearthAstro extends HearthKarte {
  static typ = "astro";
  static titel = "Astro";

  _bauen() {
    const wetter = (key) => this._quelle_state("wetter")?.attributes[key];
    const prozent = (key) => (wetter(key) == null ? "" : `${this._runden(wetter(key))} %`);
    const sonne = (key) => this._hass.states["sun.sun"]?.attributes[key];
    return this._klappkarte(
      "astro",
      "mdi:telescope",
      () => {
        const ampel = this._state("sensor.ampel");
        const a = ampel?.attributes ?? {};
        const farbe = { Gut: GUT, Mittel: MITTEL, Schlecht: SCHLECHT }[ampel?.state];
        if (!farbe) return { gross: "–", unten: "Sternenhimmel, noch keine Vorhersage", farbe: "var(--ton)" };
        return {
          gross: ampel.state,
          daneben: a.fenster ?? a.hauptproblem ?? "",
          unten: "Sternenhimmel heute Nacht",
          farbe,
        };
      },
      {},
      h(
        "section",
        {},
        this._nacht("Heute Nacht", () => this._state("sensor.ampel")?.attributes),
        this._nacht("Nächste Nacht", () => this._state("sensor.ampel")?.attributes.naechste_nacht),
      ),
      h(
        "section",
        {},
        this._angaben(
          ["Wolken jetzt", () => prozent("cloudcover_percentage")],
          ["Transparenz", () => prozent("transparency_percentage")],
          ["Seeing", () => prozent("seeing_percentage")],
          ["Tau", () => (this._state("sensor.ampel")?.attributes.taugefahr ? "Gefahr, Heizung mitnehmen" : "")],
        ),
      ),
      h(
        "section",
        {},
        this._angaben(
          ["Dunkel, bürgerlich", () => this._dunkel(sonne("next_dusk"), sonne("next_dawn"))],
          ["Nautisch", () => this._dunkel(wetter("sun_next_setting_nautical"), wetter("sun_next_rising_nautical"))],
          ["Astronomisch", () => this._dunkel(wetter("sun_next_setting_astro"), wetter("sun_next_rising_astro"))],
          ["Milchstraßen-Zentrum", () => this._bekannt("sensor.milchstrasse")],
        ),
      ),
      h(
        "section",
        {},
        this._angaben(
          ["Mond", () => prozent("moon_phase")],
          ["Aufgang", () => this._zeitpunkt(wetter("moon_next_rising"))],
          ["Untergang", () => this._zeitpunkt(wetter("moon_next_setting"))],
          ["Neumond", () => this._datum(wetter("moon_next_new_moon"))],
          ["Vollmond", () => this._datum(wetter("moon_next_full_moon"))],
        ),
      ),
      this._abschnitt(
        "mdi:bell-outline",
        "Gute Nacht melden",
        "switch.meldung",
        (an) => (an ? "als Nachricht, wenn es sich lohnt" : "aus"),
        this._zeile("Um", this._uhrzeit("time.meldezeit", "Uhrzeit der Meldung")),
      ),
      this._abschnitt("mdi:aurora", "Polarlicht melden", "switch.polarlicht", (an) => {
        const chance = this._mit_einheit(this._quelle_state("polarlicht"), 0);
        return [an ? "an" : "aus", chance && `Wahrscheinlichkeit gerade ${chance}`].filter(Boolean).join(", ");
      }),
    );
  }

  _bekannt(key) {
    const wert = this._state(key)?.state;
    return ["unknown", "unavailable"].includes(wert) ? "" : wert;
  }

  /** Eine Nacht als Streifen, ein Feld je Stunde. */
  _nacht(name, daten) {
    const ergebnis = h("span");
    const streifen = h("div", { className: "himmel", role: "img" });
    const [von, bis] = [h("span"), h("span")];
    const el = h(
      "div",
      { className: "nacht" },
      h("div", { className: "leise" }, h("b", {}, name), ergebnis),
      streifen,
      h("div", { className: "leise" }, von, bis),
    );
    this._anzeigen.push(() => {
      const d = daten();
      const stunden = d?.stunden ?? [];
      el.hidden = !stunden.length;
      if (el.hidden) return;
      const text = d.fenster
        ? `${d.ampel ?? this._state("sensor.ampel").state}, klar ${d.fenster}`
        : `Keine klare Stunde${d.hauptproblem ? `, ${d.hauptproblem}` : ""}`;
      setzen(ergebnis, text);
      streifen.setAttribute("aria-label", `${name}: ${text}`);
      streifen.replaceChildren(
        ...stunden.map(([zeit, grund]) => h("i", { className: grund ? "" : "klar", title: `${zeit} ${grund ?? "klar"}` })),
      );
      setzen(von, stunden[0][0]);
      setzen(bis, stunden.at(-1)[0]);
    });
    return el;
  }

  _dunkel(ab, bis) {
    if (!ab || !bis) return "";
    const [a, b] = [new Date(ab), new Date(bis)];
    return b < a ? `bis ${this._uhr(b)}` : `${this._uhr(a)} bis ${this._uhr(b)}`;
  }

  _zeitpunkt(zeit) {
    return zeit ? `${this._tag(new Date(zeit))}, ${this._uhr(new Date(zeit))}` : "";
  }

  _datum(zeit) {
    return zeit ? this._format(new Date(zeit), { day: "numeric", month: "long" }) : "";
  }
}

class HearthRaumklima extends HearthKarte {
  static typ = "raumklima";
  static titel = "Raumklima";

  _bauen() {
    const { entitaeten } = this._modul;
    const knopf = h(
      "button",
      { type: "button", className: "neben", onclick: () => this._druecken("button.ansagen").catch(() => {}) },
      "Luft jetzt ansagen",
    );
    this._punkte = [];
    this._geholt = 0;
    return this._klappkarte(
      "raumklima",
      "mdi:air-filter",
      () => {
        const luft = this._state("sensor.lueftung")?.state;
        const staub = this._state("binary_sensor.staub")?.state === "on";
        const farbe = staub || luft === "Lüften nötig" ? SCHLECHT : { Gut: GUT, "Lüften empfohlen": MITTEL }[luft];
        const lueften = zuletzt_gelueftet(this._punkte);
        return {
          gross: staub ? "Feinstaub hoch" : (farbe && { Gut: "Gute Luft" }[luft]) || (farbe ? luft : "–"),
          unten: [this._modul.titel, lueften && `gelüftet ${this._vor(lueften)}`].filter(Boolean).join(", "),
          farbe,
        };
      },
      {
        schnell: entitaeten["switch.ansage"] ? [this._schnell("switch.ansage", "Ansage", "mdi:account-voice")] : [],
        immer: [this._luft()],
      },
      ...[
        ["mdi:account-voice", "Ansage", "switch.ansage", "sagt an, wenn du lüften solltest"],
        ["mdi:alarm-light-outline", "Lichtsignal", "switch.lichtsignal", "Lampe leuchtet rot, solange die Luft schlecht ist"],
        ["mdi:blur", "Feinstaub-Meldung", "switch.staub_meldung", "als Nachricht aufs Handy"],
      ]
        .filter(([, , key]) => entitaeten[key])
        .map(([icon, name, key, text]) => this._abschnitt(icon, name, key, (an) => (an ? text : "aus"))),
      ...(entitaeten["button.ansagen"] ? [knopf] : []),
    );
  }

  /** Alles, was ohne Aufklappen sichtbar ist. Teile ohne Daten oder Anlass verschwinden. */
  _luft() {
    const messung = this._messung();
    const verlauf = h("div", { className: "verlauf" });
    const rat = this._rat();
    const kacheln = h("div", { className: "werte" });
    const werte = [
      ["temperature", "Temperatur", 1, (w) => (w < 19 ? ["kühl", MITTEL] : w <= 23 ? ["angenehm", GUT] : ["warm", MITTEL])],
      ["humidity", "Luftfeuchte", 0, (w) => (w < 40 ? ["trocken", MITTEL] : w <= 60 ? ["gut", GUT] : ["feucht", MITTEL])],
      ["pm25", "Feinstaub", 0, (w) =>
        this._state("binary_sensor.staub")?.state === "on" ? ["hoch", SCHLECHT] : w <= 15 ? ["sauber", GUT] : ["erhöht", MITTEL]],
    ].filter(([key]) => this._modul.quellen[key]);
    for (const [key, name, stellen, urteil] of werte) {
      const zahl = h("strong");
      const wort = h("em");
      kacheln.append(
        h("button", { type: "button", className: "kachel", onclick: () => this._details(key) },
          h("span", { className: "leise" }, name), zahl, wort),
      );
      this._anzeigen.push(() => {
        const state = this._quelle_state(key);
        const text = this._mit_einheit(state, stellen);
        const [urteil_text, farbe] = text ? urteil(Number(state.state)) : ["", ""];
        setzen(zahl, text || "–");
        setzen(wort, urteil_text);
        wort.style.color = farbe;
      });
    }
    let gezeichnet;
    this._anzeigen.push(() => {
      this._holen();
      if (gezeichnet === this._punkte) return;
      gezeichnet = this._punkte;
      this._verlauf(verlauf);
    });
    return h("div", { className: "luft" }, messung, verlauf, rat, kacheln);
  }

  /** CO₂ groß, daneben wohin es geht. */
  _messung() {
    const zahl = h("b");
    const richtung = h("span");
    const prognose = h("span", { className: "leise" });
    const el = h(
      "div",
      { className: "messung" },
      h("button", { type: "button", className: "co2", onclick: () => this._details("co2") },
        zahl, h("span", { className: "leise" }, " ppm CO₂")),
      h("div", { className: "trend" }, richtung, h("br"), prognose),
    );
    this._anzeigen.push(() => {
      const state = this._quelle_state("co2");
      const wert = this._mit_einheit(state) ? Number(state.state) : null;
      setzen(zahl, wert === null ? "–" : this._runden(wert));
      const { co2_empfohlen, co2_an } = this._modul.grenzen ?? {};
      const trend = wert === null ? null : co2_trend(this._punkte, Date.now(), wert, [co2_empfohlen, co2_an]);
      setzen(richtung, trend ? `${{ steigt: "↗", fällt: "↘", stabil: "→" }[trend.richtung]} ${trend.richtung}` : "");
      const dauer = trend?.minuten;
      setzen(
        prognose,
        dauer ? `über ${this._runden(trend.ziel)} in ca. ${dauer < 55 ? `${Math.max(1, Math.round(dauer / 10)) * 10} Min.` : `${Math.round(dauer / 60)} Std.`}` : "",
      );
    });
    return el;
  }

  /** Nur sichtbar, wenn es etwas zu tun gibt: Was passiert beim Lüften? */
  _rat() {
    const titel = h("b");
    const text = h("span", { className: "leise" });
    const el = h("div", { className: "rat" }, titel, text);
    this._anzeigen.push(() => {
      const draussen = this._hass.states[this._config.wetter]?.attributes;
      const feuchte = this._quelle_state("humidity");
      const grad = this._quelle_state("temperature");
      const co2 = Number(this._quelle_state("co2")?.state);
      const staub = this._state("binary_sensor.staub")?.state === "on";
      const stickig = co2 >= (this._modul.grenzen?.co2_empfohlen ?? Infinity);
      const feucht = Number(feuchte?.state) > 60;
      el.hidden = !(stickig || staub || feucht);
      const celsius = (wert, einheit) => (einheit === "°F" ? ((wert - 32) * 5) / 9 : Number(wert));
      let folge = "";
      let unterschied = 0;
      if (draussen?.temperature != null && draussen.humidity != null && this._mit_einheit(feuchte) && this._mit_einheit(grad)) {
        unterschied =
          absolute_feuchte(celsius(draussen.temperature, draussen.temperature_unit), draussen.humidity) -
          absolute_feuchte(celsius(grad.state, grad.attributes.unit_of_measurement), Number(feuchte.state));
        const wirkung =
          unterschied < -0.5 ? "Lüften macht die Luft trockener." : unterschied > 0.5 ? "Lüften bringt Feuchte herein." : "Die Feuchte bleibt etwa gleich.";
        folge = `Draußen ${this._runden(draussen.temperature)} ${draussen.temperature_unit}. ${wirkung}`;
      }
      setzen(
        titel,
        staub ? "Ursache prüfen, dann lüften" : stickig ? "Jetzt 5 bis 10 Minuten lüften" : unterschied > 0.5 ? "Feucht, draußen aber auch" : "Feucht, Lüften hilft",
      );
      setzen(text, staub ? `${folge} Feinstaub draußen ist nicht bekannt.`.trim() : folge);
      text.hidden = !text.textContent;
    });
    return el;
  }

  /** Verlauf aus der Langzeitstatistik, höchstens alle fünf Minuten neu. */
  async _holen() {
    const id = this._modul.quellen.co2;
    if (!id || Date.now() - this._geholt < 5 * 60000) return;
    this._geholt = Date.now();
    try {
      const antwort = await this._hass.callWS({
        type: "recorder/statistics_during_period",
        start_time: new Date(Date.now() - 24 * 3600000).toISOString(),
        statistic_ids: [id],
        period: "5minute",
        types: ["mean", "max"],
      });
      this._punkte = (antwort[id] ?? []).filter((p) => p.mean != null).map((p) => [new Date(p.end).getTime(), p.mean, p.max]);
    } catch {
      return; // ohne Recorder bleibt die Karte ohne Verlauf
    }
    this._zeichnen();
  }

  _verlauf(el) {
    const punkte = this._punkte;
    el.hidden = punkte.length < 2;
    if (el.hidden) return;
    const { co2_empfohlen, co2_an } = this._modul.grenzen ?? {};
    const schwellen = [co2_empfohlen, co2_an].filter(Boolean);
    const unten = 400;
    const hoch = Math.max(...punkte.map((p) => p[1]), ...schwellen, 800);
    const [anfang, ende] = [punkte[0][0], punkte.at(-1)[0]];
    const x = (zeit) => ((zeit - anfang) / (ende - anfang)) * 400;
    const y = (wert) => 96 - ((Math.max(wert, unten) - unten) / (hoch - unten)) * 96;
    const svg = (tag, attribute) => {
      const knoten = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [name, wert] of Object.entries(attribute)) knoten.setAttribute(name, wert);
      return knoten;
    };
    const bild = svg("svg", { viewBox: "0 0 400 96", preserveAspectRatio: "none", role: "img", "aria-label": "CO₂ der letzten 24 Stunden" });
    // Die Linie trägt die Farbe der Stufe, in der sie gerade verläuft
    const farben = svg("linearGradient", { id: "stufen", gradientUnits: "userSpaceOnUse", x1: 0, x2: 0, y1: 0, y2: 96 });
    const grenze = (wert) => (wert ? y(wert) / 96 : 0);
    for (const [ort, farbe] of [
      [0, SCHLECHT], [grenze(co2_an), SCHLECHT], [grenze(co2_an), MITTEL],
      [grenze(co2_empfohlen), MITTEL], [grenze(co2_empfohlen), GUT], [1, GUT],
    ]) farben.append(svg("stop", { offset: ort, "stop-color": farbe }));
    const [, letzter] = punkte.at(-1);
    bild.append(
      farben,
      svg("polyline", { stroke: "url(#stufen)", points: punkte.map(([zeit, wert]) => `${x(zeit).toFixed(1)},${y(wert).toFixed(1)}`).join(" ") }),
      svg("path", { stroke: "url(#stufen)", d: `M400 ${y(letzter).toFixed(1)}h0` }), // Punkt für "jetzt"
    );
    const spitze = Math.max(...punkte.map((p) => p[2] ?? p[1]));
    const punkt = h("i");
    const text = h("span");
    const zeiger = h("div", { className: "zeiger", hidden: true }, punkt, text);
    const flaeche = h("div", { className: "flaeche" }, bild, zeiger);
    const zeigen = (e) => {
      const rahmen = flaeche.getBoundingClientRect();
      const anteil = Math.min(1, Math.max(0, (e.clientX - rahmen.left) / rahmen.width));
      const gesucht = anfang + anteil * (ende - anfang);
      const [zeit, wert] = punkte.reduce((a, b) => (Math.abs(b[0] - gesucht) < Math.abs(a[0] - gesucht) ? b : a));
      const links = (x(zeit) / 400) * 100;
      zeiger.hidden = false;
      zeiger.style.left = `${links}%`;
      punkt.style.top = `${y(wert)}px`;
      text.style.transform = `translateX(-${links}%)`; // bleibt am Rand innerhalb der Karte
      setzen(text, `${this._uhr(new Date(zeit))}: ${this._runden(wert)} ppm`);
    };
    flaeche.addEventListener("pointermove", zeigen);
    flaeche.addEventListener("pointerdown", zeigen);
    flaeche.addEventListener("pointerleave", () => (zeiger.hidden = true));
    el.replaceChildren(
      flaeche,
      h("div", { className: "achse" },
        h("span", {}, `seit ${this._uhr(new Date(anfang))}`),
        h("span", {}, `höchstens ${this._runden(spitze)} ppm`),
        h("span", {}, "jetzt")),
    );
  }

  _vor(zeit) {
    const minuten = Math.round((Date.now() - zeit) / 60000);
    return minuten < 60 ? `vor ${Math.max(minuten, 1)} Min.` : `vor ${Math.round(minuten / 60)} Std.`;
  }

  _details(name) {
    this.dispatchEvent(
      new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._modul.quellen[name] } }),
    );
  }
}

// Frage nach dem Antippen der Live-Aktivität

const FRAGE_STIL = `
  dialog.karte { box-sizing: border-box; width: min(400px, calc(100vw - 32px)); padding: 24px; border: 0; border-radius: 28px;
    background: var(--card-background-color, #222); }
  dialog::backdrop { background: #000a; }
  h2 { margin: 0 0 6px; font-size: 24px; line-height: 1.2; font-weight: 600; outline: none; }
  p { margin: 0; }
  .wahl { display: grid; gap: 10px; margin-top: 22px; }
  .wahl button { min-height: 56px; font-size: 17px; font-weight: 600; }
  .wahl .zu { background: none; font-weight: 400; color: var(--secondary-text-color); }
`;

/** Titel, Erklärung und Knöpfe je Phase; der erste Knopf ist der wichtigste. */
const FRAGEN = {
  vorher: [
    "Wecker abbrechen?",
    "Er hat noch nicht geklingelt. Brichst du ab, bleibt es still und die Wecklampen gehen aus.",
    [["button.stopp", "Wecker abbrechen"]],
    "Nein, wecken lassen",
  ],
  musik: [
    "Wecker ausschalten?",
    "",
    [
      ["button.stopp", "Ausschalten"],
      ["button.weiter", "Musik weiterlaufen lassen"],
      ["button.schlummern", "10 Minuten schlummern"],
    ],
    "Nichts ändern",
  ],
  klingelt: [
    "Wecker ausschalten?",
    "",
    [["button.stopp", "Ausschalten"], ["button.schlummern", "10 Minuten schlummern"]],
    "Nichts ändern",
  ],
  aus: ["Der Wecker läuft nicht mehr", "", [], "Schließen"],
};

const pause = (ms) => new Promise((fertig) => setTimeout(fertig, ms));
let frage_offen;

/** Steht ?hearth-wecker=… in der Adresse, fragen, was mit dem laufenden Wecker passieren soll. */
async function weckerfrage() {
  const adresse = new URL(location.href);
  const neu = adresse.searchParams.get("hearth-wecker");
  if (neu) {
    // Beim Start leitet das Frontend manchmal weiter oder lädt neu, die Frage muss das überstehen
    sessionStorage.setItem("hearth-wecker", neu);
    adresse.searchParams.delete("hearth-wecker");
    history.replaceState(history.state, "", adresse);
  } else if (frage_offen?.isConnected) return;
  const id = sessionStorage.getItem("hearth-wecker");
  if (!id) return;
  frage_offen?.remove();

  const inhalt = h("div");
  const dialog = h("dialog", { className: "karte wecker", "aria-labelledby": "titel" }, inhalt);
  const huelle = (frage_offen = h("div"));
  huelle.attachShadow({ mode: "open" }).append(h("style", { textContent: STIL + FRAGE_STIL }), dialog);
  const beenden = () => {
    sessionStorage.removeItem("hearth-wecker");
    huelle.remove();
  };
  dialog.addEventListener("close", beenden);
  document.body.append(huelle);

  const hass = () => document.querySelector("home-assistant")?.hass;
  const zeigen = (modul) => {
    const [titel, text, knoepfe, zu] = FRAGEN[modul?.phase ?? "aus"];
    const fehler = h("p", { className: "meldung fehler", role: "alert" });
    const druecken = async (key, knopf) => {
      knopf.disabled = true;
      try {
        await hass().callService("button", "press", { entity_id: modul.entitaeten[key] }, undefined, false);
        dialog.close();
      } catch {
        knopf.disabled = false;
        fehler.textContent = "Das hat nicht geklappt. Bitte noch einmal tippen.";
      }
    };
    inhalt.replaceChildren(
      h("h2", { id: "titel", tabIndex: -1, autofocus: true }, titel),
      h("p", { className: "leise" }, text),
      h(
        "div",
        { className: "wahl" },
        ...knoepfe.map(([key, name], i) =>
          h("button", { className: i ? "" : "haupt", onclick: (e) => druecken(key, e.currentTarget) }, name),
        ),
        h("button", { className: "zu", onclick: () => dialog.close() }, zu),
      ),
      fehler,
    );
  };

  // Den Stand frisch holen: nach dem Öffnen der App sind hass.states oft noch alt
  let phase;
  for (let versuch = 0; huelle.isConnected && (dialog.open || versuch < 60); versuch++) {
    try {
      const modul = (await hass().callWS({ type: "hearth/module" })).find((m) => m.id === id);
      if (!huelle.isConnected) return;
      if (phase !== (phase = modul?.phase ?? null)) zeigen(modul); // läuft weiter, während man überlegt
      if (!dialog.open) dialog.showModal();
    } catch {
      // Verbindung noch nicht da: gleich noch einmal
    }
    await pause(dialog.open ? 2000 : 500);
  }
  if (huelle.isConnected) beenden();
}

window.addEventListener("location-changed", weckerfrage);
weckerfrage();

for (const [typ, klasse, name, text] of [
  ["hearth-lichtwecker", HearthLichtwecker, "Hearth Lichtwecker", "Nächster Wecker, Licht, Musik und Warnung"],
  ["hearth-raumklima", HearthRaumklima, "Hearth Raumklima", "Luft im Raum mit Verlauf, Lüftungsrat und Ansage"],
  ["hearth-astro", HearthAstro, "Hearth Astro", "Sternenhimmel heute und morgen, Mond und Meldungen"],
  ["hearth-blutdruck", HearthBlutdruck, "Hearth Blutdruck", "Messung eintragen, Erinnerung und Verlauf"],
]) {
  if (customElements.get(typ)) continue;
  customElements.define(typ, klasse);
  (window.customCards ??= []).push({ type: typ, name, description: text, preview: true });
}
