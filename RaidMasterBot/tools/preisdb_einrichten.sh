#!/usr/bin/env bash
# PREIS-DB1 Server-Teil (Plan berichte/Discord/2026-12-08-0018, ARBEIT-1150 08.12.2026): Server für die eigene Preis-Datenbank vorbereiten.
# VORBEREITET, nicht ausgeführt – erst nach Annahme des gemeinsamen Plans (RaidMaster + Discord) durch den Supervisor.
#
#   sudo bash preisdb_einrichten.sh --pruefen   nur prüfen und anzeigen, ändert NICHTS
#   sudo bash preisdb_einrichten.sh             einrichten
#   sudo bash preisdb_einrichten.sh --status    Ordner, Rechte, Grösse, Status-Datei, Platz
#
# Was es macht (das Schema der Tabellen legt der RaidMaster-Code beim ersten Lauf an, nicht dieses Skript):
#  1. sqlite3 (Befehlszeile, für Sicherung/Prüfung) installieren, falls es fehlt.
#  2. /home/gsrunner/preisdb (Besitzer gsrunner, 700) + Sperrdatei schreiben.lock (600) für "flock -w 600" (Zeitlimit 10 Min.).
#  3. /var/lib/gs-preisdb (gsrunner, 755) für status.txt – liest der Bot (Wächter ab 1.5.212): zeit=<UTC ISO>, groesse_mb=, integrity=ok|…
#  Kein Zugriff für den Bot auf die DB selbst; die Runner (Benutzer gsrunner) lesen/schreiben sie.
set -euo pipefail

RUSER="gsrunner"
DB_DIR="/home/${RUSER}/preisdb"
DB="${DB_DIR}/preise.sqlite"
LOCK="${DB_DIR}/schreiben.lock"
STATUS_DIR="/var/lib/gs-preisdb"
MIN_FREE_GB=8

say()  { printf '%s\n' "$*"; }
fail() { printf 'ABBRUCH: %s\n' "$*" >&2; exit 1; }
need_root() { [ "$(id -u)" -eq 0 ] || fail "bitte mit sudo starten: sudo bash $0 ${1:-}"; }
free_gb() { df -BG --output=avail / | tail -1 | tr -dc '0-9'; }

check() {
    say "== Prüfen (ändert nichts) =="
    id "$RUSER" >/dev/null 2>&1 || fail "Benutzer $RUSER fehlt – zuerst runner_einrichten.sh"
    say "Platz frei: $(free_gb) GB (Grenze ${MIN_FREE_GB} GB)"
    [ "$(free_gb)" -ge "$MIN_FREE_GB" ] || fail "zu wenig Platz"
    command -v sqlite3 >/dev/null && say "sqlite3 vorhanden ($(sqlite3 --version | cut -d' ' -f1))" || say "sqlite3 wird installiert (apt)"
    [ -d "$DB_DIR" ] && say "DB-Ordner vorhanden: $(stat -c '%A %U' "$DB_DIR")" || say "DB-Ordner wird angelegt: $DB_DIR (700, $RUSER)"
    [ -f "$DB" ] && say "DB vorhanden: $(du -h "$DB" | cut -f1)" || say "DB noch nicht angelegt (macht der RaidMaster-Code beim ersten Lauf)"
    [ -d "$STATUS_DIR" ] && say "Status-Ordner vorhanden" || say "Status-Ordner wird angelegt: $STATUS_DIR (755, $RUSER)"
}

setup() {
    check
    command -v sqlite3 >/dev/null || { apt-get update -q && apt-get install -y -q sqlite3; }
    install -d -o "$RUSER" -g "$RUSER" -m 700 "$DB_DIR"
    [ -f "$LOCK" ] || install -o "$RUSER" -g "$RUSER" -m 600 /dev/null "$LOCK"
    install -d -o "$RUSER" -g "$RUSER" -m 755 "$STATUS_DIR"
    say ""
    status
    say "Fertig. Schreiben nur mit: flock -w 600 $LOCK <befehl>  (bricht nach 10 Min. ab statt zu hängen)."
}

status() {
    say "== Preis-DB =="
    for p in "$DB_DIR" "$LOCK" "$STATUS_DIR"; do
        [ -e "$p" ] && stat -c '  %A %U:%G %n' "$p" || say "  fehlt: $p"
    done
    if [ -f "$DB" ]; then
        say "  DB: $(du -h "$DB" | cut -f1) (+ WAL $(du -h "$DB-wal" 2>/dev/null | cut -f1 || echo 0))"
    else
        say "  DB: noch nicht angelegt"
    fi
    [ -f "$STATUS_DIR/status.txt" ] && sed 's/^/  /' "$STATUS_DIR/status.txt" || say "  status.txt: noch keine"
    say "  Platz frei: $(free_gb) GB"
}

case "${1:-}" in
    --pruefen) need_root --pruefen; check ;;
    --status)  need_root --status; status ;;
    "")        need_root; setup ;;
    -h|--hilfe) sed -n '2,15p' "$0" ;;
    *)         fail "unbekannte Option '$1' (--pruefen, --status, --hilfe)" ;;
esac
