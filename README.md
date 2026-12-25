# Hearth

Eine Home-Assistant-Integration für mehr Komfort im Alltag.

Jede Person ist ein eigener Eintrag mit eigenen Modulen, Handys und Grenzwerten:

| Modul | Was es macht |
|---|---|
| Lichtwecker | Sonnenaufgang vor dem Wecker, Musik zur Weckzeit, Warnung bei fehlendem Wecker |
| Raumklima | Sagt an, ob gelüftet werden soll, Lichtsignal, Feinstaub-Warnung |
| Astro | Ampel für die Nacht, Milchstraßen-Zentrum, Polarlicht-Meldung (braucht AstroWeather, optional Aurora) |
| Blutdruck | Eingabe mit Umständen, Übertragung an Garmin Connect, Erinnerungen |

## Installieren

1. Im Marketplace (früher HACS) dieses Repository als benutzerdefiniertes Repository der Kategorie „Integration“ hinzufügen, herunterladen und Home Assistant neu starten.
2. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Hearth** und die Person wählen.
3. Beim Eintrag die gewünschten Module hinzufügen.

Beim Wecken zeigt das Handy die Restzeit von Licht und Musik an, auf dem iPhone als Live-Aktivität. Antippen öffnet Home Assistant und schaltet aus: beim Sonnenaufgang Wecker und Lampen, danach nur die Musik.

Einen Raum nur bei einer Person anlegen, sonst wird doppelt angesagt.

Nach der Einrichtung sind alle Schalter aus, es passiert also nichts, bis du sie einschaltest.

## Testen

Jedes Modul hat einen Knopf **Testlauf**. Er führt sofort alles aus, auch wenn die Schalter aus sind: Ansage, Lichtsignal und Nachrichten. Nur der Lichtwecker testet Licht und Musik so, wie sie eingeschaltet sind. Test-Nachrichten beginnen mit „Test:“. Der Sensor **Testergebnis** zeigt danach „In Ordnung“ oder was nicht geklappt hat. Beim Blutdruck wird keine Messung gespeichert.

Alle Werte werden nur in deinem Home Assistant gespeichert. In diesem Repository liegt nur Code.

## Entwickeln

```
pip install pytest-homeassistant-custom-component
pytest
```
