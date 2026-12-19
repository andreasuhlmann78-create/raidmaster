# Nachschlagewerk WoW-API (Entscheid Nutzer 17.12.2026 19:22)

Nutzer: "ok als fixes Nachschlagewerk nutzen für solche Dinge". Gilt für ALLE Sitzungen, die Addon-Code bauen, prüfen oder beauftragen
(Projekt-Sitzungen, Supervisor, externer Prüfer). Freiwillig nutzbar, Pflicht bei Fragen "gibt es Funktion/Event X in Forever, welche Signatur".

## Wofür
- Gibt es eine Funktion / ein Event in WoW Forever? Welche Argumente und Rückgabewerte?
- Wie ruft Blizzards eigener Forever-Code sie auf (UI-Suche im UI-Quellcode)?
- NICHT als automatische Prüfung im Ablauf: zu viele Fehlalarme (Lint-Scope ungenau). addon_check bleibt die Prüfung.

## So benutzen (kein Server, kein Node auf dem PC – Nutzer 18:27/18:31)
- In der eigenen Cloud-Sitzung (Node 20+), Version FEST 0.10.1, nie "latest":
  Paketname und Befehle stehen nicht im öffentlichen Repo (Entscheid Nutzer 19.12.2026 08:47). Die Anleitung gibt die Prüf-Sitzung auf Anfrage.
- Nichts davon ins Repo legen (Daten bleiben in /tmp bzw. ~/.cache). Nicht in Addons einbauen.

## Regeln für Ergebnisse
- Immer als "laut Werkzeug (Nachschlagewerk WoW-API 0.10.1, Stand 20.11.)" kennzeichnen.
- Bei Widerspruch gilt: Blizzards Forever-Code, dann die Messung im Spiel. Beispiel: MakeItemKey(itemID) und SendSearchQuery mit 3 Argumenten
  – Doku sagt alle Pflicht, Blizzard ruft selbst so auf.
- Gleiche Namen in zwei Systemen beachten (z. B. C_ChatInfo.SendAddonMessage vs. C_Commentator.SendAddonMessage).
- Code durchgesehen vom Supervisor 17.12. (nur lesend, keine Telemetrie, keine Schlüssel): berichte/Supervisor/2026-12-17-1828-nachschlagewerk-pruefung-und-testplan.md.
  Neue Version nur nach erneuter Durchsicht durch den Supervisor.
