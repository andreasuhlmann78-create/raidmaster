## AHSentinel 0.65.596

**Deutsch**
- Handel mit Spielern: AHSentinel bucht den Handel nicht mehr nach festen 1,5 Sekunden, sondern wartet, bis Gold und Taschen wirklich nachgezogen haben (höchstens 5 Sekunden). Meldet das Spiel einen abgeschlossenen Handel, ohne dass etwas gemessen wurde, wird der Inhalt des Handelsfensters gebucht. Jeder Handel schreibt eine Zeile ins Diagnose-Protokoll (Ereignisse, Gold vorher/nachher, Ware, Ergebnis und Grund), damit die Ursache im Spiel geprüft werden kann.
- Live-Anzeige Farmen: Die Zeile mit der wertvollsten Beute zeigt so viele Items, wie hineinpassen (3, 2 oder 1), statt die Zeile abzuschneiden.

**English**
- Trading with players: AHSentinel no longer books the trade after a fixed 1.5 seconds, but waits until gold and bags have actually updated (at most 5 seconds). If the game reports a completed trade but nothing was measured, the content of the trade window is booked. Every trade writes a line to the diagnostics log (events, gold before/after, items, result and reason) so the cause can be checked in game.
- Farming live display: the line with your most valuable loot shows as many items as fit (3, 2 or 1) instead of cutting the line off.
