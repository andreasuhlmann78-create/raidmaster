#!/usr/bin/env bash
# SICHER-UMZUG1 (U2): Betriebs-Ordner aus raidmaster in den Checkout des privaten Betriebs-Repos kopieren – ohne Netz, ohne Commit.
# Kopiert den Stand des angegebenen Commits (git archive, nicht den Arbeitsordner) und prüft danach JEDE Datei per sha256 auf beiden Seiten.
# Aufruf: werkzeuge/umzug.sh <raidmaster-Checkout> <betrieb-Checkout> [<Commit>=HEAD] [--mit-testberichte]
# Zuordnung:  auftraege/ -> auftraege/   berichte/ -> berichte/   shared/wissen/ -> wissen/   addon-check/nachpruefung-stand.json -> pruefung/
#             testberichte/ -> testberichte/ (nur mit --mit-testberichte, Schritt 2)
# Ergebnis: <betrieb>/umzug/pruefsummen-<commit>.txt (sha256  Pfad im Betriebs-Repo) und Ausgabe "UMZUG OK <n> Dateien"; jede Abweichung -> Exit 1.
# Den Commit im Betriebs-Repo und den Zeiger-Commit in raidmaster macht der Supervisor (Plan Schritt 3/4).
set -euo pipefail
SRC=${1:?raidmaster-Checkout fehlt}
ZIEL=${2:?Betriebs-Checkout fehlt}
REF=${3:-HEAD}
MIT_TB=0
for a in "$@"; do [ "$a" = "--mit-testberichte" ] && MIT_TB=1; done
[ "$REF" = "--mit-testberichte" ] && REF=HEAD
SHA=$(git -C "$SRC" rev-parse --verify "$REF^{commit}")
[ -d "$ZIEL" ] || { echo "Ziel fehlt: $ZIEL" >&2; exit 1; }

# Quelle:Ziel-Präfix
PAARE=("auftraege:auftraege" "berichte:berichte" "shared/wissen:wissen" "addon-check/nachpruefung-stand.json:pruefung/nachpruefung-stand.json")
[ "$MIT_TB" = 1 ] && PAARE+=("testberichte:testberichte")

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
for paar in "${PAARE[@]}"; do
  q=${paar%%:*}; z=${paar#*:}
  typ=$(git -C "$SRC" cat-file -t "$SHA:$q" 2>/dev/null || true)
  if [ -z "$typ" ]; then echo "Hinweis: $q fehlt im Stand $SHA – übersprungen"; continue; fi
  echo "$q:$z:$typ" >> "$TMP/paare.txt"
  if [ "$typ" = "blob" ]; then
    mkdir -p "$ZIEL/$(dirname "$z")"
    git -C "$SRC" cat-file blob "$SHA:$q" > "$ZIEL/$z"
  else
    mkdir -p "$ZIEL/$z"
    git -C "$SRC" archive --format=tar "$SHA:$q" | tar -x -C "$ZIEL/$z"
  fi
done
# Nur für Tests (Gegenprobe "Ziel verändert"): Befehl nach dem Kopieren, vor der Prüfung.
if [ -n "${UMZUG_TEST_HAKEN:-}" ]; then bash -c "$UMZUG_TEST_HAKEN"; fi
# Prüfsummen: Quelle aus dem Git-Stand (git cat-file --batch, nicht aus dem kopierten Ordner), Ziel aus dem kopierten Ordner – beide in Python (schnell).
python3 - "$SRC" "$SHA" "$ZIEL" "$TMP" <<'PY'
import hashlib, os, subprocess, sys
src, sha, ziel, tmp = sys.argv[1:5]
quelle = []
for zeile in open(os.path.join(tmp, "paare.txt"), encoding="utf-8"):
    q, z, typ = zeile.rstrip("\n").split(":")
    if typ == "blob":
        b = subprocess.run(["git", "-C", src, "rev-parse", f"{sha}:{q}"], capture_output=True, text=True, check=True).stdout.strip()
        quelle.append((z, b))
    else:
        out = subprocess.run(["git", "-C", src, "ls-tree", "-r", "-z", f"{sha}:{q}"], capture_output=True, check=True).stdout
        for e in out.split(b"\0"):
            if e:
                meta, pfad = e.split(b"\t", 1)
                if meta.split()[1] == b"blob":
                    quelle.append((z + "/" + pfad.decode("utf-8", "surrogateescape"), meta.split()[2].decode()))
p = subprocess.Popen(["git", "-C", src, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
q_sum, z_sum, fehlt = {}, {}, []
for pfad, b in quelle:
    p.stdin.write((b + "\n").encode()); p.stdin.flush()
    n = int(p.stdout.readline().split()[2]); daten = p.stdout.read(n); p.stdout.read(1)
    q_sum[pfad] = hashlib.sha256(daten).hexdigest()
    f = os.path.join(ziel, pfad)
    if not os.path.isfile(f):
        fehlt.append(pfad)
        continue
    with open(f, "rb") as fh:
        z_sum[pfad] = hashlib.sha256(fh.read()).hexdigest()
p.stdin.close(); p.wait()
anders = sorted(k for k in q_sum if z_sum.get(k) != q_sum[k])
with open(os.path.join(tmp, "quelle.sort"), "w", encoding="utf-8") as f:
    for k in sorted(q_sum):
        f.write(f"{q_sum[k]}  {k}\n")
if fehlt or anders:
    print(f"UMZUG FEHLER: {len(fehlt)} fehlen, {len(anders)} anders, z. B. {(fehlt + anders)[:5]}", file=sys.stderr)
    sys.exit(1)
PY
mkdir -p "$ZIEL/umzug"
cp "$TMP/quelle.sort" "$ZIEL/umzug/pruefsummen-$SHA.txt"
echo "UMZUG OK $(wc -l < "$TMP/quelle.sort") Dateien (Stand $SHA) -> $ZIEL/umzug/pruefsummen-$SHA.txt"
