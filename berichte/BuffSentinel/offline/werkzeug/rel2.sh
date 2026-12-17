#!/bin/bash
# BuffSentinel veröffentlichen: rel2.sh <alt> <neu> "<Commit-Text>"  (Eingaben: $S/en.md, $S/de.md, $S/ann.md)
set -e
S=/home/claude/scratch
OLD=$1; NEW=$2; MSG=$3; SRC=/home/claude/BuffSentinel; R=/home/claude/raidmaster
cd $R; git pull --rebase -q
Z=announce/buffsentinel__buffsentinel-$NEW.BuffSentinel.zip   # DL-ABN 27.11.: neue Version zuerst NUR nach announce/ (Anhang)
[ -e download/BuffSentinel-$NEW.zip -o -e $Z ] && { echo "Version $NEW gibt es schon"; exit 1; }
grep -q "## Version: $OLD" $SRC/BuffSentinel.toc || { echo "toc nicht $OLD"; exit 1; }
sed -i "s/## Version: $OLD/## Version: $NEW/" $SRC/BuffSentinel.toc
sed -i "s/^BS.version        = \"$OLD\"/BS.version        = \"$NEW\"/" $SRC/Core.lua
grep -q "BS.version        = \"$NEW\"" $SRC/Core.lua || { echo "Core-Version nicht gesetzt"; exit 1; }
python3 - "$SRC" "$S" "$NEW" <<'P'
import sys
src,s=sys.argv[1],sys.argv[2]
for cl,inp in (("CHANGELOG.md","en.md"),("CHANGELOG.de.md","de.md")):
    p=f"{src}/{cl}"; t=open(p,encoding='utf-8').read(); add=open(f"{s}/{inp}",encoding='utf-8').read().strip()
    if not add.startswith("## "): add="## "+sys.argv[3]+"\n"+add      # 17.12.: Überschrift fehlte in 0.9.112/0.9.113
    add+="\n\n"
    assert "\n## "+sys.argv[3]+"\n" not in "\n"+t, "Version steht schon im CHANGELOG"
    i=t.index("\n## "); t=t[:i+1]+add+t[i+1:]; open(p,'w',encoding='utf-8').write(t)
P
cd /home/claude; rm -f $S/new.zip; zip -qr -X $S/new.zip BuffSentinel -x "*.DS_Store"
OLDZ=$R/download/BuffSentinel-$OLD.zip; [ -e $OLDZ ] || OLDZ=$R/announce/buffsentinel__buffsentinel-$OLD.BuffSentinel.zip
diff <(unzip -Z1 $OLDZ | sort) <(unzip -Z1 $S/new.zip | sort) && echo "dateien-gleich" || echo "DATEILISTE GEÄNDERT (oben)"
cp $S/new.zip $R/$Z
rm -rf $S/uzip; mkdir $S/uzip; unzip -q $S/new.zip -d $S/uzip
cd $R/berichte/BuffSentinel/offline; res=""
for fl in forever era tbc retail; do for lc in enUS deDE; do
  r=$(BS_ROOT=$S/uzip/BuffSentinel/ BS_FLAVOR=$fl BS_LOCALE=$lc timeout 300 python3 $S/test/off.py run_offline.lua 2>&1 | grep -o "RESULT [A-Z]*" | cut -d' ' -f2); res="$res $fl/$lc:$r"
done; done; echo "$res"
echo "$res" | grep -q "FAIL\|: \|:$" && { echo "NACHBAU NICHT OK – nichts veröffentlicht"; rm -f $R/$Z; exit 1; }
cd $R; python3 addon-check/addon_check.py $Z > $S/check.txt 2>&1; grep "^## " $S/check.txt
grep -q "FEHLER\*\*" $S/check.txt && { echo "ADDON_CHECK FEHLER – nichts veröffentlicht"; rm -f $Z; exit 1; }
cp $S/ann.md announce/buffsentinel__buffsentinel-$NEW.md
git add $Z announce/buffsentinel__buffsentinel-$NEW.md
md5sum $Z
# download/ erst nach Annahme: prom.sh <Version>
git diff --cached --name-status | grep -q "^D.*announce/" && { echo "LÖSCHUNG in announce/ – Abbruch"; exit 1; }
git commit -qm "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_017NqTqjMxfL2bqURzLxdMRw"
git pull --rebase -q; git push -q; git fetch -q
git ls-tree origin/main $Z | grep -q zip && git show origin/main:announce/buffsentinel__buffsentinel-$NEW.md | head -1 && git status -sb | head -1 && echo PUSHED
