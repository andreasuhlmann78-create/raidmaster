#!/usr/bin/env bash
# BOT-RUNNER1 (h) Sicherung (Entscheide des Nutzers 06.12.2026 00:11 "private Repos verschlüsseln", 00:19 "ich will ein Passwort",
# 00:20 "JA, verschlüsselt, Server hält nur den öffentlichen Teil"): tägliche zweite Sicherung der Repos auf dem Bot-Server.
#
#   raidmaster (öffentlich)                        -> unverschlüsselt, 3 Stände
#   goldsentinel-daten, goldsentinel-ahledger     -> verschlüsselt (age), 7 Stände
#   Preis-DB /home/gsrunner/preisdb/preise.sqlite  -> verschlüsselt (age), 7 Stände, nur wenn vorhanden (PREIS-DB1 Server-Teil e, ab 10.12.2026):
#     konsistente Kopie über die SQLite-Backup-Schnittstelle (python3, trotz WAL), PRAGMA integrity_check = ok, gzip, age; Status-Zeile
#     "preisdb: ok <MB> MB, <N> Stände". Nach einer Änderung dieses Skripts: sudo bash sicherung_einrichten.sh erneut (Schlüssel bleiben).
#   Spiegel (SICHERUNG-GC1, ab 29.12.2026): nach jedem fertigen Stand "git gc --prune=now" je Spiegel; Grösse vorher/nachher und Dauer in der
#     Status-Zeile ("…, Spiegel aufgeräumt <vor> -> <nach> MB in <s> s"). Scheitert das Aufräumen, bleibt der Stand gesichert (nur Hinweis).
#
# Verschlüsselung: Schlüsselpaar (age). Den privaten Teil schützt das PASSWORT des Nutzers (age -p); unverschlüsselt existiert er nur
# kurz im Arbeitsspeicher (/dev/shm) und wird sofort gelöscht. Auf dem Server liegen nur: öffentlicher Teil (zum Verschlüsseln) und der
# passwortgeschützte private Teil. Das Passwort liegt NIE auf dem Server. Ohne Passwort kann niemand – auch nicht der Server – lesen.
#
# Aufruf (auf dem Server, als ubuntu; vorher runner_einrichten.sh, denn die Sicherung läuft als Benutzer gsrunner):
#   sudo bash sicherung_einrichten.sh --pruefen     nur prüfen, ändert nichts
#   sudo bash sicherung_einrichten.sh               einrichten (NUTZER: Passwort 2x, Lese-Schlüssel 1x – alles verdeckt)
#   sudo bash sicherung_einrichten.sh --jetzt       eine Sicherung sofort (Test)
#   sudo bash sicherung_einrichten.sh --status      Stände, Grössen, letzter Lauf
#   sudo bash sicherung_einrichten.sh --neuer-schluessel   Lese-Schlüssel ersetzen (NUTZER, verdeckt) und sofort testen (Auftrag 07.12.)
#
# Lese-Schlüssel (NUTZER): GitHub -> Settings -> Developer settings -> Fine-grained tokens -> nur goldsentinel-daten und
# goldsentinel-ahledger, Repository permissions -> Contents: Read-only, Ablaufdatum. Wird nur in einer Datei von gsrunner (600) abgelegt.
#
# WIEDERHERSTELLEN (auf einem Rechner mit age und git; Passwort nötig):
#   age -d -o /dev/shm/id privat.age                 (fragt das Passwort)
#   age -d -i /dev/shm/id -o repo.bundle <name>.bundle.age
#   git bundle list-heads repo.bundle ; git clone -b main repo.bundle <ordner>  ;  shred -u /dev/shm/id
set -euo pipefail

RUSER="gsrunner"
RHOME="/home/${RUSER}"
SDIR="${RHOME}/sicherung"
KDIR="${SDIR}/schluessel"
MIN_FREE_GB=5
STATUS_DIR="/var/lib/gs-sicherung"            # eigener Ordner (nicht der Status-Ordner des Bots)
OWNER="andreasuhlmann78-create"
# Repo : Stände : verschlüsselt (Vorschlag angenommen 06.12. 00:20)
REPOS=("raidmaster:3:nein" "goldsentinel-daten:7:ja" "goldsentinel-ahledger:7:ja")
DB_DIR="${RHOME}/preisdb"
DB_KEEP=7
GC_TIMEOUT=3600                                # SICHERUNG-GC1: Aufräumen des Spiegels höchstens 1 Std. je Repo

