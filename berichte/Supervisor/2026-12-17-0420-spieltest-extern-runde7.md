# Spieltest AHSentinel 0.65.844 – Runde 7 (17.12.2026)

Stand 17.12.2026 04:20 · externer Prüfer · Orgrimmar, Auktionshaus. Seit Runde 6 sind 34 Versionen dazugekommen (0.65.811–0.65.844). Der Schwerpunkt liegt auf dem **Sniper**: schnelles Drehen, fremde Preise, Zähler.

**Freigabe des Nutzers:** Du machst alle Käufe selbst: kaufen, verkaufen, einstellen, Post, Handel. Ausnahmsweise darfst du herumlaufen (Bank, Briefkasten). Vorgabe des Nutzers: **vorerst nur 1 Sniper-Ziel gleichzeitig**, ausser in Teil A die Ware-Tests A4/A5 mit mehreren Zielen **ohne Kauf**.
**Bitte:** kleine Beträge (je Kauf möglichst unter 1g, zusammen etwa 10g), Bilder ohne Namen, keine Namen von Mitspielern notieren.
**Nicht eintippen:** `/ahs salvager zurück`, `/ahs buchhaltung neu`, alle Befehle mit `übernehmen`. Nicht auf eine ältere Version zurückwechseln.

## 0. Vorbereitung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0a | Neueste Version aus Discord installieren, `/reload` | `/ahs` zeigt **0.65.844** oder neuer (Version notieren); kein Lua-Fehler | [ ] | |
| 0b | Gold notieren | – | – | |

## A. Sniper – das Wichtigste
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| A1 | **Schnell drehen (H90):** 1 Ziel mit vielen Einzel-Angeboten ≤ Max (z. B. Leinengürtel, Menge 4, Max 50c). **5 Rasten schnell** (~0,3 s) | **4 Käufe**, keine Raste ohne Wirkung ausser nach «Ziel erfüllt». Item/Preis je Kauf, Gold vorher/nachher (muss auf 1c aufgehen) | [ ] | |
| A2 | gleich, neues Ziel (Menge 3), **3 Rasten im 1-s-Takt** | 3 Käufe | [ ] | |
| A3 | neues Ziel (Menge 5–10), Rad **einmal schnell durchdrehen** | ungefähre Zahl der Rasten und Zahl der Käufe notieren; fällt es auf «einer nach dem anderen» zurück: notieren | [ ] | |
| A4 | **Keine fremden Preise (H83):** 3–5 Ware-Ziele (Leinen-, Woll-, Seidenstoff, Kupfererz, Holz), Sniper 5 Min. AN, **nichts kaufen** | kein «Treffer: … für <Preis eines ANDEREN Ziels>» im Chat (früher Wollstoff 24c/30c). Bild, falls doch | [ ] | |
| A5 | **Zähler (H84):** dabei Kopf «Treffer» und «ohne Raste» am Anfang und Ende notieren | «Treffer» steigt je Angebot nur einmal, «ohne Raste» bleibt, solange Ware ≤ Max steht; Chat je Angebot genau einmal (nicht 1s89, 2s44, 1s89 …) | [ ] | |
| A6 | **«Nicht bereit» (H89):** Kommt beim Kauf «Server noch nicht bereit» | Knopf zeigt danach «Server bereit – jetzt drehen» → dann **einmal** drehen. Notieren: Klicks je Kauf (Ziel ≤ 1× «nicht bereit») und ob der Hinweis kam | [ ] | |
| A7 | **Formular (H86/H96):** Ziel A anklicken (z. B. Leinengürtel), dann im Item-Feld ein ANDERES Item wählen (z. B. Leinenstoff). Dann A nochmal wählen und wieder B | immer die gemerkten Werte des **neuen** Items (oder leer), nie die des vorigen. Selbst getippte Menge bleibt. Seltenheit ändern, dann anderes Item: Seltenheit bleibt | [ ] | |
| A8 | **Fokus (H91):** ganz normal ins Formular tippen | öffnet sich ein Spiel-Fenster (PvP, Ruf, Gruppensuche): Uhrzeit und Feld notieren | [ ] | |

