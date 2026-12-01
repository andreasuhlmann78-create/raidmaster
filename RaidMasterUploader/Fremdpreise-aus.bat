@echo off
title GoldSentinel - Fremdpreise von AHledger fuer AHSentinel: AUS
cd /d "%~dp0"
rem UP-FREMD1 (ab 2.3.31): schaltet "fremdpreise" in uploader_config.json aus. Danach den Uploader neu starten.
where py >nul 2>nul
if not errorlevel 1 (py -3 uploader.py --fremdpreise aus) else (python uploader.py --fremdpreise aus)
