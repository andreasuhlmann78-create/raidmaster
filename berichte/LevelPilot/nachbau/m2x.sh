#!/bin/bash
# $1 = Name
cd /home/claude/nb
BRAKE=1 FOREVER=1 LVL=10 MAP=1458 PX=64 PY=40 WORLDHOOK=/home/claude/raidmaster/berichte/LevelPilot/offline/lua/sim/kartenrahmen_hook.lua KARTENRAHMEN=/home/claude/raidmaster/berichte/LevelPilot/offline/lua/sim/kartenrahmen_forever.lua SVACC=/home/claude/lpdaten-2811a/LevelPilot.lua PACKDIR=/home/claude/lp31238/LevelPilot_Data GSOUT=/home/claude/nb/$1.out ./lua51 test40n.lua ${LPDIR:-/home/claude/lp31238/LevelPilot} 0 Scourge PRIEST Horde > /home/claude/nb/$1.log 2>&1
grep -a '^Takt\|Abgabe nicht möglich, Stellen\|FEHLER\]\|^== ' /home/claude/nb/$1.log | cut -c1-700
