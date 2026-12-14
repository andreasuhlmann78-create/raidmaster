# Spieltest AHSentinel 0.65.699 – Liste für den externen Prüfer

Stand 14.12.2026 18:20 · Zusammengestellt vom Supervisor aus den AHS-Berichten 0950 (Schritte 1–15) und 1541 (Schritte 16–35).
Ziel: Alles, was seit der CurseForge-Version 0.65.665 neu ist, im Spiel bestätigen. Ohne bestandenen Spieltest gibt es kein CurseForge-Release.

## A. Vorbereitung (vor dem ersten Schritt)

1. **Sicherung:** Spiel beenden. Den Ordner `WTF/Account/<Konto>/SavedVariables/` kopieren (mindestens `AHSentinel.lua`).
   Einige Schritte (8, 15, 27) zeigen nur an. Schritt 15 ändert Daten, lässt sich aber mit `/ahs salvager zurück` rückgängig machen.
2. **Version:** AHSentinel **0.65.699** aus Discord installieren. Im Spiel `/ahs` – im Fenster muss 0.65.699 stehen.
3. **Figuren:** Am besten ein **Verzauberer** (Schritte 1, 22, 27, 29, 31). Für Schritt 28 eine Figur **unter Stufe 60**.
   Für Schritte 9–10 braucht es einen **zweiten Spieler/Rechner** mit AHSentinel. Für Schritte 5 und 15 das Addon **GSSalvagerMess** (Arcane Salvager).
4. **Gold:** Für die Kauf-Schritte (2, 3, 4, 13, 17, 19) ein **kleines Budget** setzen (z. B. 50s). Es wird echtes Gold ausgegeben.
5. **Vollscan:** Am Anfang einmal im AH einen Vollscan machen. Er wird für die Schritte 24 und 35 und für den Upload am Schluss gebraucht.
6. **Notieren:** Bei jedem Schritt OK oder Fehler ankreuzen. Bei Fehler: was genau stand da, Uhrzeit, Bildschirmfoto.
   **Auf Bildern keine Spielernamen** (Chat/Namensleiste abdecken oder zuschneiden).

## B. Testschritte

Legende: **Wo** = wo im Spiel · **Tun** = was machen · **Erwartet** = was zu sehen sein muss.

### Teil 1 – Zweitprüfung (Versionen 666–680)

