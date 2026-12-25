/* Hearth: Karten für Lichtwecker und Blutdruck. Man wählt nur die Person. */

const STIL = `
  :host { display: block; }
  ha-card { container-type: inline-size; overflow: hidden; }
  .karte { padding: 20px; display: grid; gap: 24px; color: var(--primary-text-color);
    --linie: color-mix(in srgb, var(--primary-text-color) 14%, transparent);
    --flaeche: color-mix(in srgb, var(--primary-text-color) 7%, transparent);
    --ton: var(--primary-color); font-variant-numeric: tabular-nums; }
  .wecker { --ton: #f2a33a; }
  .blutdruck { --ton: #e8616d; }
  .leise { color: var(--secondary-text-color); font-size: 14px; line-height: 1.4; }
  [hidden] { display: none !important; }
  .gross { font-size: 44px; line-height: 1; font-weight: 500; letter-spacing: -0.02em; }
  .kopf { display: flex; justify-content: space-between; align-items: end; gap: 12px; }
  .kopf > div { display: grid; gap: 6px; min-width: 0; }
  section { display: grid; gap: 14px; }
  section + section { border-top: 1px solid var(--linie); padding-top: 20px; }
  .titel { display: flex; align-items: center; gap: 12px; min-height: 44px; }
  .titel ha-icon { color: var(--ton); }
  .titel .text { flex: 1; min-width: 0; }
  .titel b { display: block; font-size: 16px; font-weight: 600; }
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
  select, input[type="time"] { width: 100%; box-sizing: border-box; min-height: 44px; padding: 0 12px;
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
  .laeuft { display: flex; align-items: center; justify-content: space-between; gap: 12px;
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
  .meldung { min-height: 20px; font-size: 14px; text-align: center; }
  .fehler { color: var(--error-color, #db4437); }
  @container (max-width: 330px) { .zeile { grid-template-columns: 1fr; gap: 4px; }
    .wert input { font-size: 28px; } }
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

const setzen = (el, text) => {
  if (el.textContent !== text) el.textContent = text;
};

class HearthKarte extends HTMLElement {
  static getConfigForm() {
    return {
      schema: [{ name: "person", selector: { entity: { filter: { domain: "person" } } } }],
      computeLabel: () => "Person",
      computeHelper: () => "Leer: die Person, die gerade angemeldet ist",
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
  }

  setConfig(config) {
    this._config = config;
    this._modul = null;
    if (this._hass) this._laden();
  }

  getCardSize() {
    return 10;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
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
    if (this._verlauf) this._verlauf.hass = hass;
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
    const passend = module.filter((m) => m.typ === this.constructor.typ);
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
    this._ids = Object.values(this._modul.entitaeten);
    this._anzeigen = [];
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
      h("div", { className: "rest" }, ...inhalt),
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
    if (tag(datum) === tag(jetzt)) return "Heute";
    if (tag(datum) === tag(new Date(jetzt.getTime() + 864e5))) return "Morgen";
    if (tag(datum) === tag(new Date(jetzt.getTime() - 864e5))) return "Gestern";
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
    const karte = h("div", { className: "karte wecker" });
    karte.append(this._kopf(), this._einstellungen());
    return karte;
  }

  _weckzeit() {
    const zeit = new Date(this._state("sensor.weckzeit")?.state);
    return Number.isNaN(zeit.getTime()) ? null : zeit;
  }

  _kopf() {
    const zeit = h("div", { className: "gross" });
    const wann = h("div", { className: "leise" });
    const licht = h("i", { className: "licht" });
    const musik = h("i", { className: "musik" });
    const marken = h("div", { className: "marken" });
    const bahn = h("div", { className: "bahn" }, h("div", { className: "balken" }, licht, musik), marken);
    const laeuft = h(
      "div",
      { className: "laeuft", role: "status" },
      h("span", {}, "Der Wecker läuft gerade"),
      h("button", { onclick: () => this._druecken("button.stopp").catch(() => {}) }, "Ausschalten"),
    );
    this._anzeigen.push(() => {
      laeuft.hidden = this._state("binary_sensor.laeuft")?.state !== "on";
      const weckzeit = this._weckzeit();
      setzen(zeit, weckzeit ? this._uhr(weckzeit) : "Kein Wecker");
      if (!weckzeit) {
        setzen(wann, "Stell einen auf deiner Uhr oder deinem Handy.");
        bahn.hidden = true;
        return;
      }
      const minuten = Math.max(0, Math.round((weckzeit - Date.now()) / 6e4));
      const [std, min] = [Math.floor(minuten / 60), minuten % 60];
      const rest = std >= 48 ? "" : `, in ${std ? `${std} Std. ` : ""}${min} Min.`;
      setzen(wann, this._tag(weckzeit) + rest);

      const vorlauf = this._ist_an("switch.licht") ? Number(this._wert("number.vorlauf")) : 0;
      const mitMusik = this._modul.musik && this._ist_an("switch.musik");
      const dauer = mitMusik ? Number(this._wert("number.musik_dauer")) : 0;
      bahn.hidden = !vorlauf && !mitMusik;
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
    return h("div", { style: "display:grid;gap:18px" },
      h("div", { className: "kopf" }, h("div", {}, zeit, wann)), bahn, laeuft);
  }

  _einstellungen() {
    const teile = [
      this._abschnitt(
        "mdi:weather-sunset-up",
        "Licht",
        "switch.licht",
        (an) => (an ? "wird langsam heller" : "aus"),
        this._stufen("number.vorlauf", "Beginnt", (n) => `${n} Min. vorher`),
        this._regler("number.helligkeit", "Helligkeit"),
      ),
    ];
    if (this._modul.musik) {
      teile.push(
        this._abschnitt(
          "mdi:music",
          "Musik",
          "switch.musik",
          (an) => (an ? "ab der Weckzeit" : "aus"),
          this._zeile("Playlist", this._quelle()),
          this._regler("number.lautstaerke", "Lautstärke"),
          this._stufen("number.musik_dauer", "Spielt", (n) => (n ? `${n} Min.` : "ohne Ende")),
        ),
      );
    }
    teile.push(
      this._abschnitt(
        "mdi:bell-alert-outline",
        "Warnung ohne Wecker",
        "switch.warnung",
        (an) => (an ? `${tageText(this._modul.warntage)}, wenn für morgen keiner gestellt ist` : "aus"),
        this._zeile("Um", this._uhrzeit("time.warnzeit", "Uhrzeit der Warnung")),
      ),
    );
    return h("div", { style: "display:grid;gap:20px" }, ...teile);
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
    return h(
      "div",
      { className: "karte blutdruck" },
      this._kopf(),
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
      ...this._diagramm(),
    );
  }

  /** Neueste Messung, egal ob hier oder direkt bei Garmin eingetragen. */
  _letzte() {
    const hier = this._state("sensor.letzte");
    const { systolisch, diastolisch, puls } = this._modul.verlauf;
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

  _kopf() {
    const wert = h("div", { className: "gross" });
    const wann = h("div", { className: "leise" });
    const puls = h("div", { className: "leise" });
    this._anzeigen.push(() => {
      const letzte = this._letzte();
      setzen(wert, letzte ? letzte.wert : "–");
      setzen(wann, letzte ? `${this._tag(letzte.zeit)}, ${this._uhr(letzte.zeit)}` : "Noch keine Messung");
      setzen(puls, letzte?.puls ? `Puls ${letzte.puls}` : "");
    });
    return h("div", { className: "kopf" }, h("div", {}, wert, wann), puls);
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
  _diagramm() {
    const { systolisch, diastolisch, puls } = this._modul.verlauf;
    if (!systolisch || !window.loadCardHelpers) return [];
    const platz = h("section", {}, h("div", { className: "titel" },
      h("ha-icon", { icon: "mdi:chart-line" }), h("b", {}, "Letzte 30 Tage")));
    const namen = { [systolisch]: "Systolisch", [diastolisch]: "Diastolisch", [puls]: "Puls" };
    window.loadCardHelpers().then((helfer) => {
      this._verlauf = helfer.createCardElement({
        type: "statistics-graph",
        chart_type: "line",
        days_to_show: 30,
        period: "day",
        stat_types: ["mean"],
        entities: Object.entries(namen)
          .filter(([entity]) => entity !== "undefined")
          .map(([entity, name]) => ({ entity, name })),
      });
      this._verlauf.style.cssText =
        "--ha-card-background:none;--ha-card-border-width:0;--ha-card-box-shadow:none;margin:0 -16px -16px";
      this._verlauf.hass = this._hass;
      platz.append(this._verlauf);
    });
    return [platz];
  }
}

for (const [typ, klasse, name, text] of [
  ["hearth-lichtwecker", HearthLichtwecker, "Hearth Lichtwecker", "Nächster Wecker, Licht, Musik und Warnung"],
  ["hearth-blutdruck", HearthBlutdruck, "Hearth Blutdruck", "Messung eintragen, Erinnerung und Verlauf"],
]) {
  if (customElements.get(typ)) continue;
  customElements.define(typ, klasse);
  (window.customCards ??= []).push({ type: typ, name, description: text, preview: false });
}
