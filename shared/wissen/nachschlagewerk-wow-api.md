# Nachschlagewerk WoW-API: Hated WoW MCP (Entscheid Nutzer 17.12.2026 19:22)

Nutzer: "ok als fixes Nachschlagewerk nutzen für solche Dinge". Gilt für ALLE Sitzungen, die Addon-Code bauen, prüfen oder beauftragen
(Projekt-Sitzungen, Supervisor, externer Prüfer). Freiwillig nutzbar, Pflicht bei Fragen "gibt es Funktion/Event X in Forever, welche Signatur".

## Wofür
- Gibt es eine Funktion / ein Event in WoW Forever? Welche Argumente und Rückgabewerte?
- Wie ruft Blizzards eigener Forever-Code sie auf (wow_ui_grep im UI-Quellcode)?
- NICHT als automatische Prüfung im Ablauf: zu viele Fehlalarme (Lint-Scope ungenau). addon_check bleibt die Prüfung.

## So benutzen (kein Server, kein Node auf dem PC – Nutzer 18:27/18:31)
- In der eigenen Cloud-Sitzung (Node 20+), Version FEST 0.10.1, nie "latest":
  mkdir -p /tmp/hwm && cd /tmp/hwm && npm pack hated-wow-mcp@0.10.1 && tar xzf hated-wow-mcp-0.10.1.tgz
- Ohne Abgleich: /tmp/hwm/package/data/api-forever.json (functions[].name/system/arguments/returns, events). Stand 20.11.2026.
- Blizzard-Code Forever: node /tmp/hwm/package/dist/sync/index.js ui-source -- forever (lädt Gethe/wow-ui-source@forever), dann wow_ui_grep.
- Nichts davon ins Repo legen (Daten bleiben in /tmp bzw. ~/.cache). Nicht in Addons einbauen.

## Regeln für Ergebnisse
- Immer als "laut Werkzeug (hated-wow-mcp 0.10.1, Stand 20.11.)" kennzeichnen.
- Bei Widerspruch gilt: Blizzards Forever-Code, dann die Messung im Spiel. Beispiel: MakeItemKey(itemID) und SendSearchQuery mit 3 Argumenten
  – Doku sagt alle Pflicht, Blizzard ruft selbst so auf.
- Gleiche Namen in zwei Systemen beachten (z. B. C_ChatInfo.SendAddonMessage vs. C_Commentator.SendAddonMessage).
- Code durchgesehen vom Supervisor 17.12. (nur lesend, keine Telemetrie, keine Schlüssel): berichte/Supervisor/2026-12-17-1828-hated-wow-mcp-pruefung-und-testplan.md.
  Neue Version nur nach erneuter Durchsicht durch den Supervisor.
