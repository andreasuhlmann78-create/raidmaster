@echo off
title GoldSentinel - Archiv einrichten oder Schluessel tauschen
cd /d "%~dp0"
rem ab 2.3.47 (ARCHIV-UPLOADER1): Schluessel fuer das private Archiv-Repo pruefen (Zugriff, privat, Schreiben) und erst dann speichern
where py >nul 2>nul
if not errorlevel 1 (py -3 uploader.py --archiv-einrichten) else (python uploader.py --archiv-einrichten)
