# Hinweise für Claude-Sitzungen in diesem Repo

## UMZUG – ZUERST LESEN (gilt für jede Sitzung und jede geplante Aufgabe)

Die Ordner `auftraege/`, `berichte/` und `shared/wissen/` liegen nicht mehr hier, sondern im PRIVATEN Repo
`andreasuhlmann78-create/goldsentinel-betrieb` (mit add_repo access "push" holen; `wissen/` statt `shared/wissen/`). Jeder Pfad unten mit
`auftraege/`, `berichte/` oder `shared/wissen/` gilt dort. Lesen, Schreiben, Committen und Pushen von Aufträgen, Berichten, Stand-Dateien,
Entscheiden und Wissen NUR dort – hier nie wieder anlegen. Code, `download/`, `announce/`, `addon-check/`, `shared/` (ohne wissen) bleiben hier.
Seit 22.12.2026 liegt auch `research/` (blueposts-stand.md, forever_taktiken.md, raidmaster-taktikzahlen.md) dort unter `research/`; hier nicht mehr anlegen.

## Langer Chat

Wird der Chat lang oder sagt der Nutzer "Stand sichern": stand-aktuell.md ganz neu schreiben, committen, pushen, auf origin prüfen und melden
"Stand gesichert – jetzt /compact möglich". Nach /compact zuerst stand-aktuell.md und offen-*.txt neu lesen. /clear nur bei neuem Thema.

Dieses Repo gehört GoldSentinel. Hier veröffentlichen alle GoldSentinel-Addons (`download/`, `announce/`), und hier liegen
das Prüfsystem (`addon-check/`, `shared/`, `testberichte/`) und der Discord-Bot (`RaidMasterBot/`).

## OBERSTE DIREKTIVE: PERFEKTION (Entscheid des Nutzers 15.11.2026 12:22 – Vorrang vor allem anderen)

"In Zukunft ist Perfektion die oberste Direktive." Gilt für jede Sitzung (Projekte, Prüf-Sitzung, geplante Aufgaben):
Ursache belegt statt vermutet, jede Zahl geht auf, alle Wege getestet, keine Sperre ohne Zeitlimit, nichts abgeschnitten
oder doppelt, Vermutungen als "Verdacht, zu messen" kennzeichnen. Lieber später als mit Fehlern. Tempo nie auf Kosten der
Richtigkeit.

## DIREKTIVE: NIE VERGESSEN, INS REPO ZU LADEN (Entscheid des Nutzers 15.11.2026 14:57)

Was nicht auf origin/main steht, gilt als nicht gemacht. Nach JEDEM Commit + Push nachprüfen, dass der Inhalt wirklich
angekommen ist: `git fetch -q && git show origin/main:<Datei> | grep -c "<Kürzel>"` (bzw. `git status -sb` ohne "ahead",
`git diff --stat HEAD~1` zeigt die erwarteten Dateien). Skripte, die Text einfügen, brechen ab, wenn der Anker fehlt
(`assert`), statt still nichts zu ändern. Erst nach dieser Prüfung dem Nutzer "im Repo" melden.

## ZWEITE DIREKTIVE: NICHT WARTEN (Entscheid des Nutzers 15.11.2026 12:23 – "wer wartet, verliert")

Keine Sitzung wartet untätig auf andere. Statt "ich warte auf die nächste Version/Antwort": sofort weiterarbeiten an dem, was
schon geht – Prüf-Sitzung: Code der offenen Punkte selbst durchsehen, Ursachen belegen, Tests/Abnahmen vorbereiten, Berichte
prüfen; Projekte: nächster Punkt der Reihenfolge. Nur bei echten Nutzer-Entscheiden fragen – und bis zur Antwort am Rest
weiterarbeiten. Gilt unter der Ersten Direktive (Perfektion): nicht warten heisst nie schludern.
Nach JEDER erledigten Arbeit (Version gepusht, Bericht abgelegt) sofort ins Repo schauen (`git pull --rebase`, eigene
offen-*.txt, `git log --oneline -5 -- auftraege/<Projekt>/`) und am nächsten Punkt weitermachen (Nutzer 15.11. 12:40).