| Nr | Wo | Tun | Erwartet | OK | Fehler / Notiz |
|---|---|---|---|---|---|
| 1 | Tooltip eines entzauberbaren Items | Item überfahren | Zeile «Wert rechnet mit: Standard (… < 10)» oder «gemessen ohne Buff (n = …)». Mit Salvager-Messungen zusätzlich eine Zeile «mit Salvager …». «lohnt bis» ändert sich durch den Buff **nicht**. | [ ] | |
| 2 | AH › Einkauf › Entzauber-Schnäppchen | Filter iLvl/Stufe setzen, «Nächstes kaufen» | Es wird genau die **oberste sichtbare** Zeile gekauft. | [ ] | |
| 3 | AH › Entzauber-Schnäppchen + Sniper | Während ein Entzauber-Kauf läuft, etwas anderes kaufen | Der andere Kauf zählt **nicht** als Entzauber-Kauf. | [ ] | |
| 4 | AH › Sniper / Einkaufsliste | Ziel mit Max-Preis setzen | Stapel, deren **Gesamtpreis** über Max × Menge liegt, werden nicht gekauft (auch wenn der gerundete Stückpreis = Max ist). | [ ] | |
| 5 | Chat | `/ahs salvager` (GSSalvagerMess aktiv) | Vorschau je Gruppe, **nichts** ändert sich. | [ ] | |
| 6 | AH › Verkaufen | Stapel einstellen, bei offenem AH wird ein Teil verkauft | Münzton; Zeile «Verkauf gemeldet …» (X grau); danach nur die verkaufte Menge unter «Verkauft», Rest bleibt aktiv. | [ ] | |
| 7 | AH › Verkaufen + Briefkasten | Mehrere Stapel (z. B. 4/3/3) verkaufen, Post abholen | Buchhaltung bestätigt die passenden Stapel; Lager wird nicht doppelt entnommen. | [ ] | |
| 8 | Chat | `/ahs altfaelle` | Liste alter Fälle mit vorher/nachher und Summe; **nichts** wird geändert. | [ ] | |
| 9 | Zwei Spieler | Entzaubern › geteilt beim anderen Spieler ansehen | Gruppen mit über 1000 Entzauberungen kommen beim anderen an. | [ ] | |
| 10 | Zweiter Rechner (Uploader) | Paket vom anderen Rechner einlesen | Meldung «übernommen», Paket danach weg; bei Fehler «neuer Versuch beim nächsten Einloggen». | [ ] | |
| 11 | Buchhaltung (nur falls eine Rechnung ungeklärt ist) | Details öffnen, `/ahs ungeklaert` | Zeile «Ungeklärt: …» orange; Liste + Zuordnen (z. B. `1 1+3`) funktioniert; Gold-Abgleich ohne «nicht gebucht». Sonst: «nicht vorgekommen» notieren. | [ ] | |
| 12 | AH › Markt | Zeile wählen, Aktualisieren, bis sie wegfällt | Detail zeigt danach die erste Zeile. | [ ] | |
| 13 | AH › Sniper | Treffer 2 Min. stehen lassen, dann neu suchen | Nach 2 Min. Zeilen grau «veraltet»; nach neuer Suche grün «kaufbar». | [ ] | |
| 14 | AH › Einkauf | Sehr breite Suche | Ist die Liste vom Server nicht vollständig: orange «Liste unvollständig …»; erneutes Öffnen lädt neu. | [ ] | |
| 15 | Chat | `/ahs salvager übernehmen`, danach Tooltip prüfen, dann `/ahs salvager zurück` | Meldung x/y/z und Gruppen vorher/nachher; Tooltip-Quelle wechselt ab 10 ohne Buff auf «gemessen»; «zurück» stellt her. | [ ] | |

### Teil 2 – Montagsprogramm (Versionen 681–695)

| Nr | Wo | Tun | Erwartet | OK | Fehler / Notiz |
|---|---|---|---|---|---|
| 16 | AH öffnen, Tooltip Entzauber-Item | AH öffnen, sofort Item überfahren | Materialpreise frisch: «Günstigstes Angebot (live vor x s)», jünger als 2 Min. | [ ] | |
| 17 | AH › Entzauber-Schnäppchen | «Nächstes kaufen» | Chat-Zeile mit Gewinn = genau die Zahl in der Spalte «Gewinn». | [ ] | |
| 18 | AH › Entzauber-Schnäppchen | Während die Suche läuft, Kopfzeile ansehen | «Suche läuft … n geholt», danach das Ergebnis. | [ ] | |
| 19 | AH › Sniper | Budget-Rest kleiner als ein Stück | Status «Rest x vom Budget y reicht nicht für ein Stück»; Markt-Kopf «… nachgeprüften Empfehlungen …». | [ ] | |
| 20 | Tooltip | Item mit Gewinn-Zeile überfahren | Hinter dem Betrag «(+n %)». | [ ] | |
| 21 | AHS-Liste | Item, das in den Taschen liegt, überfahren | Bestandszeile **genau einmal**, an der richtigen Stelle. | [ ] | |
| 22 | AH › Markt › Entzaubern | Zeile überfahren | «Sicherheit der Entzauber-Rechnung (Ausbeute und Materialpreise): …». | [ ] | |
| 23 | Taschen | Stapel Entzauber-Material überfahren | Zeile «AH <Betrag> (vor x)» = Stück × aktueller Preis × 0,95; Händlerpreis nur, wenn er höher ist. Bitte einmal nachrechnen. | [ ] | |
| 24 | AH › Entzauber-Schnäppchen | Band überfahren (Vollscan älter als 30 Min.) | «≈ n (Scan vor x)». | [ ] | |
| 25 | AH › Markt | Rechtsklick auf eine Zeile | Menü mit «Als Sniper-Ziel eintragen». Der Rechtsklick kauft **nie** etwas. | [ ] | |
| 26 | Sniper-Formular aus dem Markt | Max-Feld ansehen, dann höher eingeben | Max = «lohnt bis» («Vorschlag = lohnt bis»); höher -> orange Warnung, erst der zweite Klick setzt das Ziel. | [ ] | |
| 27 | Entzaubern (Fenster oder Makro) | Einige Items entzaubern, dann Buchhaltung ansehen, `/ahs fehlbestand de` | **Kein** Chat «… als Fehlbestand ausgebucht»; Material genau einmal im Lager. Zahlen von `/ahs fehlbestand de` abschreiben (ändert nichts). | [ ] | |
| 28 | Farmen (Figur unter 60) | Farmen, dazwischen 5–10 Min. AFK | Leiste läuft weiter, Minuten zählen mit; ab 10 Min. «… k EP/Std» nach Gold/Std. | [ ] | |
| 29 | Buchhaltung › Rendite | Zeile «Lager aus Entzaubern» überfahren | Regel, «gesamt n, davon aus Entzaubern m», ggf. Hinweis auf `/ahs fehlbestand de`. | [ ] | |
| 30 | – | nichts tun | Wird über den Upload geprüft (Messzeile AHLEDGER-API). | – | |

