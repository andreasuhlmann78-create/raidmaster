# Stand GuildSentinel – 17.12.2026 12:45 · Version 0.9.67 (Discord, Code angenommen 08.12. 23:20); CurseForge 0.9.66 (sichtbar)

## Gerade in Arbeit
- Nichts halbfertig. GS-Repo sauber, 5f1e33e = origin/main (0.9.67). raidmaster: alles gepusht.
- Anweisung Nutzer 17.12. 12:33/12:35 gelesen (Laptop-Wecker aus, weiterarbeiten bis Wechsel an den Nachfolger am PC).
  Diese Sitzung stellt KEINEN Wecker mehr (auch keinen Bash-sleep); es ist kein GuildSentinel-Auftrag offen, der Arbeit braucht.
- Gemeinsame Dateien 17.12. geprüft: alle 7 in GuildSentinel byte-gleich mit raidmaster/shared (cmp). GoldSentinelCmdHint.lua
  (13.11.) ist für GuildSentinel nicht beauftragt.

## Übergabe an den Nachfolger am PC
- Version: 0.9.67 (GS-Repo 5f1e33e, Zip md5 042bebf73e1986f27a84c41a2f5aec23 in announce/). Auf CurseForge 0.9.66.
- Nächste Schritte (Reihenfolge):
  1. raidmaster: git pull --rebase; auftraege/GuildSentinel/offen-guildsentinel.txt und git log --oneline -5 -- auftraege/GuildSentinel/ lesen.
  2. Wecker neu stellen (siehe unten), mit list_triggers belegen, Bericht berichte/GuildSentinel/<Zeit>-wecker-pc.txt.
  3. CurseForge 0.9.67 NUR mit OK des Nutzers (Entscheid 08.12. 18:50: erst nach Spieltest). Dann um 18:00: announce/guildsentinel__
     guildsentinel-0.9.67.GuildSentinel.zip als download/GuildSentinel-0.9.67.zip (gleiche md5), download/GuildSentinel-0.9.66.zip
     entfernen, addon_check, push, Workflows "Addon-Prüfung" + CurseForge-Upload grün, curseforge/uploaded.json; README-Link erst,
     wenn auf curseforge.com sichtbar; Bericht + Stand.
  4. Rückmeldung Spieltest auswerten (Liste: Bericht 2026-12-08-1156-arbeit-1150.txt, 8 Schritte, + Schritt Meine Woche zwei Realms
     aus 2026-12-08-1243-version-0.9.67-meine-woche-zwei-realms.txt).
  5. Nur mit Auftrag: Professions.lua:265/:1047 GetRecipeInfo ohne pcall (Verdacht niedrig).
- Wecker, die der Nachfolger braucht (Hinweis auftraege/hinweis-interner-wecker-2026-11-15.txt, nur einer gleichzeitig):
  Name "GS Repo-Blick", Takt 15 Min., Zweck: raidmaster pull + offen-guildsentinel.txt prüfen, Neues sofort umsetzen.
  Genauer Text: "GuildSentinel: git pull --rebase im raidmaster-Repo; auftraege/GuildSentinel/offen-guildsentinel.txt und
  git log --oneline -3 -- auftraege/GuildSentinel/ prüfen; Neues umsetzen (Bericht, stand-aktuell.md, push, origin/main prüfen)."
  Am PC so, wie der Supervisor es für alle vorgibt (an den PC gebunden; bisher Bash "sleep 900; echo Wecker" im Hintergrund).
  Kein 18:00-Wecker nötig, solange der Nutzer kein OK für CurseForge gibt.
- Repos/Ordner: github.com/andreasuhlmann78-create/raidmaster (Aufträge, announce/, download/, berichte/, shared/, addon-check/) und
  github.com/andreasuhlmann78-create/GuildSentinel (Code). Lua 5.1: tools/lua51src im GS-Repo, "make linux", lua als ../lua51
  neben den Repos; luac-Wrapper tools/luac5.1 (addon_check: PATH=<GS-Repo>/tools:$PATH, NICHT über Symlink).
  goldsentinel-daten nur lokal, nie Namen daraus veröffentlichen.
- Offen beim Nutzer: Spieltest 0.9.66/0.9.67; OK für CurseForge 0.9.67; Entscheid T270 (250 statt 500 Mitglieder); FRAGE L5
  (reine Gegenstands-Tooltips in T317).

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33: Laptop-Wecker aus, am Abend am PC neu aufsetzen. 12:35: weiterarbeiten bis zum Wechsel an den Nachfolger am PC.

## Wichtig zu wissen
- 0.9.67 ns.CharKey (leerer Realm, mehrere Treffer, eigener Name): nur gleiche Klasse (sonst "|Name"), dann Stufe, dann höchstes t.
  Bank (true) und fremde Namen "|Name". MyWeek: isMe = key == Key(); "|Name" sichtbar, wenn aktueller Schlüssel. Test run_realm2.lua.
- 0.9.66: Rc:Classify, Rc:CleanInvites (ns:Listen GS_GUILD), ns.LoginLine (nur ohne Entwicklermodus), ns.HintOnce, SEITE beim Ausloggen.
- Offline: test/run_alle.sh (~5 Min.) zuletzt 289 Läufe, 0 rot, 22 021 Prüfungen; Gegenproben aus git (0.9.63 f192579, 0.9.65 c30a398,
  0.9.66 81dac0d). Testdateien NIE überschreiben: vor Write prüfen, ob es die Datei gibt.
- Veröffentlichen: cmp shared/ (7), GS commit+push, Zip (zip -r GuildSentinel), addon_check (kein FEHLER, Zeile "luac5.1"),
  announce/ DAZULEGEN (nichts löschen), Bericht, stand-aktuell.md, push, git show origin/main prüfen, Zip dem Nutzer schicken.
  download/ nur nach Annahme + 18:00 + OK des Nutzers.
- Locales: tools/loc/*.json + addloc.py-Ablauf; tools/loc/check.py <loc> muss "fehlend 0, Fehler 0" zeigen (alle 9 + enUS).
- AHledger-Abmachungen nie im Repo erwähnen (nur "Nutzung geklärt").
