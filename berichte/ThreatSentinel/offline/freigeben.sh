#!/bin/bash
# DL-ABN: angenommene Version nach download/ (gleiche Zip wie announce/, md5), ältere ThreatSentinel-*.zip dort entfernen
# freigeben.sh <Version>   – NUR wenn in offen-threatsentinel.txt "ANGENOMMEN" für genau diese Version steht
set -e
V="$1"; R="${TS_REPO:-$(cd "$(dirname "$0")/../../.." && pwd)}"
cd "$R"; git pull -q --rebase
grep -q "ANGENOMMEN" <(grep -E "$V" auftraege/ThreatSentinel/offen-threatsentinel.txt) || { echo "keine Annahme für $V gefunden"; exit 1; }
A="announce/threatsentinel__threatsentinel-$V.ThreatSentinel.zip"
[ -e "$A" ] || { echo "$A fehlt"; exit 1; }
for f in download/ThreatSentinel-*.zip; do [ -e "$f" ] && [ "$f" != "download/ThreatSentinel-$V.zip" ] && git rm -q "$f"; done
cp "$A" "download/ThreatSentinel-$V.zip"
md5sum "$A" "download/ThreatSentinel-$V.zip"
sed -i -E "s/ThreatSentinel-[0-9.]+\.zip/ThreatSentinel-$V.zip/g" README.md
git add "download/ThreatSentinel-$V.zip" README.md
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "ThreatSentinel $V nach download/ (vom Supervisor angenommen, DL-ABN)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: ${TS_SESSION:-}"
for i in 1 2 3; do git push -q && break; git pull -q --rebase; done
git fetch -q; git show origin/main:download/ThreatSentinel-$V.zip | cmp - "$A" && echo "ANGEKOMMEN download/ThreatSentinel-$V.zip"
