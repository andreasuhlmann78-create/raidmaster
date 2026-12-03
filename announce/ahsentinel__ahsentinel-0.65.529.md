## AHSentinel 0.65.529

**Deutsch**
- Nur Entwicklermodus (Selbstkontrolle / Testroutine): Die Speicherprüfung des Vollscans vergleicht jetzt nur noch Scans derselben Spielsitzung. Der erste Vollscan nach dem Laden baut einmalig Daten auf und gilt nicht mehr als Leck; verglichen wird ab dem 2. Vollscan der Sitzung. Das Ergebnis des Testschritts zeigt jetzt, wann gemessen wurde. Im normalen Spiel ändert sich nichts.

**English**
- Developer mode only (self-check / test routine): the memory check of the full scan now only compares scans of the same game session. The first full scan after loading builds up data once and is no longer reported as a leak; the comparison starts with the 2nd full scan of the session. The result of the test step now shows when it was measured. Nothing changes for normal play.
