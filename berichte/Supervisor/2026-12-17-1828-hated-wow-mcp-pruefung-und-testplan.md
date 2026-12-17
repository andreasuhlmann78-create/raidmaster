# Hated WoW MCP – Code-Durchsicht und Testplan für heute Abend am PC (Supervisor, 17.12.2026)

Entscheid Nutzer 17.12. 18:27: "Ja mach das, den Rest brauchen wir nicht." -> Nur Hated WoW MCP testen. Preis-Dienste (Forever AH, Umbral Market,
wow-ah-mcp), Spieldaten- und Charakter-Werkzeuge werden NICHT verbunden oder eingebaut.

## Durchsicht (Paket hated-wow-mcp 0.10.1 von npm, 182 Dateien, 15 MB)
- Abhängigkeiten nur 3: @modelcontextprotocol/sdk, fast-xml-parser, zod. Kein preinstall/postinstall-Skript.
- Netz: nur LESEN beim Abgleich (sync) – GitHub (Gethe/wow-ui-source, Ketho-Ressourcen, wowdev-Listen), wago.tools, Blizzard-Versionsserver.
  Keine POST/PUT-Anfrage, keine Telemetrie, keine Konten, keine Schlüssel nötig.
- Startet Programme nur: sich selbst (node), git (UI-Quellcode holen), tar (entpacken).
- Liest Umgebung: WOW_INSTALL_PATH, WOW_ADDON_PATH, WOW_DEFAULT_FLAVOR, WOW_MCP_DATA_DIR (Ablage im Cache-Ordner). Keine Tokens.
- Forever-API mitgeliefert: data/api-forever.json, Stand 20.11.2026, Quelle Gethe/wow-ui-source@forever: 6624 Funktionen, 1817 Events,
  1785 CVars. Stichprobe: SendSearchQuery, PlaceBid, ReplicateItems, Start/ConfirmCommoditiesPurchase, PostItem, PostCommodity vorhanden.
  Verdacht, zu prüfen: SendAddonMessage nur unter "CommentatorFrame" gelistet (Zuordnung im Werkzeug?).
- Einschätzung: unbedenklich für den Test. Privatprojekt mit einem Betreuer -> Version festhalten (0.10.1), nicht automatisch aktualisieren.

## Test heute Abend (in EINER Sitzung, Vorschlag: AHS-Nachfolger am PC)
1. Nutzer: Node.js 20+ am PC vorhanden? (node --version). Sonst zuerst installieren.
2. In Claude Code am PC: claude mcp add wow -- npx -y hated-wow-mcp@0.10.1  (Umgebung WOW_DEFAULT_FLAVOR=forever)
   Danach einmal: npx -y hated-wow-mcp@0.10.1 sync ui-source -- forever
3. Prüffragen (Ergebnis mit Belegen in berichte/AHSentinel/):
   a) Signaturen von C_AuctionHouse.SendSearchQuery, PlaceBid, StartCommoditiesPurchase gegen unseren Code (Sniper.lua/Buy.lua) – stimmen alle Aufrufe?
   b) Gibt es in Forever die Funktionen/Events, die AHS heute "vermutet" (Liste aus offen-ahsentinel.txt)?
   c) TOC- und Lua-Prüfung über das AHS-Zip: findet sie etwas, was addon_check nicht findet? (nur melden, nichts ändern)
4. Supervisor bewertet; erst danach entscheidet der Nutzer, ob alle Projekt-Sitzungen es bekommen.
Regeln: nichts am Addon ändern wegen des Tests allein; keine Spielordner-Dateien ins Repo; Version fest.