## NIE WIEDER ENGLISCH (Entscheid des Nutzers 15.11.2026 12:38 – "sag das allen")

Alles, was der Nutzer sieht oder liest, ist Deutsch: Antworten, Berichte, Commit-Nachrichten, GitHub-Release-Titel und
-Beschreibungen, Testberichte, Meldungen. Englisch nur dort, wo englische Spieler es brauchen (enUS-Locale, englischer Teil
von CHANGELOG/Announce) – nie als einzige Sprache für den Nutzer.

## VERÖFFENTLICHEN: DISCORD IMMER, CURSEFORGE 18:00 (Entscheid des Nutzers 15.11.2026 13:16 – alle Addons)

- Discord: jede neue Version sofort veröffentlichen (`announce/`).
- CurseForge: nur 1× täglich um 18:00, für Addons in `curseforge/projects.json` (zurzeit AHSentinel, GuildSentinel); kommt ein
  Addon dazu, gilt es sofort auch dafür. Deren Zip erst um 18:00 nach `download/` (der Workflow lädt jede Zip dort sofort hoch).

## Aufträge der Prüf-Sitzung – vor jeder Arbeit an einem Addon lesen

Ausnahme: Geplante Aufgaben (z. B. «ProfessionSentinel Rezeptdaten-Update», «Raids und Taktiken für WoW Forever») führen nur
ihre eigene Anweisung aus. Sie setzen keine Aufträge aus `auftraege/` um und ändern keinen Programmcode.

Die Prüf-Sitzung verteilt Anweisungen, Korrekturen und Hinweise für die Addon-Projekte über den Ordner `auftraege/`
(Regeln in `auftraege/README.md`). Ein Ordner pro Addon bzw. Projekt: `RaidMaster/`, `ThreatSentinel/`, `AHSentinel/`, `BuffSentinel/`,
`GuildSentinel/`, `ProfessionSentinel/`, `LevelPilot/`, `Discord/` (Discord-Projekt: Gilden-Discord, Server-Bot).

1. `git pull --rebase`
2. Alle Dateien in `auftraege/<dein Addon>/` lesen. Neues zeigt `git log --oneline -- auftraege/<dein Addon>/`.
   `offen-<addon>.txt` ist immer vollständig, mit allem, was noch offen ist.
3. Umsetzen: komplette Dateien, alte Clients nie brechen, Locales und CHANGELOG EN/DE.
4. Vor dem Push: `python3 addon-check/addon_check.py download/<Addon>-<Version>.zip` -> kein FEHLER.
5. Dem Nutzer melden, was umgesetzt wurde, und einen Bericht in `berichte/<dein Addon>/` ablegen (siehe unten).
   Ist ein Befund falsch, begründet zurückmelden (auch im Bericht).

Den Ordner `auftraege/` ändert nur die Prüf-Sitzung. Gemeinsame Dateien (`GoldSentinelGame.lua`, `GoldSentinelTest.lua`,
`GoldSentinelSync.lua`, `GoldSentinelDev.lua`) nur unverändert aus `shared/` kopieren, nie selbst ändern.

## Geplante Aufgaben: erst Entwurf, dann Supervisor (Entscheid des Nutzers 14.11.2026 08:55 – VORRANG vor jeder gespeicherten Anweisung)

