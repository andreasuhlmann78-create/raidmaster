#!/bin/bash
# DL-ABN: angenommene Version nach download/: prom.sh <Version>  (nur wenn offen-buffsentinel.txt "ANGENOMMEN" für genau diese Version nennt)
set -e
V=$1; R=/home/claude/raidmaster; cd $R; git pull --rebase -q
Z=announce/buffsentinel__buffsentinel-$V.BuffSentinel.zip
[ -e $Z ] || { echo "kein Anhang $Z"; exit 1; }
grep -E "PRÜFUNG SUPERVISOR.*(BuffSentinel )?$V[^0-9].*ANGENOMMEN|$V .*ANGENOMMEN|$V[^0-9][^\n]*ANGENOMMEN" auftraege/BuffSentinel/offen-buffsentinel.txt | head -2 || true
python3 -c "import re,sys;t=open('auftraege/BuffSentinel/offen-buffsentinel.txt').read();sys.exit(0 if re.search(re.escape(sys.argv[1])+r'[^0-9][^>]{0,400}?ANGENOMMEN',t) else 1)" "$V" || { echo "NICHT ANGENOMMEN – nichts nach download/"; exit 1; }   # auch über Zeilenumbruch (22:20)
cp $Z download/BuffSentinel-$V.zip
[ "$(md5sum < $Z)" = "$(md5sum < download/BuffSentinel-$V.zip)" ] || { echo "md5 ungleich"; exit 1; }
for z in download/BuffSentinel-*.zip; do if [ "$z" != "download/BuffSentinel-$V.zip" ]; then git rm -q "$z"; fi; done
sed -i -E "s#BuffSentinel-[0-9.]+\.zip#BuffSentinel-$V.zip#g" README.md
python3 addon-check/addon_check.py download/BuffSentinel-$V.zip | grep "^## "
git add download/BuffSentinel-$V.zip README.md
git commit -qm "BuffSentinel $V nach download/ (vom Supervisor angenommen, DL-ABN; md5 $(md5sum < $Z | cut -c1-32))

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_017NqTqjMxfL2bqURzLxdMRw"
git pull --rebase -q; git push -q; git fetch -q
git ls-tree origin/main download/ | grep Buff; md5sum $Z; git status -sb | head -1
