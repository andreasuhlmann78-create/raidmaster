# Stand GuildSentinel – 08.12.2026 11:58 · Version 0.9.66 (Discord + CurseForge, auf curseforge.com sichtbar, Supervisor 08.12. 11:48)

## Gerade in Arbeit
- ARBEIT-1150 umgesetzt, zur Prüfung: Bericht 2026-12-08-1156-arbeit-1150.txt.
  1. README-Link auf download/GuildSentinel-0.9.66.zip (0.9.61 nicht mehr verlinkt).
  2. Spieltest-Liste 0.9.66 (8 Schritte) im Bericht – wartet auf den Durchgang des Nutzers.
  3. Durchsicht: Tests 283 Läufe / 0 rot / 21 946; Locales 9× fehlend 0 Fehler 0; shared 7× byte-gleich.
     BEFUND Meine Woche: gleicher Name auf zwei Realms + leerer Realm -> kein "dieser Charakter", aktuelle Daten unsichtbar
     (gemessen, Nachbau). Verdacht niedrig: Professions.lua:265/:1047 GetRecipeInfo ohne pcall. Wartet auf Auftrag.
- GS-CF3 (27.11.) und GS-REK1 (Supervisor 28.11.: im Betrieb bestanden) erledigt laut Supervisor.

## Nächste Schritte (Reihenfolge)
1. Bei jedem "repo": offen-guildsentinel.txt lesen; kommt ein Auftrag zum Befund Meine Woche, als 0.9.67 umsetzen
   (Vorschlag: bei leerem Realm den Treffer mit höchstem t statt "|Name"), Test mit zwei Realms + Gegenprobe 0.9.66.
2. Rückmeldung Spieltest-Liste auswerten.
3. Offen: Entscheid T270 250 statt 500 Mitglieder; FRAGE L5 (reine Gegenstands-Tooltips).

## Offen beim Nutzer
- Spieltest-Liste 0.9.66 (Bericht 08.12. 11:56) in einem Durchgang.
- T270 / L5.

## Entscheide des Nutzers seit letztem Stand
- 08.12. 11:43 (über Supervisor ARBEIT-1150): "versorge alle mit Arbeit".

## Wichtig zu wissen
- 0.9.66: Rc:Classify (invite/apply/maybe), Rc:CleanInvites (ns:Listen GS_GUILD), ns.LoginLine (nur ohne Entwicklermodus),
  ns.HintOnce (settings.hintSeen), SEITE-Zeile beim Ausloggen. 0.9.65 myweekFixT. 0.9.64 ns.RosterEntry, ns.CharKey.
- Offline: test/run_alle.sh (5 Min.); Gegenproben 0.9.63 (f192579), 0.9.65 (c30a398) aus git.
- addon_check mit Syntaxprüfung: PATH=/home/claude/guildsentinel/tools:$PATH (luac5.1-Wrapper braucht /home/claude/lua51;
  NICHT über Symlink). lua51 bauen: tools/lua51src, make linux, cp lua /home/claude/lua51.
- Wecker: keine geplanten Aufgaben; laut offen-Datei Bash im Hintergrund "sleep 900" (auftraege/hinweis-interner-wecker-2026-11-15.txt).
- Testdateien NIE überschreiben: vor Write prüfen, ob es die Datei gibt.
- GS-Repo: github.com/andreasuhlmann78-create/GuildSentinel.
- Veröffentlichen: cmp shared/ (7), GS commit+push, Zip, addon_check (kein FEHLER, Zeile "luac5.1"), announce/ DAZULEGEN (nichts
  löschen), Bericht, stand-aktuell.md, push, git show origin/main prüfen, Zip dem Nutzer schicken. download/ erst nach Annahme
  um 18:00 (DL-ABN); README-Link nach Sichtbarkeit auf CurseForge.
- AHledger-Abmachungen nie im Repo erwähnen (nur "Nutzung geklärt").
