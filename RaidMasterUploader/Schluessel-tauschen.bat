@echo off
title GoldSentinel - Schluessel fuer das Daten-Repo tauschen
cd /d "%~dp0"
rem ab 2.3.45: neuen Schluessel pruefen (Zugriff, privat, Schreiben) und erst dann den alten ersetzen
where py >nul 2>nul
if not errorlevel 1 (py -3 uploader.py --schluessel-tauschen) else (python uploader.py --schluessel-tauschen)
