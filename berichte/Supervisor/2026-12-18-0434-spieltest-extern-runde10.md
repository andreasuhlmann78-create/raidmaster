# Spieltest AHSentinel 0.65.871 – Runde 10 (18.12.2026)

Stand 18.12.2026 04:40 · externer Prüfer · Orgrimmar, Auktionshaus. Seit Runde 9 (0.65.858) sind 13 Versionen dazugekommen (0.65.859–0.65.871), alle vom Supervisor angenommen.
Schwerpunkt: **Sniper beim schnellen Drehen** (Such-Pause, 861) – Ziel: 3 Rasten = 3 Käufe bei jedem Tempo.
Noch NICHT gebaut (nicht testen): Entzauber-Schnäppchen ohne %-Grenze und ohne Budget-Knopf (H106), Rückbuchung der 4 Leinengürtel (H128 c).

**Freigabe des Nutzers:** Du machst alle Käufe selbst: kaufen, verkaufen, einstellen, Post, Handel. Herumlaufen (Bank, Briefkasten) erlaubt.
Vorgabe: **nur 1 Sniper-Ziel gleichzeitig**. Kleine Beträge (je Kauf unter 1g, zusammen etwa 10g), Bilder ohne Namen, keine Namen notieren.
**Nicht eintippen:** `/ahs salvager zurück`, `/ahs buchhaltung neu`, Befehle mit `übernehmen`. Nicht auf eine ältere Version wechseln.
**Jede Handlung mit Uhrzeit auf die Sekunde** (`/run print(date("%H:%M:%S"))`).

## 0. Vorbereitung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0a | Neueste Version aus Discord, `/reload`, `/ahs` | **0.65.871** oder neuer (notieren); kein Lua-Fehler | [ ] | |
| 0b | Gold notieren, Vollscan | Scan läuft durch | [ ] | |
| 0c | optional: `/dump GetCVar("scriptProfile")` | Wert notieren (H127) | [ ] | |

## S. Sniper – Drehen (861, H122) – das Wichtigste
Je Serie **neues Ziel** (Menge 3, Item mit vielen Einzel-Angeboten ≤ Max, z. B. Leinengürtel/Leinenhose, Max 50c). Gold vor/nach jeder Serie.
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| S1 | 3 Rasten im **2-s-Takt** | 3 Käufe | [ ] | Käufe / gefühlte Rasten / Uhrzeiten |
| S2 | 3 Rasten im **1-s-Takt** | 3 Käufe (Runde 9: 2) | [ ] | |
| S3 | 3 Rasten im **0,5-s-Takt** | 3 Käufe (Runde 9: 2) | [ ] | |
| S4 | 3 Rasten **so schnell wie möglich** | 3 Käufe (Runde 9: 0) | [ ] | |
| S5 | Während/nach dem Drehen: bleiben die Angebote ~4 s stehen (keine neue Suche)? Danach sucht er weiter? | ja; fühlen sich die 4 s gut an? (zu kurz/zu lang notieren) | [ ] | |
| S6 | «Server noch nicht bereit» oder «Reserviert – nochmal Mausrad» gesehen? wie oft je Serie | notieren | [ ] | |
| S7 | Mausrad über dem AH-/Addon-Fenster (Liste blättern) mit Sniper an | Suche hält ebenfalls bis 4 s an, Treffer bleibt stehen – stört das? | [ ] | |
| S8 | **Bezahlter Betrag (868):** Ziel mit Max **über** dem günstigsten Angebot (Ware), 1 kaufen | Chat «Gekauft … für <bezahlt>» (= Gold-Änderung), «Ziel erfüllt …» gleicher Betrag; Sniper aus bei «Alle Ziele erfüllt» | [ ] | |
| S9 | **Treffer-Zähler (869):** Ziel mit offenem Treffer (nicht kaufen) entfernen | «Heute: … Treffer» sinkt NICHT; Treffer unter «ohne Raste» (bzw. «verpasst», wenn gedreht) | [ ] | |
| S10 | **Lockangebot (865):** Ware-Ziel, bei dem nur ein Lockangebot (Menge 1) unter Max liegt | grauer Knopf «Nur ein Lockangebot unter deinem Max … – kein Treffer», nichts gekauft. Text bei zu wenig Gold notieren | [ ] | |
| S11 | **«%» im Suchbegriff (870):** Text-Ziel z. B. «50%» o. ä. (falls ein Item so heisst), kaufen | «Ziel erfüllt …» ohne Lua-Fehler; Sniper aus. Kein passendes Item: überspringen | [ ] | |

## B. Entzaubern im Einkauf
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| B1 | **ohne eigene Suche**, nach Vollscan: Kaufen › Entzaubern (862) | Teile wie in Markt › Entzaubern **oder** derselbe Leer-Text wie dort – **nicht** «Erst im Einkauf suchen» | [ ] | |
| B2 | eigene Suche ohne lohnende Teile (863) | «Aus der letzten Suche lohnt sich kein Teil (n geprüft): …», Summe der Ursachen = n | [ ] | |
| B3 | Maus über Zeile Stufe 61 (falls vorhanden) | «mit Salvager: Gewinn … (gemessen n = …)» | [ ] | |

## C. Bank, Einstellen, Post
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| C1 | **Bank (866):** Bank öffnen, 1 Ware in eine **Banktasche** (nicht Hauptfach) legen, `/reload` | **kein** Chat «… als Fehlbestand ausgebucht»; Tooltip zählt die Bank mit | [ ] | |
| C2 | **Einstellen (867):** 1× normal, 1× weit unter Marktwert (Ware, 1c) | Auktion steht in Meine Auktionen; Bestätigungsfrage von Blizzard? (ja/nein) | [ ] | |
| C3 | **Gebühr (864):** etwas für **19c** verkaufen (oder Verkauf aus Runde 9 nehmen) | Meine Auktionen › Verkauft: Gebühr **0c**, erhalten **19c**; Post 19c | [ ] | |
| C4 | Post abholen | je Kauf/Verkauf eine Zeile im Chat bzw. Buchhaltung › Verlauf | [ ] | |
| C5 | **nur falls möglich:** Handel mit Mitspieler | Verlauf: Quelle «Handel», Menge/Gold richtig. Keine Namen | [ ] | |

## Z. Abschluss
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| Z1 | Gold notieren, mit 0b, Käufen, Gebühren, Post vergleichen | geht auf den Kupfer auf | [ ] | |
| Z2 | `/reload`, Uploader (OHNE Entwicklermodus) | Daten kommen an: SNIPER-RASTEN mit «Rad-Ereignisse n» und Such-Pause, SNIPER-CHAT, BANK-ABBILD, POST-BESTAETIGUNG | [ ] | |

**Bericht:** berichte/Spieltest/<JJJJ-MM-TT>-<HHMM>-ahsentinel-0.65.871-runde10.txt (echte Zeit aus `TZ=Europe/Zurich date`), je Nr. OK / Fehler + Bild, alle Uhrzeiten.
Wichtigste Punkte, falls die Zeit knapp ist: **S1–S5, S8, B1, C1, C3, Z2.**
