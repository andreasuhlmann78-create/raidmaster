#!/usr/bin/env bash
# BOT-RUNNER1 (Plan angenommen 05.12.2026 23:40, Grenzen angenommen 06.12.2026 00:20): zwei selbst betriebene GitHub-Runner für das PRIVATE
# Job-Repo auf dem Bot-Server – gs-stunde (stündlicher Job) und gs-lang (Geschichte, Training, Auswertung). Nur für dieses private Repo.
#
# Aufruf (auf dem Server, als ubuntu):
#   sudo bash runner_einrichten.sh --pruefen     nur prüfen und anzeigen, ändert NICHTS
#   sudo bash runner_einrichten.sh               einrichten (fragt die zwei Anmeldeschlüssel ab, verdeckt)
#   sudo bash runner_einrichten.sh --status      Zustand der Runner, Rechte, Platz
#   sudo bash runner_einrichten.sh --entfernen   Runner abmelden und entfernen (fragt nach)
#   sudo bash runner_einrichten.sh --frische-schluessel   Lese-Schlüssel für den Frische-Alarm des Bots eintragen (verdeckt; NUTZER)
#
# Anmeldeschlüssel: GitHub -> Job-Repo -> Settings -> Actions -> Runners -> "New self-hosted runner" -> Linux x64 -> den Wert hinter "--token".
# Er gilt 1 Std. und nur für eine Anmeldung; für zwei Runner die Seite zweimal öffnen (oder zweimal denselben, solange gültig).
# Er wird NUR hier verdeckt eingegeben, nie gespeichert, nie angezeigt. Nie in Chat, Repo oder Dateien.
#
# Was das Skript macht:
#  1. Rechte (Befund B1, freigegeben): /opt/raidmaster -> 750, daten_config.json -> 600 (vorher/nachher angezeigt).
#  2. Benutzer gsrunner (Systembenutzer, keine Anmeldung, kein sudo, Heimordner 700).
#  3. GitHub-Runner fester Version laden, Prüfsumme prüfen (Abbruch bei Abweichung), Abhängigkeiten installieren.
#  4. Je Runner: anmelden (Label gs-stunde bzw. gs-lang), eigener systemd-Dienst mit Grenzen (CPU/Speicher/Prozesse), Neustart bei Absturz,
#     kein Zugriff auf /opt/raidmaster (InaccessiblePaths), Werkzeug-Ablage im eigenen Heimordner.
#  5. Täglicher Aufräum-Timer: alte Arbeitsordner (> 2 Tage) löschen; bei < 5 GB frei den Runner gs-lang anhalten und im Systemprotokoll melden.
#  6. Neustart-Knopf (Entscheid 06.12. 00:15): EINE sudo-Regel für gsrunner – genau "systemctl restart raidmaster.service", sonst nichts
#     (mit visudo -c geprüft). Der Bot schreibt Version + "bereit"-Zeit nach /var/lib/raidmaster-status/status.txt (lesbar für den Runner).
set -euo pipefail

RUNNER_VERSION="2.338.0"
RUNNER_SHA256="af4b794c1bc41d73d40535e3fe092a39f9679cd8d965954c2aca25a05ca41d32"   # selbst nachgerechnet 06.12.2026 (sha256sum)
RUNNER_URL="https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-linux-x64-${RUNNER_VERSION}.tar.gz"
REPO_URL="https://github.com/andreasuhlmann78-create/goldsentinel-ahledger"
RUSER="gsrunner"
RHOME="/home/${RUSER}"
BOT_DIR="/opt/raidmaster"
BOT_USER="raidmaster"
BOT_UNIT="raidmaster.service"
STATUS_DIR="/var/lib/raidmaster-status"
SUDOERS="/etc/sudoers.d/gs-runner-bot-neustart"
NEUSTART_REGEL="${RUSER} ALL=(root) NOPASSWD: /usr/bin/systemctl restart ${BOT_UNIT}"
MIN_FREE_GB=5
# Name : Label : MemoryMax : CPUQuota : NoNewPrivileges  (Grenzen angenommen 06.12. 00:20; gs-stunde braucht sudo für den Neustart-Knopf)
RUNNERS=("stunde:gs-stunde:400M:50%:no" "lang:gs-lang:1200M:100%:yes")

say()  { printf '%s\n' "$*"; }
fail() { printf 'ABBRUCH: %s\n' "$*" >&2; exit 1; }

need_root() { [ "$(id -u)" -eq 0 ] || fail "bitte mit sudo starten: sudo bash $0 ${1:-}"; }

