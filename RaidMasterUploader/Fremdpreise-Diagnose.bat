@echo off
title GoldSentinel - Fremdpreise-Diagnose (AHledger)
cd /d "%~dp0"
rem UP-FREMD-URLERR (ab 2.3.33): ruft AHledger einmal ab und zeigt den Grund, wenn es nicht geht. Aendert nichts.
where py >nul 2>nul
if not errorlevel 1 (py -3 uploader.py --fremd-diagnose) else (python uploader.py --fremd-diagnose)