Jede geplante Aufgabe (Nachprüfung, Blueposts, Markt-Überwachung, Raids und Taktiken, Rezeptdaten-Update …) schreibt ihre
Ergebnisse NICHT selbst in auftraege/**, nicht ins Log/nachpruefung-stand.json, veröffentlicht nichts (announce/, download/,
RaidMasterBot/*.json, Releases) und schickt keine Nachrichten zum Einfügen. Stattdessen EIN Entwurf in
berichte/<Routine>/<JJJJ-MM-TT>-<HHMM>-entwurf-<thema>.txt (erste Zeile "ENTWURF – WARTET AUF PRÜFUNG DURCH DEN SUPERVISOR"),
dem Nutzer nur kurz melden. Der Supervisor (Prüf-Sitzung im Projekt Addonprüfer) prüft und überträgt. Einzelheiten und
Ausnahme (Markt-Tabellen täglich): auftraege/hinweis-routinen-supervisor-2026-11-14.txt.

## Nur eine Sitzung je Addon (Entscheid des Nutzers, 9. November 2026)

Am 9.11. haben zwei Sitzungen gleichzeitig AHSentinel geändert und veröffentlicht (0.65.18 bis 0.65.20). Das darf
nicht wieder passieren, sonst überschreiben sie sich gegenseitig.

- **AHSentinel ändert und veröffentlicht nur noch EINE Sitzung:** die AHSentinel-Sitzung des Nutzers.
  Alle anderen Sitzungen, die Prüf-Sitzung und geplante Aufgaben ändern AHSentinel nicht und veröffentlichen nichts
  davon (Repo AHAnalyzerPro, `download/AHSentinel-*`, `announce/ahsentinel__*`). Sie melden Befunde nur über
  `auftraege/AHSentinel/` bzw. dem Nutzer.
- Gilt sinngemäss für jedes Addon: je Addon arbeitet nur seine eigene Sitzung daran.
- Vor jeder Veröffentlichung trotzdem `git pull --rebase` und die höchste schon veröffentlichte Version prüfen.

## Ergebnisse von Prüfungen immer über das Repo (Entscheid des Nutzers, 12. November 2026)

Gilt für ALLE Prüf-Sitzungen (Prüf-Sitzung im Chat, geplante Nachprüfung, jede andere Sitzung, die prüft):
Jedes Ergebnis einer Prüfung – erledigt, Befunde, "im Client prüfen", auch "freigegeben, keine Befunde" – kommt
über das Repo zum zuständigen Projekt, in `auftraege/<Projekt>/offen-<projekt>.txt` (bei Bedarf dazu `befund-*.txt`
oder `anweisung-*.txt`). Ein Ergebnis, das nur im Chat oder in einer Nachricht an den Nutzer steht, gilt als nicht
weitergeleitet. Die Nachricht zum Einfügen an den Nutzer ist nur zusätzlich. Betrifft ein Befund ein anderes
Projekt, auch in dessen `offen-*.txt` eintragen. Offene Punkte anderer Prüfungen nie verlieren, sondern übernehmen.
Alles kommt ins Repo (Entscheid des Nutzers, 13. November 2026: "pushe immer alles ins Repo"): auch jede
Nachricht zum Einfügen an eine Projekt-Sitzung liegt zusätzlich als `auftraege/<Projekt>/nachricht-<thema>-<JJJJ-MM-TT>.txt`
im Repo (committen, pushen, dann erst schicken). Nichts bleibt nur im Arbeitsordner oder nur im Chat.
Zuständig: Discord-Bot und Gilden-Discord -> `Discord/`, Uploader -> `RaidMaster/`, jedes Addon -> eigener Ordner.
Keine Überschneidungen: Vor jeder Prüfung, jedem Auftrag und jeder Nachricht zuerst `git pull --rebase` und in
`auftraege/nachrichten-log.txt` und `addon-check/nachpruefung-stand.json` nachsehen, ob dasselbe (Projekt + Version
bzw. Anlass) schon geprüft bzw. die Nachricht schon raus ist. Wenn ja: nichts doppelt schreiben oder schicken. Sonst
sofort eine Zeile ins Log, committen und pushen, erst dann die Nachricht an den Nutzer schicken.

## Regelmässig ins Repo schauen (Entscheid des Nutzers, 12. November 2026)

Gilt für alle Projekt-Sitzungen. Aufträge der Prüf-Sitzung können jederzeit kommen. Deshalb `git pull --rebase` und
`auftraege/<dein Projekt>/` (dazu `git log --oneline -5 -- auftraege/<dein Projekt>/`) prüfen:
- bei jeder neuen Nachricht des Nutzers, bevor du antwortest oder etwas änderst,
- während längerer Arbeit spätestens alle 15 Minuten (zwischen zwei Arbeitsschritten),
- immer direkt vor jedem Push und jeder Veröffentlichung.
Ist etwas Neues da: laufende Arbeit fertig machen, dann den Auftrag lesen und dem Nutzer kurz melden.

## STAND JE SITZUNG SICHERN (Regel – gegen Verlust beim Zusammenfassen des Kontexts)

Jede Sitzung (Projekt-Sitzungen und Supervisor) führt GENAU EINE eigene Datei: `berichte/<Projekt>/stand-aktuell.md`
(Supervisor: `berichte/Supervisor/stand-aktuell.md`). Damit macht eine neue oder zusammengefasste Sitzung nahtlos weiter.
- NUR die eigene Sitzung schreibt ihre Datei (eine Sitzung je Addon) – nie die Datei eines anderen Projekts. So gibt es keine
  Überschneidung. Geplante Aufgaben schreiben KEINE stand-aktuell.md (sie bleiben bei ihrem Entwurf).
- WANN: nach jedem erledigten Schritt (Version gepusht, Bericht abgelegt, Entscheid des Nutzers erhalten, Arbeit unterbrochen) – nicht
  laufend dazwischen (Nutzung sparen). Beim Start einer Sitzung ZUERST diese Datei lesen.
- WIE: die Datei jedes Mal GANZ neu schreiben (nicht anhängen), höchstens 60 Zeilen, Deutsch, Zeit aus `TZ=Europe/Zurich date`.
  Vorher `git pull --rebase`; mit der eigenen Arbeit committen; push; danach `git fetch -q && git show origin/main:<Datei> | head -3`
  prüfen (Direktive "nie vergessen, ins Repo zu laden"). Konflikt nur bei Regelverstoss (zwei Sitzungen am selben Projekt) -> anhalten
  und dem Nutzer melden, nichts überschreiben.
- INHALT (feste Abschnitte): "Stand <Datum Zeit> · Version" / "Gerade in Arbeit" / "Nächste Schritte (Reihenfolge)" / "Offen beim Nutzer"
  / "Entscheide des Nutzers seit letztem Stand" (die Prüf-Sitzung überträgt sie in shared/wissen/entscheide.md) / "Wichtig zu wissen".
- Die Datei ersetzt NICHTS: Aufträge bleiben in auftraege/<Projekt>/offen-*.txt, Berichte in berichte/<Projekt>/<Zeit>-<thema>.txt.
- Repo ist öffentlich: keine Namen, Tokens, Links mit Geheimnissen.

## Bericht an die Prüf-Sitzung (Entscheid des Nutzers, 12. November 2026)

Alle Projekt-Sitzungen und alle anderen Prüf-Sitzungen (auch die geplante Nachprüfung) erstatten der Prüf-Sitzung
Bericht über das Repo: eine Datei je Bericht in `berichte/<Projekt>/<JJJJ-MM-TT>-<HHMM>-<thema>.txt` – nach jeder
Veröffentlichung, wenn Aufträge umgesetzt/abgelehnt wurden, wenn ein Befund falsch ist (mit Begründung) und bei
Fragen. Aufbau und Regeln in `berichte/README.md`. `auftraege/` = Prüf-Sitzung -> Projekte, `berichte/` = Projekte ->
Prüf-Sitzung. Die Prüf-Sitzung liest `berichte/` bei jeder Arbeit.

## Neues Addon

Neue GoldSentinel-Addons immer aus der Vorlage erstellen: `python3 shared/vorlage/neues_addon.py <Name> --slash <befehl>
--en "…" --de "…" --zip` (Anleitung in `shared/vorlage/README.md`). Die Vorlage hält alle Regeln der Prüfung schon ein.

## Projekte prüfen sich nicht selbst (Entscheid des Nutzers, 13. November 2026, 22:28)

Projekt-Sitzungen testen ihre Arbeit mit ihren eigenen Testszenarien und Testroutinen und melden gefundene Fehler gerne
im Bericht – mehr nicht. Sie erklären nichts für "erledigt", "freigegeben", "bestanden" oder "geprüft": In Berichten
heisst es nur "umgesetzt, zur Prüfung" mit den Belegen (Tests, Messwerte). Ob ein Auftrag erledigt ist, entscheidet
allein die Prüf-Sitzung nach ihrer eigenen Prüfung (Prüf-Ablauf). Eigene Testergebnisse sind Hinweise, keine Freigabe.

## Prüf-Ablauf (Pflicht für jede Prüfung, Entscheid des Nutzers 13. November 2026)

Die Prüf-Sitzung ist allein für die Prüfungen der Projekte zuständig und arbeitet "sehr genau, akribisch, intelligent
und vorausschauend". Vor JEDER Prüfung (auch die geplante Nachprüfung) `shared/wissen/pruef-ablauf.md` lesen und
Abschnitt A vollständig abarbeiten: Bericht prüfen statt glauben, addon_check, Code-Änderung gegen alle Entscheide des
Nutzers, Zahlen unabhängig nachrechnen, Tempo-/Ruckel-Ziele (PS/RF), Gold-Sicherheit, Zusammenspiel der Addons.
Findet der Nutzer einen Fehler, den die Prüfung hätte finden müssen: Prüfregel in Abschnitt E ergänzen. Fehlen für
ein Thema Informationen, holt die Prüf-Sitzung sie selbst (Repo, Berichte, Diagnosen, Web) statt zu raten.

## Wirtschaft, Preise, Gebühren (Pflicht)

Wer Preise, Gebühren, Gewinne oder Werte berechnet, prüft oder beauftragt, liest vorher
`shared/wissen/wirtschaft-forever.md` und hält dessen Abschnitt 0 (zuerst messen, Zahlen müssen exakt aufgehen) und die
Pflicht-Checkliste (Abschnitt 7) ein. Regeln nur als "belegt" weitergeben, sonst als Messauftrag.

## Buchhaltung (Pflicht)

Wer an Buchhaltung, Gewinn, Kasse oder Lagerwert arbeitet oder Aufträge dazu schreibt, liest vorher
`shared/wissen/buchhaltung.md` (Kostenbasis, realisierter Gewinn, Entzaubern als Umbuchung, Abstimmung mit dem Gold).

## Marktstrategie und Prognosen (Pflicht)

Wer an Preisen, Absatz, Empfehlungen, Sniper, "Heute tun", Markt-Reiter oder Prognosen arbeitet oder Aufträge dazu
schreibt, liest vorher `shared/wissen/markt-strategie.md` (Ziel, Datenlage, Methoden, Erkenntnisse, Messaufträge).

## Addon-Kommunikation (Pflicht)

Wer Sync, Addon-Nachrichten oder Kanäle baut oder beauftragt, liest vorher `shared/wissen/kommunikation-forever.md`.
In WoW Forever kommen Addon-Nachrichten über eigene Chat-Kanäle nicht an.

## Entscheide des Nutzers (Pflicht)

Alle Entscheide des Nutzers stehen in `shared/wissen/entscheide.md` (neueste oben). Vor jeder Arbeit lesen; wer einen
Entscheid aufnimmt (Prüf-Sitzung), trägt ihn sofort dort ein. Nichts darf verloren gehen (Nutzer 14.11.).

## Leistung im Spiel (Pflicht)

Wer Code baut, prüft oder beauftragt, der im Spiel rechnet (Scan, Route, Panel, Laden, Sync, Testroutine), liest vorher
`shared/wissen/leistung.md` (Fälle, Muster, Bau-Regeln gegen Ruckeln, Nachbau mit echten Daten). Nutzer 17.11. 20:39.

## Psychologie der Spieler (Pflicht)

Wer Anzeigen, Empfehlungen oder Meldungen baut, prüft oder beauftragt, liest vorher `shared/wissen/psychologie.md`
(Nutzen, Verlustaversion, Einzelfall statt Summe, Gier – helfen, nie manipulieren).

## Nachschlagewerk WoW-API (Nutzer 17.12.2026 19:22)

Fragen "gibt es Funktion/Event X in WoW Forever, welche Signatur": Nachschlagewerk WoW-API 0.10.1 in der eigenen Cloud-Sitzung nachschlagen,
nicht raten. Anleitung und Regeln: `shared/wissen/nachschlagewerk-wow-api.md`. Kein Ersatz für addon_check.

## Code-Regeln (Kurzfassung – Quelle bleibt die jeweilige Datei)

Für jede Code-Änderung an einem GoldSentinel-Addon. Bei Widerspruch gilt die genannte Quelle.
- Interface: .toc mit 16001 (WoW Forever) plus die übrigen Clients wie in der Vorlage (`shared/vorlage/README.md`); fehlt 16001 -> `addon_check` warnt.
- Keine globalen Variablen ausser dem Addon-Namensraum und `<Name>DB`; alles andere `local` bzw. im Namensraum `ns` (`local ADDON, ns = ...`).
- Nie eine Blizzard-Funktion ersetzen oder überschreiben (`UnitName = …`, `_G.X = …`): das taintet sie bis zum /reload (Vorlage `Core.lua`, `addon_check`).
- API: unbekannte Funktionen im Nachschlagewerk prüfen (`shared/wissen/nachschlagewerk-wow-api.md`), nicht raten; je Funktion modern zuerst, alt als Rückfall (`API.lua`).
- SavedVariables: `<Name>DB` mit Standardwerten und Migrationen beim Laden; leere, alte oder kaputte Daten dürfen nie einen Lua-Fehler auslösen.
- Events: nur anmelden, was gebraucht wird; nach Gebrauch wieder abmelden. Kein dauerhaftes `OnUpdate` ohne Grund – schwere Arbeit in Portionen mit
  Zeitbudget (`GoldSentinelTakt`, `ns.Job`), kein Bild über 16 ms, nie `collectgarbage("collect")` (`shared/wissen/leistung.md` Abschnitt 4).
- Aktionen mit Folgen (Kaufen, Einstellen, Abbrechen, Gold) nur über die eine Stelle `ns.Act`; Kampfsperre beachten (`ns.WhenOutOfCombat`).
- Fehler abfangen und melden (`ns.Try`, Diagnose `ns.Diag`); gemeinsame Dateien aus `shared/` nur unverändert kopieren.
- Texte über Locales (`L.SCHLUESSEL`): Englisch Standard, Deutsch Pflicht; CHANGELOG EN/DE.
- Immer komplette Dateien liefern, nie Ausschnitte. Vor jedem Push: `addon_check` ohne FEHLER.

## Referenzseite (Pflicht, Nutzer 21.11.2026 15:13)

Für Berufe, Rezepte, Reisen, Leveln, Gold und alles zu WoW Forever ist https://classic.goldgoblin.net/ die Referenz.
Vorher `shared/wissen/referenz-goldgoblin.md` lesen (Auszug, Lücken, wie zitieren). Fehlt etwas dort: messen, nicht raten.

## Immer

- Das Repo ist öffentlich: nie Tokens, Webhook-URLs, Passwörter oder Spielernamen in Dateien oder Commits.
  `config.json` und `uploader_config.json` nie anfassen.
- Andere Addons als das eigene nicht ändern.
- Abmachungen mit AHledger (Zahlungen, Erlaubnisse, Mails, Bedingungen) nie im öffentlichen Repo erwähnen – nur "Nutzung geklärt".
  Einzelheiten kennt der Nutzer (Entscheid 05.12.2026 22:21).