say()  { printf '%s\n' "$*"; }
fail() { printf 'ABBRUCH: %s\n' "$*" >&2; exit 1; }
need_root() { [ "$(id -u)" -eq 0 ] || fail "bitte mit sudo starten: sudo bash $0 ${1:-}"; }
free_gb() { df -BG --output=avail / | tail -1 | tr -dc '0-9'; }

check() {
    say "== Prüfen (ändert nichts) =="
    id "$RUSER" >/dev/null 2>&1 || fail "Benutzer $RUSER fehlt – zuerst runner_einrichten.sh"
    say "Platz frei: $(free_gb) GB (Grenze ${MIN_FREE_GB} GB)"
    [ "$(free_gb)" -ge "$MIN_FREE_GB" ] || fail "zu wenig Platz"
    command -v age >/dev/null && say "age vorhanden ($(age --version 2>/dev/null))" || say "age wird installiert (apt)"
    command -v git >/dev/null || fail "git fehlt"
    for r in "${REPOS[@]}"; do
        IFS=: read -r name keep enc <<< "$r"
        say "Repo $name: $keep Stände, verschlüsselt: $enc"
    done
    [ -f "$KDIR/oeffentlich.txt" ] && say "Schlüsselpaar: vorhanden" || say "Schlüsselpaar: wird erzeugt (NUTZER: Passwort)"
    [ -s "$SDIR/lese_token" ] && say "Lese-Schlüssel: vorhanden" || say "Lese-Schlüssel: wird abgefragt (NUTZER)"
}

