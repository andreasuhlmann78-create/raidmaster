#!/bin/bash
# ThreatSentinel veröffentlichen (DL-ABN 27.11.: NUR announce/ = Discord-Testversion; download/ erst nach Annahme mit freigeben.sh)
# publish.sh <neu> <alt> <announce.md> "<Commit-Nachricht>"   (<alt> wird nicht mehr gebraucht)
set -e
NEU="$1"; ALT="$2"; ANN="$3"; MSG="$4"
R="${TS_REPO:-$(cd "$(dirname "$0")/../../.." && pwd)}"
B="${TS_BUILD:-$HOME/build/v245}"
D="${TS_WORK:-$HOME/werkzeug}"; mkdir -p "$D"
cd "$R"
git fetch -q
git pull -q --rebase
# höchste veröffentlichte Version prüfen
if ls announce | grep -q "threatsentinel-$NEU\.md"; then echo "schon veröffentlicht: $NEU"; exit 1; fi
grep -q "^## Version: $NEU" "$B/ThreatSentinel/ThreatSentinel.toc" || { echo "Version in .toc nicht angepasst"; exit 1; }
grep -q "^ns.version = \"$NEU\"" "$B/ThreatSentinel/Core.lua" || { echo "Version in Core.lua nicht angepasst"; exit 1; }
Z="$D/ThreatSentinel-$NEU.zip"
rm -f "$Z"
(cd "$B" && zip -qr -X "$Z" ThreatSentinel)
python3 addon-check/addon_check.py "$Z" > "$D/check-$NEU.txt" 2>&1 || true
grep -E "^## " "$D/check-$NEU.txt" | head -5
if ! grep -q "^## ThreatSentinel-$NEU.zip: OK" "$D/check-$NEU.txt"; then echo "PRUEFUNG FEHLER – nicht veröffentlicht"; exit 1; fi
cp "$ANN" "announce/threatsentinel__threatsentinel-$NEU.md"
cp "$Z" "announce/threatsentinel__threatsentinel-$NEU.ThreatSentinel.zip"
md5sum "announce/threatsentinel__threatsentinel-$NEU.ThreatSentinel.zip"
git add "announce/threatsentinel__threatsentinel-$NEU.md" "announce/threatsentinel__threatsentinel-$NEU.ThreatSentinel.zip"
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: ${TS_SESSION:-}"
for i in 1 2 3; do
  if git push -q; then break; fi
  git pull -q --rebase
done
git fetch -q
git log --oneline -1
git show origin/main:announce/threatsentinel__threatsentinel-$NEU.ThreatSentinel.zip | cmp - "$Z" && echo "ANGEKOMMEN $NEU (announce/)"
