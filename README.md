# Hearth

Eine Home-Assistant-Integration für mehr Komfort im Alltag. Du richtest sie pro Person ein und nimmst nur die Module, die du brauchst.

## Module

### Lichtwecker

Vor dem Wecker wird das Licht langsam heller, zur Weckzeit startet Musik und wird nach und nach lauter. Das passiert nur, wenn du zu Hause bist. Machst du die Lichter vorher aus, bleibt auch die Musik still. Geht beim Wecken etwas schief, etwa weil die Musik nicht startet oder eine Lampe nicht angeht, klingelt ein lauter Alarm auf dem Handy, auch bei lautlos (das iPhone braucht dafür die Erlaubnis für kritische Hinweise). Er wiederholt sich fünf Minuten lang, ein Tipp beendet ihn. Fällt Home Assistant selbst aus, kann er nicht kommen. Wenn du willst, bekommst du abends eine Nachricht, falls für morgen früh kein Wecker gestellt ist.

Während des Weckens zeigt das Handy an, wie lange Licht und Musik noch laufen, auf dem iPhone als Live-Aktivität. Ein Tipp darauf öffnet Home Assistant mit einer Frage: Vor der Weckzeit kannst du den Wecker abbrechen, danach ausschalten, nur die Musik weiterlaufen lassen (sie geht dann nicht mehr von selbst aus) oder zehn Minuten schlummern. Beim Schlummern wird es wieder dunkel und langsam hell.

Eigene Wecker legst du direkt in der Lichtwecker-Karte an, einmalig oder für bestimmte Wochentage. Für Schichtdienst trägst du deine Schichten mit Weckzeit ein und eine Folge von Tagen, die sich ab einem Datum wiederholt. An Tagen, die der Schichtplan abdeckt, kommt keine Warnung.

Wenn du willst, nimmt Hearth zusätzlich die Weckzeit aus Garmin Connect oder der Android-App. Es klingelt immer der nächste Wecker, egal woher er kommt. Lichter und Lautsprecher sind ebenfalls optional. Für die Musik nimmt Hearth die Favoriten des Lautsprechers.

### Raumklima

Sagt Bescheid, wenn ein Raum gelüftet werden sollte: per Sprachansage und auf Wunsch mit rotem Lichtsignal. Mit einem Feinstaubsensor bekommst du auch bei hohen PM2,5-Werten eine Nachricht.

Du brauchst einen CO₂-Sensor. Für die Ansage brauchst du außerdem ein Gerät, das Text vorlesen kann, etwa einen Echo. Lege jeden Raum nur bei einer Person an, sonst wird doppelt angesagt.

### Astro

Zeigt als Ampel, ob sich die kommende Nacht zum Sterneschauen oder Fotografieren lohnt, und wann das Zentrum der Milchstraße zu sehen ist. Bei guten Bedingungen oder möglichem Polarlicht kannst du dich benachrichtigen lassen. Wie viel Wolken, Wind und Mond noch in Ordnung sind, legst du selbst fest.

Du brauchst die Integration AstroWeather, für Polarlicht zusätzlich Aurora.

### Blutdruck

Du trägst deine Werte ein und kannst dazu vermerken, ob du zum Beispiel gerade Kaffee getrunken oder Sport gemacht hast. Morgens und abends erinnert Hearth dich auf Wunsch ans Messen. Mit der Integration Garmin Connect landen die Messungen auch in deinem Garmin-Konto.

## Dashboard-Karten

Zu jedem Modul gibt es eine Karte: **Hearth Lichtwecker**, **Hearth Raumklima**, **Hearth Astro** und **Hearth Blutdruck**. Sie zeigt das Wichtigste direkt, ein Tipp klappt die Einstellungen auf. Der Lichtwecker zeigt die nächste Weckzeit groß und die nächsten sieben Tage. Du findest die Karten in der Kartenauswahl, eine Ressource musst du nicht eintragen. Der Verlauf beim Blutdruck braucht Garmin Connect. Die Raumklima-Karte zeigt CO₂ mit Trend, die letzten 24 Stunden mit Werten beim Darüberfahren, wann zuletzt gelüftet wurde und, wenn es etwas zu tun gibt, was Lüften gerade bringt.

In YAML heißen sie `custom:hearth-lichtwecker`, `custom:hearth-raumklima`, `custom:hearth-astro` und `custom:hearth-blutdruck`. Diese Optionen gibt es auch im Karteneditor:

- `person`: wessen Modul die Karte zeigt. Ohne Angabe die angemeldete Person.
- `raum`: welcher Raum, falls du mehrere angelegt hast (nur Raumklima).
- `wetter`: eine Wetter-Entität für den Vergleich mit draußen (nur Raumklima).
- `offen: true`: die Karte startet aufgeklappt (nicht beim Lichtwecker, der zeigt alles direkt).

## Voraussetzungen

- Home Assistant 2026.11 oder neuer
- Für Push-Nachrichten die Home-Assistant-App auf dem Handy

## Installation

1. Im Marketplace (früher HACS) dieses Repository als benutzerdefiniertes Repository der Kategorie „Integration“ hinzufügen und herunterladen.
2. Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach Hearth suchen und eine Person wählen.
4. Beim neuen Eintrag die gewünschten Module hinzufügen.

Am Anfang sind alle Schalter aus. Es passiert also nichts, bis du etwas einschaltest.

## Ausprobieren

Jedes Modul hat einen Knopf **Testlauf**, der alles einmal sofort ausführt, mit Ansagen, Lichtsignal und Nachrichten. Beim Lichtwecker werden Licht und Musik nur getestet, wenn die Schalter dafür an sind. Im Sensor **Testergebnis** steht danach, ob alles geklappt hat.