free_gb() { df -BG --output=avail / | tail -1 | tr -dc '0-9'; }

show_rights() {
    say "Rechte ($1):"
    stat -c '  %A %U:%G %n' "$BOT_DIR" 2>/dev/null || say "  $BOT_DIR fehlt"
    for f in config.json daten_config.json; do
        [ -e "$BOT_DIR/$f" ] && stat -c '  %A %U:%G %n' "$BOT_DIR/$f" || say "  $BOT_DIR/$f fehlt"
    done
}

unit_name() { printf 'gs-runner-%s.service' "$1"; }

write_unit() {   # name label mem cpu nnp
    local name="$1" mem="$3" cpu="$4" nnp="$5" dir="${RHOME}/$1"
    cat > "/etc/systemd/system/$(unit_name "$name")" <<EOF
[Unit]
Description=GoldSentinel GitHub-Runner ${name} (BOT-RUNNER1, Job-Repo)
After=network-online.target
Wants=network-online.target

[Service]
User=${RUSER}
Group=${RUSER}
WorkingDirectory=${dir}
ExecStart=${dir}/bin/runsvc.sh
KillMode=process
KillSignal=SIGTERM
TimeoutStopSec=5min
Restart=always
RestartSec=30
Environment=RUNNER_TOOL_CACHE=${RHOME}/werkzeuge
Environment=AGENT_TOOLSDIRECTORY=${RHOME}/werkzeuge
# Grenzen (BOT-RUNNER1 d): der Bot behält Vorrang und immer genug Speicher
CPUWeight=20
CPUQuota=${cpu}
MemoryMax=${mem}
# RUNNER-ABBRUCH1 (28.12.): ein Speicher-Abbruch beendet nur den Job, nicht den ganzen Runner-Dienst (Standard wäre OOMPolicy=stop)
OOMPolicy=continue
TasksMax=200
Nice=10
# Abschottung: kein Zugriff auf den Bot, keine neuen Rechte
InaccessiblePaths=${BOT_DIR}
NoNewPrivileges=${nnp}
PrivateTmp=yes
ProtectSystem=full

[Install]
WantedBy=multi-user.target
EOF
    chmod 644 "/etc/systemd/system/$(unit_name "$name")"
}

