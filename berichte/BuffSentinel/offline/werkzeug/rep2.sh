#!/bin/bash
# Bericht: rep2.sh <thema> "<Commit-Text>" < Text
R=/home/claude/raidmaster; cd $R; git pull --rebase -q
F=berichte/BuffSentinel/$(TZ=Europe/Zurich date +%Y-%m-%d-%H%M)-$1.txt
cat > $F
git add $F; git commit -qm "$2

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_017NqTqjMxfL2bqURzLxdMRw"
git push -q; git fetch -q; git show origin/main:$F | head -1 >/dev/null && git status -sb | head -1 && echo "bericht-ok $F"
