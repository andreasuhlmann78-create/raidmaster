# Stand GuildSentinel – 08.12.2026 23:17 · Version 0.9.67 (Discord, Code angenommen 08.12. 23:20); CurseForge 0.9.66 (sichtbar)

## Gerade in Arbeit
- 0.9.67 auf Discord: Meine Woche bei gleichem Namen auf zwei Realms (Befund ARBEIT-1150, Auftrag Supervisor 12:30).
  Bericht 2026-12-08-1243-version-0.9.67-meine-woche-zwei-realms.txt. GS-Repo 5f1e33e, Zip md5 042bebf73e1986f27a84c41a2f5aec23.
- Offline: run_alle.sh 289 Läufe, 0 rot, 22 021 Prüfungen (Gegenprobe 0.9.66 = 81dac0d in run_alle.sh).
- ARBEIT-1150 (README-Link, Spieltest-Liste, Durchsicht): README angenommen (Supervisor 12:30).

## Nächste Schritte (Reihenfolge)
1. Bei jedem "repo"/Wecker: offen-guildsentinel.txt lesen.
2. CurseForge: 0.9.67 angenommen (Supervisor 23:20), hochladen NUR mit OK des Nutzers. Entscheid 08.12. 18:50 "heute nichts" (download/ unverändert, 0.9.66). Nächster Termin erst nach Spieltest und nur
   mit OK des Nutzers; dann: um 18:00 announce-Zip als download/GuildSentinel-0.9.67.zip (gleiche md5), 0.9.66 entfernen, Workflows
   grün, uploaded.json; README-Link erst wenn auf curseforge.com sichtbar. Ohne Annahme: nichts nach download/ (DL-ABN).
3. Verdacht niedrig aus Durchsicht: Professions.lua:265/:1047 GetRecipeInfo ohne pcall – nur mit Auftrag.
4. Rückmeldung Spieltest-Liste (Bericht 08.12. 11:56 + Schritt Meine Woche zwei Realms aus Bericht 12:43) auswerten.
5. Offen: Entscheid T270 250 statt 500 Mitglieder; FRAGE L5 (reine Gegenstands-Tooltips).

## Offen beim Nutzer
- Spieltest-Liste 0.9.66/0.9.67 in einem Durchgang.
- T270 / L5.

## Entscheide des Nutzers seit letztem Stand
- 08.12. 18:50: CurseForge heute nichts hochladen; nächster Termin nach Spieltest, nur mit OK.

## Wichtig zu wissen
- 0.9.67 ns.CharKey (leerer Realm, mehrere Treffer, eigener Name): nur gleiche Klasse (sonst "|Name"), dann Stufe, dann höchstes t.
  Bank (true) und fremde Namen unverändert "|Name". MyWeek: isMe = key == Key(); "|Name" sichtbar, wenn aktueller Schlüssel.
- 0.9.66: Rc:Classify, Rc:CleanInvites (ns:Listen GS_GUILD), ns.LoginLine (nur ohne Entwicklermodus), ns.HintOnce, SEITE beim Ausloggen.
- addon_check mit Syntaxprüfung: PATH=/home/claude/guildsentinel/tools:$PATH (NICHT über Symlink). lua51: tools/lua51src, make linux.
- Wecker: Bash im Hintergrund "sleep 900; echo Wecker" (hinweis-interner-wecker-2026-11-15.txt), nur einer gleichzeitig.
- Testdateien NIE überschreiben: vor Write prüfen, ob es die Datei gibt.
- Veröffentlichen: cmp shared/ (7), GS commit+push, Zip (zip -r GuildSentinel), addon_check (kein FEHLER, Zeile "luac5.1"),
  announce/ DAZULEGEN (nichts löschen), Bericht, stand-aktuell.md, push, git show origin/main prüfen, Zip dem Nutzer schicken.
- AHledger-Abmachungen nie im Repo erwähnen (nur "Nutzung geklärt").