## B. Entzaubern im Einkauf (H92, Idee aus dem Excel-Tool des Nutzers)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| B1 | nach einem Vollscan: Einkauf › Entzauber-Schnäppchen **ohne eigene Suche** öffnen | Liste erscheint **sofort** (Zeit grob notieren), dieselben Teile wie Markt › Entzaubern; Kopfzeile «neuester Preis vor … Min. – Kauf prüft live» mit genau **einem** «vor» | [ ] | |
| B2 | einmal «Nächstes kaufen» | lädt zuerst die Angebote, kauft nur nach Preisprüfung – **nie** ohne geladenes Angebot (melden, falls doch) | [ ] | |
| B3 | Maus über eine Zeile einer Stufe mit vielen Salvager-Messungen (z. B. Stufe 61) | Zusatzzeile «mit Salvager: Gewinn … (gemessen n = …)»; Kaufgrenze und «lohnt bis» ändern sich dadurch **nicht**. Bei wenig gemessenen Stufen keine Zeile | [ ] | |

## C. Verkaufen, Auktionen, Tooltips
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| C1 | Maus über Ware mit Einstand in der Tasche (gekauft oder aus Entzaubern, z. B. Seltsamer Staub) | Zeile «Einstand je Stück (dein Lager)» mit Betrag; mit Buchhaltung › Rendite vergleichen | [ ] | |
| C2 | Ware einstellen; Meine Auktionen › Maus auf die **aktive** Auktion | «Gewinn beim Verkauf: … (nach Gebühren und Einstellrisiko) − Einstand …» – Preis, Netto, Einstand notieren, Rechnung muss aufgehen | [ ] | |
| C3 | Meine Auktionen › **Verkauft**, Maus darauf | «(nach Gebühren)» (ohne Einstellrisiko) | [ ] | |
| C4 | Verkaufen › billige Ware (z. B. Seidenstoff) | roter Hinweis «Händler zahlt … – mehr als hier» nur, wenn die Händler-Zahl wirklich grösser ist. Item und beide Zahlen notieren | [ ] | |
| C5 | Verkaufen mit vorgewählten 24 Std. | Hinweis «Einzahlung … statt … – bei Rücklauf verloren»; zeigt er «lohnt sich: +…» oder «24 Std. kostet … lohnt nicht (24 Std. verkauft sich in x von y Fällen)»: Bild, und ob es zu deiner Erfahrung passt | [ ] | |
| C6 | Ware mit 2 Std. einstellen, die schnell verkauft; später Post (Rechnungen) abholen | nichts Besonderes – die Messung läuft im Hintergrund | [ ] | |

## D. Buchhaltung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| D1 | Buchhaltung › Pro Item und Verlauf offen lassen, auch auf Seite 2 ff. blättern, auch direkt nach einem Vollscan | erscheint «Item #…», wird es nach wenigen Sekunden **ohne Klick** zum Namen. Wenn nicht: Seite und ItemID notieren | [ ] | |
| D2 | **nur falls möglich:** ein Handel mit einem Mitspieler (etwas gegen Gold verkaufen und kaufen) | Buchhaltung › Verlauf: je ein Eintrag Quelle «Handel» mit richtiger Menge und Gold; Infozeile «x Buchungen (davon y Handel/von Hand)». **Keine Namen notieren** | [ ] | |

## E. Abschluss
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| E1 | Gold notieren, mit 0b und den Käufen/Verkäufen vergleichen | geht auf | [ ] | |
| E2 | `/reload` (oder Ausloggen), Uploader laufen lassen (OHNE Entwicklermodus) | Daten kommen an (Messzeilen SNIPER-KAUF, SNIPER-TREFFER, SNIPER-FREMD, SNIPER-FOKUS, POST-LAUFZEIT, MW-SPRUNG) | [ ] | |

**Bericht:** wie bisher je Nr. OK / Fehler + Bild. Fehler genau beschreiben (was getan, was erwartet, was kam).
