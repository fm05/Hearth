// node tests/karten_test.mjs
import assert from "node:assert";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const umgebung = { HTMLElement: class {}, customElements: { get: () => true }, window: { addEventListener() {} },
  URL, location: { href: "http://ha/x" }, sessionStorage: { getItem: () => null } };
vm.runInNewContext(readFileSync(new URL("../custom_components/hearth/www/karten.js", import.meta.url), "utf8"), umgebung);
const { zuletzt_gelueftet, co2_trend, absolute_feuchte, wochenplan } = umgebung;
const reihe = (...werte) => werte.map((w, i) => [i * 300000, w]);

assert.equal(zuletzt_gelueftet(reihe(2600, 2650, 1500, 700, 650, 700)), 4 * 300000);
assert.equal(zuletzt_gelueftet(reihe(1300, 1270, 1240, 1200, 1170)), null); // langsames Sinken
const steigt = co2_trend(reihe(1000, 1020, 1040, 1060, 1080, 1100), 5 * 300000, 1100, [1000, 1500]);
assert.deepEqual([steigt.richtung, steigt.ziel, Math.round(steigt.minuten)], ["steigt", 1500, 100]);
assert.equal(co2_trend([], 0, 1100, [1500]), null);
assert.ok(Math.abs(absolute_feuchte(20.6, 47) - 8.4) < 0.05);
// 2026-12-26 ist ein Samstag
const schicht = { an: true, ab: "2026-12-28", schichten: [{ name: "Früh", zeit: "04:30" }], rhythmus: [0, null] };
const eigene = [{ zeit: "07:00", tage: ["mon"], an: true }, { zeit: "06:00", tage: [], an: true, am: "2026-12-30" }];
const plan = wochenplan("2026-12-26", "12:00", eigene, schicht, [{ datum: "2026-12-27", zeit: "09:00" }]);
assert.equal(plan.map((t) => t.zeit ?? (t.frei ? "frei" : "-")).join(" "), "09:00 04:30 frei 04:30 frei 04:30 frei");
assert.equal(plan[0].datum, "2026-12-27"); // heute klingelt nichts mehr
assert.equal(plan[3].quelle, "schicht"); // 30.12.: Schicht 04:30 vor eigenem 06:00
assert.equal(wochenplan("2026-12-26", "05:00", [{ zeit: "07:00", tage: ["sat"], an: true }], null, [])[0].datum, "2026-12-26");
console.log("ok");