write_cleanup() {
    cat > /usr/local/sbin/gs-runner-aufraeumen <<EOF
#!/usr/bin/env bash
# BOT-RUNNER1: alte Arbeitsordner der Runner löschen, Platz prüfen.
set -u
for d in ${RHOME}/*/_work; do
    [ -d "\$d" ] || continue
    find "\$d" -mindepth 1 -maxdepth 1 -type d ! -name '_tool' -mtime +2 -exec rm -rf {} + 2>/dev/null
    find "\$d/_temp" -mindepth 1 -mtime +2 -exec rm -rf {} + 2>/dev/null
done
frei=\$(df -BG --output=avail / | tail -1 | tr -dc '0-9')
if [ "\${frei:-0}" -lt ${MIN_FREE_GB} ]; then
    logger -t gs-runner "Platte fast voll (\${frei} GB frei < ${MIN_FREE_GB} GB): Runner gs-lang angehalten"
    systemctl stop $(unit_name lang)
fi
EOF
    chmod 755 /usr/local/sbin/gs-runner-aufraeumen
    cat > /etc/systemd/system/gs-runner-aufraeumen.service <<EOF
[Unit]
Description=GoldSentinel GitHub-Runner aufräumen (BOT-RUNNER1)

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/gs-runner-aufraeumen
EOF
    cat > /etc/systemd/system/gs-runner-aufraeumen.timer <<EOF
[Unit]
Description=GoldSentinel GitHub-Runner täglich aufräumen (BOT-RUNNER1)

[Timer]
OnCalendar=*-*-* 04:23:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
}

status() {
    say "== Runner-Status =="
    for r in "${RUNNERS[@]}"; do
        IFS=: read -r name _ <<< "$r"
        printf '  %-28s %s\n' "$(unit_name "$name")" "$(systemctl is-active "$(unit_name "$name")" 2>/dev/null || true)"
    done
    printf '  %-28s %s\n' "gs-runner-aufraeumen.timer" "$(systemctl is-active gs-runner-aufraeumen.timer 2>/dev/null || true)"
    [ -f "$SUDOERS" ] && say "  sudo-Regel: $(cat "$SUDOERS")" || say "  sudo-Regel: keine"
    [ -f "$STATUS_DIR/status.txt" ] && say "  Bot-Status: $(tr '\n' ' ' < "$STATUS_DIR/status.txt")" || say "  Bot-Status-Datei: keine"
    [ -s "$BOT_DIR/frische_token.txt" ] && say "  Frische-Schlüssel: eingetragen ($(stat -c '%A %U' "$BOT_DIR/frische_token.txt"))" || say "  Frische-Schlüssel: keiner"
    show_rights "jetzt"
    say "Platz frei: $(free_gb) GB · Bot: $(systemctl is-active raidmaster 2>/dev/null || true)"
}

check() {
    say "== Prüfen (ändert nichts) =="
    say "System: $(. /etc/os-release && echo "$PRETTY_NAME") · CPU $(nproc) · RAM $(free -m | awk 'NR==2{print $2}') MB · frei $(free_gb) GB"
    [ "$(free_gb)" -ge "$MIN_FREE_GB" ] || fail "zu wenig Platz (< ${MIN_FREE_GB} GB frei)"
    command -v systemctl >/dev/null || fail "systemd fehlt"
    command -v curl >/dev/null || fail "curl fehlt"
    systemctl is-active --quiet raidmaster 2>/dev/null && say "Bot läuft." || say "Hinweis: Bot-Dienst raidmaster läuft nicht."
    id "$RUSER" >/dev/null 2>&1 && say "Benutzer $RUSER gibt es schon." || say "Benutzer $RUSER wird angelegt."
    for r in "${RUNNERS[@]}"; do
        IFS=: read -r name label mem cpu nnp <<< "$r"
        say "Runner $name: Label $label, MemoryMax $mem, CPUQuota $cpu, NoNewPrivileges $nnp, Ordner ${RHOME}/$name$([ -f "${RHOME}/$name/.runner" ] && echo ' (schon angemeldet)')"
    done
    show_rights "vorher"
    say "Runner-Version ${RUNNER_VERSION}, Prüfsumme ${RUNNER_SHA256:0:12}…"
}

setup() {
    check
    say ""
    say "== 1. Rechte (Befund B1) =="
    chmod 750 "$BOT_DIR"
    [ -e "$BOT_DIR/daten_config.json" ] && chmod 600 "$BOT_DIR/daten_config.json"
    show_rights "nachher"

    say "== 2. Benutzer $RUSER =="
    if ! id "$RUSER" >/dev/null 2>&1; then
        useradd --system --create-home --home-dir "$RHOME" --shell /usr/sbin/nologin "$RUSER"
    fi
    chmod 700 "$RHOME"
    install -d -o "$RUSER" -g "$RUSER" -m 700 "$RHOME/paket" "$RHOME/werkzeuge"

    say "== 3. Runner ${RUNNER_VERSION} laden und prüfen =="
    local pkg="$RHOME/paket/actions-runner-${RUNNER_VERSION}.tar.gz"
    if [ ! -f "$pkg" ]; then
        curl -fsSL -o "$pkg.tmp" "$RUNNER_URL"
        mv "$pkg.tmp" "$pkg"
    fi
    echo "${RUNNER_SHA256}  ${pkg}" | sha256sum -c - || { rm -f "$pkg"; fail "Prüfsumme stimmt nicht – Datei gelöscht, nichts installiert"; }

    for r in "${RUNNERS[@]}"; do
        IFS=: read -r name label mem cpu nnp <<< "$r"
        local dir="$RHOME/$name"
        say "== 4. Runner $name ($label) =="
        if [ ! -f "$dir/.runner" ]; then
            install -d -o "$RUSER" -g "$RUSER" -m 700 "$dir"
            sudo -u "$RUSER" tar xzf "$pkg" -C "$dir"
            [ -f "$RHOME/.abhaengigkeiten" ] || { "$dir/bin/installdependencies.sh" && touch "$RHOME/.abhaengigkeiten"; }
            local token=""
            read -rsp "Anmeldeschlüssel für Runner '$name' eingeben (wird nicht angezeigt): " token; echo
            [ -n "$token" ] || fail "kein Schlüssel eingegeben – Runner $name nicht angemeldet"
            ( cd "$dir" && sudo -u "$RUSER" ./config.sh --unattended --url "$REPO_URL" --token "$token" \
                --name "botserver-$name" --labels "$label" --work _work --replace ) || { token=""; fail "Anmeldung $name fehlgeschlagen"; }
            token=""
        else
            say "  schon angemeldet – nur Dienst wird (neu) geschrieben"
        fi
        write_unit "$name" "$label" "$mem" "$cpu" "$nnp"
    done

    say "== 5. Aufräumen täglich 04:23 =="
    write_cleanup

    say "== 6. Neustart-Knopf: sudo-Regel und Status-Ordner =="
    install -d -o "$BOT_USER" -g "$BOT_USER" -m 755 "$STATUS_DIR"
    printf '%s\n' "$NEUSTART_REGEL" > "${SUDOERS}.neu"
    chmod 440 "${SUDOERS}.neu"
    visudo -cf "${SUDOERS}.neu" >/dev/null || { rm -f "${SUDOERS}.neu"; fail "sudo-Regel ungültig – nichts eingetragen"; }
    mv "${SUDOERS}.neu" "$SUDOERS"
    say "  erlaubt für $RUSER (sudo -l):"
    sudo -l -U "$RUSER" | sed -n '/may run/,$p' | sed 's/^/  /'
    say "  Hinweis: Version/bereit erscheinen in $STATUS_DIR/status.txt nach dem nächsten Bot-Start (ab Bot 1.5.205)."
    systemctl daemon-reload
    for r in "${RUNNERS[@]}"; do
        IFS=: read -r name _ <<< "$r"
        systemctl enable --now "$(unit_name "$name")"
    done
    systemctl enable --now gs-runner-aufraeumen.timer
    say ""
    status
    say ""
    say "Fertig. In GitHub (Job-Repo -> Settings -> Actions -> Runners) müssen botserver-stunde und botserver-lang als 'Idle' erscheinen."
}

remove() {
    say "== Entfernen =="
    local ok=""
    read -rp "Wirklich beide Runner abmelden und entfernen? Zum Bestätigen ENTFERNEN tippen: " ok
    [ "$ok" = "ENTFERNEN" ] || fail "nicht bestätigt – nichts geändert"
    for r in "${RUNNERS[@]}"; do
        IFS=: read -r name _ <<< "$r"
        local dir="$RHOME/$name"
        systemctl disable --now "$(unit_name "$name")" 2>/dev/null || true
        rm -f "/etc/systemd/system/$(unit_name "$name")"
        if [ -f "$dir/.runner" ]; then
            local token=""
            read -rsp "Entfernen-Schlüssel für '$name' (GitHub -> Runner -> Remove) eingeben (wird nicht angezeigt): " token; echo
            ( cd "$dir" && sudo -u "$RUSER" ./config.sh remove --token "$token" ) || say "  Abmelden bei GitHub fehlgeschlagen – Runner dort von Hand löschen"
            token=""
        fi
    done
    rm -f "$SUDOERS"
    systemctl disable --now gs-runner-aufraeumen.timer 2>/dev/null || true
    rm -f /etc/systemd/system/gs-runner-aufraeumen.service /etc/systemd/system/gs-runner-aufraeumen.timer /usr/local/sbin/gs-runner-aufraeumen
    systemctl daemon-reload
    userdel -r "$RUSER" 2>/dev/null || say "  Benutzer $RUSER nicht gelöscht (Ordner $RHOME von Hand prüfen)"
    say "Entfernt. Die Rechte aus Schritt 1 (B1) bleiben bewusst so."
}

frische_key() {
    say "== Lese-Schlüssel für den Frische-Alarm (NUTZER) =="
    say "GitHub -> Settings -> Developer settings -> Fine-grained tokens -> nur Repo goldsentinel-ahledger, Actions: Read-only (Metadata kommt mit), Ablaufdatum."
    local token=""
    read -rsp "Lese-Schlüssel eingeben (wird nicht angezeigt): " token; echo
    [ -n "$token" ] || fail "kein Schlüssel eingegeben – nichts geändert"
    ( umask 077; printf '%s\n' "$token" > "$BOT_DIR/frische_token.txt" )
    token=""
    chown "$BOT_USER:$BOT_USER" "$BOT_DIR/frische_token.txt"
    chmod 600 "$BOT_DIR/frische_token.txt"
    say "Eingetragen ($(stat -c '%A %U' "$BOT_DIR/frische_token.txt")). Der Bot liest ihn bei der nächsten Prüfung (spätestens 15 Min.), kein Neustart nötig."
}

case "${1:-}" in
    --pruefen)   need_root --pruefen; check ;;
    --status)    need_root --status; status ;;
    --entfernen) need_root --entfernen; remove ;;
    --frische-schluessel) need_root --frische-schluessel; frische_key ;;
    "")          need_root; setup ;;
    -h|--hilfe)  sed -n '2,27p' "$0" ;;
    *)           fail "unbekannte Option '$1' (--pruefen, --status, --entfernen, --frische-schluessel, --hilfe)" ;;
esac
