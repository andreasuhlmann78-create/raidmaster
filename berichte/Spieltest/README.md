# Berichte der Spieltest-Sitzung

Die Spieltest-Sitzung sammelt die Ergebnisse der Spieltests im Spiel (externer Prüfer oder Nutzer) und gibt sie über das Repo an den Supervisor.
Sie ändert keinen Code, keine Addons, nichts in `auftraege/`, nichts in `download/` oder `announce/`.

Eine Datei je Testlauf: `berichte/Spieltest/<JJJJ-MM-TT>-<HHMM>-<addon>-<version>-runde<n>.txt`

```
SPIELTEST <ADDON> <VERSION> · Runde <n>
Stand: <Datum Uhrzeit> · Prüfer: extern / Nutzer (KEIN Name) · Liste: <Datei der Liste>
OK: <Schritt-Nummern>
FEHLER: <Nr> – Wortlaut im Spiel / erwartet / Uhrzeit / Bild (beschrieben)
NICHT MÖGLICH: <Nr> – Grund
ZAHLEN: <abgeschriebene Zahlen, z. B. /ahs fehlbestand de>
UPLOAD: <Uhrzeit des Uploads nach dem Test oder "keiner">
AUFFÄLLIG (ausserhalb der Liste): <kurz>
```
