# Spieltest AHSentinel 0.65.858 – Runde 9 (17.12.2026 abends, Messrunde)

Stand 17.12.2026 19:30 · externer Prüfer · Orgrimmar, Auktionshaus. Seit Runde 8 gibt es **keine neue Version** (0.65.858).
Darum ist das eine **Messrunde**: Sie liefert AHS die Zahlen für H122 (Rasten), H125 (AH-Gebühr), H126 (Einstell-Bestätigung) und holt nach,
was in Runde 8 nicht möglich war. Fehler, die schon bekannt sind (B1/B2 Leer-Text, Hinweis «Menge leer lassen»), nicht nochmals testen.

**Freigabe des Nutzers:** Du machst alle Käufe selbst: kaufen, verkaufen, einstellen, Post, Handel. Herumlaufen (Bank, Briefkasten) erlaubt.
Vorgabe: **nur 1 Sniper-Ziel gleichzeitig**. Kleine Beträge (je Kauf unter 1g, zusammen etwa 10g), Bilder ohne Namen, keine Namen notieren.
**Nicht eintippen:** `/ahs salvager zurück`, `/ahs buchhaltung neu`, Befehle mit `übernehmen`. Nicht auf eine ältere Version wechseln.
**Wichtig für alle Messungen:** jede Handlung mit **Uhrzeit auf die Sekunde** notieren (z. B. Uhr im Spiel oder `/run print(date("%H:%M:%S"))`).

## 0. Vorbereitung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0a | `/ahs` | Version **0.65.858**; kein Lua-Fehler | [ ] | |
| 0b | Gold notieren | – | – | |

## P. Post zuerst (aus Runde 8 offen)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| P1 | Zum Briefkasten, **vor dem Öffnen** Gold notieren | – | – | |
| P2 | Post einzeln abholen: zuerst den **Verkauf Leinenstoff 19c**, Gold danach notieren | Wie viel kam? **18c oder 19c** (H125 – entscheidet, welche Rechnung im Addon stimmt). Bild der Mail vor dem Abholen | [ ] | |
| P3 | Dann die 5 Leinenhosen abholen | Im Chat bzw. Buchhaltung › Verlauf je Abholung eine Zeile (Kauf/Verkauf); Bild, falls etwas fehlt | [ ] | |

## S. Sniper – Rasten zählen (H122)
Ziel: herausfinden, ab welchem Tempo Rasten verloren gehen. **Jede Serie mit neuem Ziel**, Item mit vielen Einzel-Angeboten ≤ Max (z. B. Leinengürtel / Leinenhose, Max 50c).
Vor und nach jeder Serie Gold notieren. Nichts anderes klicken während der Serie.
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| S1 | Ziel Menge 3, **3 Rasten im 2-s-Takt** (Raste – 2 s warten – Raste …) | 3 Käufe (Grundwert) | [ ] | Käufe / Rasten / Uhrzeiten |
| S2 | Ziel Menge 3, **3 Rasten im 1-s-Takt** | 3 Käufe | [ ] | |
| S3 | Ziel Menge 3, **3 Rasten im 0,5-s-Takt** | Zahl der Käufe notieren | [ ] | |
| S4 | Ziel Menge 3, **3 Rasten so schnell wie möglich** | Zahl der Käufe notieren | [ ] | |
| S5 | Bei jeder Serie: kam «Server noch nicht bereit» oder «Reserviert – nochmal Mausrad»? Wie oft? | notieren je Serie | [ ] | |
| S6 | **Warnung Max (A9 aus Runde 8):** Ziel mit Max **über** «lohnt bis», 1. Raste (reserviert), dann **2. Raste** | 2. Raste: Warnung «Max über lohnt bis» statt Kauf – Bild, Uhrzeit | [ ] | |
| S7 | **Treffer-Zähler (A5):** 1 Ware-Ziel, Sniper 3 Min. an, nichts kaufen. Jede Chat-Zeile «Treffer: …» mit Uhrzeit abschreiben; Kopf «Treffer» am Anfang und Ende | Zahl der Chat-Zeilen = Zunahme von «Treffer»? (Runde 8: +15, aus dem Upload nicht nachzählbar) | [ ] | |

## E. Einstellen – kommt eine Bestätigung? (H126, neu)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| E1 | 1× Leinenstoff mit AHS für **deutlich unter Marktwert** einstellen (z. B. 1c, 2 Std.) | Erscheint ein Blizzard-Fenster «Einstellen bestätigen?» oder ein Hinweis? Steht die Auktion **danach wirklich** in Meine Auktionen? Bild | [ ] | |
| E2 | Gleich mit einem **Einzel-Item** (z. B. grünes Teil aus der Tasche) für deutlich unter Marktwert (Gebühr ansehen, nur wenn sie unter 20c ist) | wie E1 | [ ] | |
| E3 | Zum Vergleich: dieselbe Ware normal (Marktwert) einstellen | keine Bestätigung, Auktion erscheint | [ ] | |
| E4 | Taucht eine Auktion **nicht** in Meine Auktionen auf, obwohl AHS «eingestellt» sagte: sofort Bild von Chat und Meine Auktionen | genau notieren (Item, Preis, Uhrzeit) – das ist der Beleg für H126 | [ ] | |

## H. Nur falls möglich
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| H1 | Handel mit einem Mitspieler (etwas gegen Gold) | Buchhaltung › Verlauf: Quelle «Handel», Menge und Gold richtig. Keine Namen | [ ] | |
| H2 | Markt › Entzaubern: Maus über eine Zeile Stufe 61 (falls vorhanden) | Zusatzzeile «mit Salvager: Gewinn … (gemessen n = …)» | [ ] | |

## Z. Abschluss
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| Z1 | Gold notieren, mit 0b, Post, Käufen und Einstellgebühren vergleichen | geht auf den Kupfer auf | [ ] | |
| Z2 | `/reload`, Uploader laufen lassen (OHNE Entwicklermodus) | Daten kommen an (SNIPER-KAUF/-RASTEN, AHS-POST, POST-BLOCKED, SNIPER-TREFFER) | [ ] | |

**Bericht:** berichte/Spieltest/<JJJJ-MM-TT>-<HHMM>-ahsentinel-0.65.858-runde9.txt, je Nr. OK / Fehler + Bild, alle Uhrzeiten.
Dateiname mit der **echten** Zeit aus `TZ=Europe/Zurich date`. Wichtigste Punkte: **P2, S1–S4, E1–E4, Z2.**
