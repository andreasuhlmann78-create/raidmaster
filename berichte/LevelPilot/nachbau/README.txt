LevelPilot – Nachbau-Werkzeuge der Projekt-Sitzung (Übergabe an den Nachfolger am PC, 17.12.2026)
Keine Spielerdaten im Repo: die Upload-Dateien (LevelPilot.lua aus goldsentinel-daten) liegen nur lokal.

Einrichten (Arbeitsordner /home/claude/nb, Arbeitskopie /home/claude/lp31238):
1. Repo raidmaster nach /home/claude/raidmaster (Harness: berichte/LevelPilot/offline/run_offline.py, offline/lua/mock2.lua, offline/lua/sim/).
2. mkdir -p /home/claude/nb && cp berichte/LevelPilot/nachbau/* /home/claude/nb/ && cp berichte/LevelPilot/offline/lua/mock2.lua /home/claude/nb/
3. Arbeitskopie: mkdir -p /home/claude/lp31238 && cd /home/claude/lp31238 && unzip <neueste announce/levelpilot__levelpilot-*.LevelPilot.zip>
   (ergibt LevelPilot/ und LevelPilot_Data/). Die Zip ist der gültige Stand des Codes.
4. Spielerdaten (nur lokal!): goldsentinel-daten, Zweig origin/sicherung, aktuell/<Rechner>/forever/konto-5cb3d536/LevelPilot.lua.gz
   -> gunzip nach /home/claude/lpdaten-2811a/LevelPilot.lua (m2e.sh erwartet diesen Pfad; anderer Stand: SVACC in m2e.sh ändern).
5. lupa: pip install lupa --break-system-packages (lua51 ruft run_offline.py --lupa).

Befehle
- Syntax: ./lua51 chk.lua /home/claude/lp31238/LevelPilot/*.lua
- Ganze Testroutine: bash m2e.sh <name>   (Bericht <name>.out, Ausgabe <name>.log); nur Bereich J: AREA=J bash m2e.sh <name>
- Andere Version (Gegenprobe): LPDIR=<ordner>/LevelPilot bash m2x.sh <name>
- Reise Orgrimmar -> Desolace (M7): ./m7.sh [LevelPilot-Ordner]  (GM/GX/GY = Ziel, KNOWN = bekannte Flugpunkte, NAVEX = Suchtiefe)
- Zip bauen: cd /home/claude/lp31238 && zip -qr -X <zip> $(cat /home/claude/nb/z24.txt)
- Offline-Routine: python3 berichte/LevelPilot/offline/run_offline.py <zip>   (40 Läufe)
Einloggen: mock2.lua setzt Jobs.sync = true – Wegnetz-Laden und Sicherung laufen beim Einloggen am Stück (anders als im Spiel).
Wie im Spiel (Portionen, Sicherung nach 65 s): ASYNC=1 vor m2e.sh/m2x.sh. In den ersten 60 s laufen dort aber nur wenige Bilder.
Hinweis: Rechenzeiten im Nachbau schwanken mit der Last der Maschine (T261 700–1300 ms) – immer abwechselnd alte/neue Version messen.