### Teil 3 – Nach der Inventur (Versionen 696–699)

| Nr | Wo | Tun | Erwartet | OK | Fehler / Notiz |
|---|---|---|---|---|---|
| 31 | Tooltip (als Verzauberer) | Eigenes grünes Teil ohne Angebot im AH überfahren | Grün «Entzaubern lohnt: +x (gegen Marktwert nach Gebühr y)» oder rot «Verkaufen bringt x mehr (…)». | [ ] | |
| 32 | Tooltip | Dunkelmond-Karte oder -Deck überfahren | Marktwert auf dem neuen, hohen Stand seit 09.12. (z. B. Bestiendeck weit über 35g). | [ ] | |
| 33 | – | Verkaufs-Post abholen | Wird über den Upload geprüft (Verkaufszeit). | – | |
| 34 | – | Einloggen, 1 Min. warten | Wird über den Upload geprüft (Messzeile HAENDLERPREIS-PRUEF). | – | |
| 35 | AH › Markt | Markt öffnen | Kopfzeile zeigt je Stufenband eine Richtung («Preise fallen/steigen/stabil»), **nicht** «noch zu wenig Daten (0 von 5 Tagen)». | [ ] | |

## C. Am Schluss

1. **Upload:** Nach den Schritten einmal ausloggen (damit gespeichert wird) und den RaidMaster-Uploader laufen lassen. Darin müssen stehen:
   ein Vollscan sowie die Messzeilen FARM-EP, AHLEDGER-API, HAENDLERPREIS-PRUEF und HAENDLERPREIS.
2. **Prüfliste:** Im Spiel `/ahs pruefliste` ausführen und das Ergebnis (x/14) notieren.
3. **Rückmeldung an den Nutzer:** diese Liste mit den Kreuzen und Notizen, die Zahlen aus Schritt 27, die Bilder (ohne Spielernamen) und die Uhrzeit des Uploads.
4. **Ruckeln:** Falls beim Vollscan, beim Öffnen des AH oder im Markt das Spiel spürbar stockt: Uhrzeit und was gerade lief notieren.

| Ergebnis | |
|---|---|
| Schritte OK | ___ von 32 (30, 33, 34 laufen über den Upload) |
| Schritte nicht möglich (mit Grund) | |
| Prüfer, Datum | |