write_job() {
    local list=""
    for r in "${REPOS[@]}"; do list="$list $r"; done
    cat > /usr/local/sbin/gs-sicherung <<EOF
#!/usr/bin/env bash
# BOT-RUNNER1 (h): tägliche Sicherung (läuft als ${RUSER}). Erzeugt von sicherung_einrichten.sh – nicht von Hand ändern.
set -uo pipefail
SDIR="${SDIR}"; KDIR="${KDIR}"; OWNER="${OWNER}"; MIN_FREE_GB=${MIN_FREE_GB}
REPOS=(${list# })
stamp=\$(date -u +%Y%m%d-%H%M)
ok=0; fehler=0; zeilen=()
frei=\$(df -BG --output=avail / | tail -1 | tr -dc '0-9')
if [ "\${frei:-0}" -lt "\$MIN_FREE_GB" ]; then
    logger -t gs-sicherung "ABBRUCH: nur \${frei} GB frei (< \$MIN_FREE_GB GB)"; echo "fehler=platte \${frei}GB" > "${STATUS_DIR}/sicherung.txt"; exit 1
fi
token=\$(cat "\$SDIR/lese_token" 2>/dev/null || true)
auth=""
[ -n "\$token" ] && auth="Authorization: Basic \$(printf 'x-access-token:%s' "\$token" | base64 -w0)"
token=""
# Schlüssel nur über die Umgebung an git (nie auf der Befehlszeile – die ist für andere Benutzer in "ps" sichtbar)
for r in "\${REPOS[@]}"; do
    IFS=: read -r name keep enc <<< "\$r"
    spiegel="\$SDIR/spiegel/\$name.git"; ziel="\$SDIR/staende/\$name"; mkdir -p "\$ziel" "\$SDIR/spiegel"
    url="https://github.com/\$OWNER/\$name.git"
    if [ "\$enc" = "ja" ] && [ -n "\$auth" ]; then
        export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=http.extraHeader GIT_CONFIG_VALUE_0="\$auth"
    else
        unset GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0
    fi
    if [ -d "\$spiegel" ]; then
        git -C "\$spiegel" remote update --prune >/dev/null 2>&1 || { fehler=\$((fehler+1)); zeilen+=("\$name: holen fehlgeschlagen"); continue; }
    else
        git clone --mirror --quiet "\$url" "\$spiegel" 2>/dev/null || { fehler=\$((fehler+1)); zeilen+=("\$name: erstes Holen fehlgeschlagen"); rm -rf "\$spiegel"; continue; }
    fi
    tmp="\$ziel/.\$name-\$stamp.bundle"
    if ! git -C "\$spiegel" bundle create "\$tmp" --all >/dev/null 2>&1 || ! git -C "\$spiegel" bundle verify "\$tmp" >/dev/null 2>&1; then
        rm -f "\$tmp"; fehler=\$((fehler+1)); zeilen+=("\$name: bundle/verify fehlgeschlagen"); continue
    fi
    if [ "\$enc" = "ja" ]; then
        age -R "\$KDIR/oeffentlich.txt" -o "\$ziel/\$name-\$stamp.bundle.age" "\$tmp" && rm -f "\$tmp" || { rm -f "\$tmp"; fehler=\$((fehler+1)); zeilen+=("\$name: verschlüsseln fehlgeschlagen"); continue; }
        datei="\$ziel/\$name-\$stamp.bundle.age"
    else
        mv "\$tmp" "\$ziel/\$name-\$stamp.bundle"; datei="\$ziel/\$name-\$stamp.bundle"
    fi
    ls -1t "\$ziel"/"\$name"-*.bundle* 2>/dev/null | tail -n +\$((keep+1)) | xargs -r rm -f
    ok=\$((ok+1)); zeilen+=("\$name: ok \$(du -m "\$datei" | cut -f1) MB, \$(ls -1 "\$ziel"/"\$name"-*.bundle* | wc -l) Stände")
    # SICHERUNG-GC1 (29.12.2026): der Spiegel wuchs ~1 GB/Nacht ("remote update" legt jede Nacht neue Packs ab, nichts räumt auf).
    # Aufräumen erst NACH dem fertigen Stand (Bundle liegt schon in staende/) – ein Fehler hier verhindert keine Sicherung, er steht nur
    # im Protokoll und in der Status-Zeile. Speicher klein halten (1 Thread, Fenster 256 MB), höchstens GC_TIMEOUT Sekunden.
    vor=\$(du -sm "\$spiegel" | cut -f1); t0=\$(date +%s)
    if timeout ${GC_TIMEOUT} git -C "\$spiegel" -c pack.threads=1 -c pack.windowMemory=256m gc --prune=now --quiet >/dev/null 2>&1; then
        zeilen[\${#zeilen[@]}-1]+=", Spiegel aufgeräumt \${vor} -> \$(du -sm "\$spiegel" | cut -f1) MB in \$((\$(date +%s)-t0)) s"
    else
        zeilen[\${#zeilen[@]}-1]+=", Spiegel aufräumen FEHLGESCHLAGEN nach \$((\$(date +%s)-t0)) s (Stand trotzdem gesichert)"
    fi
done
auth=""; unset GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0
db="${DB_DIR}/preise.sqlite"
if [ -f "\$db" ]; then
    ziel="\$SDIR/staende/preisdb"; mkdir -p "\$ziel"; tmp="\$ziel/.preisdb-\$stamp.sqlite"
    if python3 /usr/local/sbin/gs-sicherung-db.py "\$db" "\$tmp" >/dev/null 2>&1 \
       && gzip -c "\$tmp" | age -R "\$KDIR/oeffentlich.txt" -o "\$ziel/preisdb-\$stamp.sqlite.gz.age"; then
        rm -f "\$tmp"
        ls -1t "\$ziel"/preisdb-*.sqlite.gz.age 2>/dev/null | tail -n +\$((${DB_KEEP}+1)) | xargs -r rm -f
        ok=\$((ok+1)); zeilen+=("preisdb: ok \$(du -m "\$ziel/preisdb-\$stamp.sqlite.gz.age" | cut -f1) MB, \$(ls -1 "\$ziel"/preisdb-*.sqlite.gz.age | wc -l) Stände")
    else
        rm -f "\$tmp" "\$ziel/preisdb-\$stamp.sqlite.gz.age"; fehler=\$((fehler+1)); zeilen+=("preisdb: Kopie/Prüfung fehlgeschlagen")
    fi
fi
printf 'zeit=%s\nok=%s\nfehler=%s\n' "\$stamp" "\$ok" "\$fehler" > "${STATUS_DIR}/sicherung.txt.neu" && printf '%s\n' "\${zeilen[@]}" >> "${STATUS_DIR}/sicherung.txt.neu" && mv "${STATUS_DIR}/sicherung.txt.neu" "${STATUS_DIR}/sicherung.txt"
logger -t gs-sicherung "Sicherung \$stamp: ok \$ok, Fehler \$fehler – \${zeilen[*]}"
[ "\$fehler" -eq 0 ]
EOF
    chmod 755 /usr/local/sbin/gs-sicherung
    cat > /usr/local/sbin/gs-sicherung-db.py <<'PYEOF'
#!/usr/bin/env python3
"""BOT-RUNNER1 (h) / PREIS-DB1 (e): konsistente Kopie der Preis-DB (SQLite-Backup-Schnittstelle, auch bei WAL) + PRAGMA integrity_check.
Aufruf: gs-sicherung-db.py <quelle> <ziel>; Rückgabe 0 nur bei integrity_check = ok."""
import sqlite3
import sys

src = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True, timeout=30)
dst = sqlite3.connect(sys.argv[2])
src.backup(dst, pages=2000)
src.close()
res = dst.execute("PRAGMA integrity_check").fetchone()[0]
dst.close()
print(res)
sys.exit(0 if res == "ok" else 1)
PYEOF
    chmod 755 /usr/local/sbin/gs-sicherung-db.py
    cat > /etc/systemd/system/gs-sicherung.service <<EOF
[Unit]
Description=GoldSentinel Sicherung der Repos (BOT-RUNNER1 h)
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
User=${RUSER}
Group=${RUSER}
ExecStart=/usr/local/sbin/gs-sicherung
Nice=15
IOSchedulingClass=idle
CPUWeight=10
MemoryMax=800M
InaccessiblePaths=/opt/raidmaster
ReadWritePaths=${SDIR} ${STATUS_DIR} -${DB_DIR}
ProtectSystem=strict
NoNewPrivileges=yes
PrivateTmp=yes
EOF
    cat > /etc/systemd/system/gs-sicherung.timer <<EOF
[Unit]
Description=GoldSentinel Sicherung täglich 03:41 (BOT-RUNNER1 h)

[Timer]
OnCalendar=*-*-* 03:41:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
}

setup() {
    check
    command -v age >/dev/null || { apt-get update -q && apt-get install -y -q age; }
    install -d -o "$RUSER" -g "$RUSER" -m 700 "$SDIR" "$KDIR" "$SDIR/spiegel" "$SDIR/staende"
    install -d -o "$RUSER" -g "$RUSER" -m 755 "$STATUS_DIR"

    if [ ! -f "$KDIR/oeffentlich.txt" ]; then
        say "== Schlüsselpaar erzeugen – NUTZER: jetzt zweimal das Sicherungs-Passwort eingeben (wird nicht angezeigt) =="
        SICH_TMP=$(mktemp -d /dev/shm/gs-sicherung.XXXXXX)
        chmod 700 "$SICH_TMP"
        trap 'shred -u "$SICH_TMP/id" 2>/dev/null; rm -rf "$SICH_TMP"' EXIT
        age-keygen -o "$SICH_TMP/id" 2>/dev/null
        age-keygen -y "$SICH_TMP/id" > "$KDIR/oeffentlich.txt"
        age -p -a -o "$KDIR/privat.age" "$SICH_TMP/id" || { rm -f "$KDIR/oeffentlich.txt" "$KDIR/privat.age"; fail "Passwort-Schutz fehlgeschlagen – nichts gespeichert"; }
        shred -u "$SICH_TMP/id"; rm -rf "$SICH_TMP"; trap - EXIT
        chown "$RUSER:$RUSER" "$KDIR/oeffentlich.txt" "$KDIR/privat.age"
        chmod 600 "$KDIR/privat.age"; chmod 644 "$KDIR/oeffentlich.txt"
        say "  öffentlicher Teil: $(cat "$KDIR/oeffentlich.txt")"
        say "  privater Teil liegt NUR passwortgeschützt in $KDIR/privat.age – bitte zusätzlich eine Kopie davon beim Nutzer ablegen."
    fi

    if [ ! -s "$SDIR/lese_token" ]; then
        local token=""
        read -rsp "NUTZER: Lese-Schlüssel (Contents read, goldsentinel-daten + goldsentinel-ahledger) eingeben (wird nicht angezeigt): " token; echo
        [ -n "$token" ] || fail "kein Lese-Schlüssel eingegeben – private Repos würden nicht gesichert"
        ( umask 077; printf '%s\n' "$token" > "$SDIR/lese_token" )
        token=""
        chown "$RUSER:$RUSER" "$SDIR/lese_token"; chmod 600 "$SDIR/lese_token"
    fi

    write_job
    systemctl daemon-reload
    systemctl enable --now gs-sicherung.timer
    say "Eingerichtet. Test: sudo bash $0 --jetzt"
}

new_key() {
    say "== Lese-Schlüssel ersetzen (NUTZER) =="
    [ -d "$SDIR" ] || fail "Sicherung ist nicht eingerichtet – zuerst ohne Option starten"
    local token=""
    read -rsp "NEUER Lese-Schlüssel (Contents read, goldsentinel-daten + goldsentinel-ahledger) eingeben (wird nicht angezeigt): " token; echo
    [ -n "$token" ] || fail "kein Schlüssel eingegeben – der alte bleibt"
    ( umask 077; printf '%s\n' "$token" > "$SDIR/lese_token.neu" )
    token=""
    chown "$RUSER:$RUSER" "$SDIR/lese_token.neu"; chmod 600 "$SDIR/lese_token.neu"
    [ -f "$SDIR/lese_token" ] && mv "$SDIR/lese_token" "$SDIR/lese_token.alt"
    mv "$SDIR/lese_token.neu" "$SDIR/lese_token"
    say "Eingetragen. Test-Sicherung läuft …"
    if systemctl start gs-sicherung.service && grep -q '^fehler=0$' "$STATUS_DIR/sicherung.txt"; then
        rm -f "$SDIR/lese_token.alt"
        say "Neuer Schlüssel funktioniert – alter gelöscht."
    else
        [ -f "$SDIR/lese_token.alt" ] && mv "$SDIR/lese_token.alt" "$SDIR/lese_token"
        say "FEHLER mit dem neuen Schlüssel – der ALTE ist wieder eingetragen. Neuen Schlüssel prüfen (Repos, Contents: Read-only)."
    fi
    status
}

run_now() {
    systemctl start gs-sicherung.service && say "Sicherung ok." || say "Sicherung mit Fehlern – siehe unten."
    status
}

status() {
    say "== Sicherung =="
    say "Timer: $(systemctl is-active gs-sicherung.timer 2>/dev/null || true) · nächster Lauf: $(systemctl show gs-sicherung.timer -p NextElapseUSecRealtime --value 2>/dev/null || true)"
    [ -f "$STATUS_DIR/sicherung.txt" ] && sed 's/^/  /' "$STATUS_DIR/sicherung.txt" || say "  noch kein Lauf"
    du -sh "$SDIR/staende"/* 2>/dev/null | sed 's/^/  /' || true
    say "Platz frei: $(free_gb) GB"
}

case "${1:-}" in
    --pruefen) need_root --pruefen; check ;;
    --jetzt)   need_root --jetzt; run_now ;;
    --status)  need_root --status; status ;;
    --neuer-schluessel) need_root --neuer-schluessel; new_key ;;
    "")        need_root; setup ;;
    -h|--hilfe) sed -n '2,26p' "$0" ;;
    *)         fail "unbekannte Option '$1' (--pruefen, --jetzt, --status, --neuer-schluessel, --hilfe)" ;;
esac
