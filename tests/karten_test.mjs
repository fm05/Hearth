// node tests/karten_test.mjs
import assert from "node:assert";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const umgebung = { HTMLElement: class {}, customElements: { get: () => true }, window: {} };
vm.runInNewContext(readFileSync(new URL("../custom_components/hearth/www/karten.js", import.meta.url), "utf8"), umgebung);
const { zuletzt_gelueftet, co2_trend, absolute_feuchte } = umgebung;
const reihe = (...werte) => werte.map((w, i) => [i * 300000, w]);

assert.equal(zuletzt_gelueftet(reihe(2600, 2650, 1500, 700, 650, 700)), 4 * 300000);
assert.equal(zuletzt_gelueftet(reihe(1300, 1270, 1240, 1200, 1170)), null); // langsames Sinken
const steigt = co2_trend(reihe(1000, 1020, 1040, 1060, 1080, 1100), 5 * 300000, 1100, [1000, 1500]);
assert.deepEqual([steigt.richtung, steigt.ziel, Math.round(steigt.minuten)], ["steigt", 1500, 100]);
assert.equal(co2_trend([], 0, 1100, [1500]), null);
assert.ok(Math.abs(absolute_feuchte(20.6, 47) - 8.4) < 0.05);
console.log("ok");
