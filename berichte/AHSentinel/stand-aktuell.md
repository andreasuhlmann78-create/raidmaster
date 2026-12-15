# Stand 15.12.2026 08:59 · Version 0.65.731 veröffentlicht (H37c, Discord) · CurseForge = 0.65.717 · s42 grün in 12 Sprachen
## Gerade in Arbeit
- 05:22 Entscheid Nutzer: ohne Pause durcharbeiten (dem Supervisor mitgeteilt). 718 = H36 angenommen 05:04. 719 = H37 angenommen 05:46 (+ Freigabe H37c). 720 = H35 (Sniper-Messung nach Pause). Jetzt: H39 in Teilen je Ursache – 720 angenommen 06:17. 721 = T215 (frFR/itIT/ruRU "Entzaubern: unsicher" einheitlich, veröffentlicht), 722 = T218, 723 = T920, 724 = T940, 725 = T778, 726 = T248, 727 = T435, 728 = T378, 729 = Wortzählung zh, 730 = T753 -> H39 komplett (Abschlusslauf: 12/12 grün, itIT-Zeitgrenze 1× unter Last); 731 = H37c (Ware angekommen, alte mix-Buchungen); dann übrige H-Punkte (H5, H6, H7, H8, H10, H14–H19, H24–H28); 727 T435, 728 T378, 729 Wortzählung zh, dann T753; danach H37c. s42-Stand 720: frFR T215+T778, itIT T215+T920, ruRU T215+T218, zhCN T218+T248, koKR grün. Heartbeat-Push ≤ 25 Min., damit die Cloud-Wecker nicht parallel arbeiten.
- 15.12.: 717 auf CurseForge (Supervisor bestätigt 04:41). 718 = H36 (Vorschau = Übernahme, zurück mit dn/dk). Cloud-Wecker (Nutzer 04:44): "AHS-Arbeit" trig_01S9nyuZTainWuiaiQQRtCdY :22, "AHS-Arbeit Sicherheit" trig_01H71wVUodEinbzHbbApk6gp :52, beide Cloud, Laptop-Wecker gelöscht. Weiter: H37, H35, H39 (s42 12 Sprachen, keine Release-Bedingung), dann übrige H.
- Live-Prüfung 699 (Supervisor 19:05): Aufträge H1–H11, Freigabe sensible Dateien mit Vorsicht (Nutzer 19:00). H1 = 700, H2+H11 = 701 (Faktor hochgerechnet ×1,087 belegt), H3 = 702, H4 = 703 (700–702 angenommen), H13 = 704 (703–704 angenommen), H20 = 705, H21 = 706, H22 = 707, H23 = 708, H32 = 709, H31 = Befund 21:45 (im Upload frisch, Messbefehl folgt). H29 = 710 (707–709 angenommen 22:03). H30 = 711. H12 = 712, H30b = 713, H34 = 714, H33 = Test (s700), preisquelle = 715 (713 angenommen 00:21). H38 = 716, T647 nach Freigabe (s272 SIM_ONLY + s727), 717 = OVF1 TooltipLive + RELEASE-KANDIDAT (754/754 PASS). Frage an Supervisor: s42 in 12 Sprachen rot seit 665 (H39?). Wartet auf RELEASE FREI SUPERVISOR 0.65.717 -> dann Release-Kandidat (voller Testlauf, Notizen-Entwurf); CurseForge erst nach 'RELEASE FREI SUPERVISOR'. Danach: H5, H6, H7, H8, H10, H11b, H12, H14, H15, H16, H17, H18, H19, H24, H25–H28, dann ältere offene, dann Masterplan. Qualitätsregeln 20:52 (ein Punkt je Version, gezielte Tests). Wecker: nur noch Cloud (AHS-Arbeit :22, Sicherheit :52).
- Supervisor angenommen bis 0.65.698; 699 zur Prüfung. Wecker (Auftrag 06:14) prüft das Repo weiter, nach jedem Wecken neu setzen.
## Nächste Schritte (Reihenfolge)
1. Neue Aufträge in auftraege/AHSentinel/offen-ahsentinel.txt sofort umsetzen (HOCH vor allem).
2. Antworten des Nutzers (20:50/20:51) sind da: Zielzähler = Variante B -> H29; /ahs fehlbestand de übernehmen -> H30 (nach H29).
3. Nach Spieltest/Upload: Spieltest-Listen 0950 (1–15) + 1541 (16–35) auswerten; Messzeilen FARM-EP, AHLEDGER-API, HAENDLERPREIS-PRUEF, BEUTE-DE.
4. Masterplan Schritt 2 Rest (T459/SP1/SN-LAG2) braucht einen Vollscan im Upload; danach Abnahme-Runde 0.66.0 (Bedingungen im Bericht 1541).
5. Daten-abhängig: R8 (ab ~26.12.), G10 Eichung (≥ 30 Fälle), R5/R6/B11 nach Beleg.
## Offen beim Nutzer
- Frage 19:45 (Bericht 701): unter 10 Messungen reine Tabelle (K1) oder Hochrechnung ×f (MR1-V) behalten?
- Frage 13:13 (Bericht 691) Zielzähler beim Neusetzen: (a) nur Stückzahl oder (b) Stückzahl + Gold übernehmen?
- Frage 13:48 (Bericht 692) Korrektur der Altfälle doppelte Entzauber-Beute nach Vorschau bauen (Einstand zurück ins Lager)?
- CurseForge = 0.65.717 (download/), nächster nur nach RELEASE FREI SUPERVISOR.
- Offene Entscheide Masterplan (kein Bau ohne Freigabe): F2 AHledger-Absatz als Hauptwert, W4, "kleine KI", 8i Kelly, I3/I4/I6, Wächter-Training.
## Entscheide des Nutzers seit letztem Stand
- 15.12. 05:22: "Weiter arbeiten ohne Pause" – dem Supervisor mitteilen. 04:44: Wecker in der Cloud (umgesetzt).
- keine neuen seit 09:25 (09:12 A1 frei, 09:20 K1c + Reihenfolge, 09:25 nur über Repo).
## Wichtig zu wissen
- 692: Entzauber-Beute kam doppelt (DE_LOOT + Beute-Meldung) -> verrechnet (BK:NoteDELoot/DEChatMatch), Sperre CorrectStock 60 s; nur ausserhalb Testroutine.
- 693: FS.IDLE_S/BK.FARM_IDLE_S 1800, FS.PAUSE_END_S 1800 (Ende beim letzten Ereignis). Leiste 6 Teile (5 = EP/Std).
- 696: TT:SaleBase = Marktwert, tieferes Angebot gilt; ohne Marktwert kein AH-Vergleich.
- 697: A.MARKET_BREAK (40 Dunkelmond-Items) ab 09.12.2026 00:00 UTC – wirkt bis 23.12.
- 698: saleObs.times "t;o;vt;et;ar" (res-Format bleibt, Schiedsrichter-Regex). 699: A.VENDOR_PROBE 18 Items, Zeile HAENDLERPREIS-PRUEF.
- Daten-Repo: /home/claude/goldsentinel-daten (Zweig sicherung), Uploads je Rechner/Konto; nie Namen in Berichte.
- Release-Ablauf: pub.sh nur announce/; Tests tests/wowsim/scenarios_new.lua (Zweig ahs-tests-vorab); Testlisten /tmp/claude-0/gb/*.txt.
- Flakes: s4_craft_panel, s88 (Parallel-Lauf), s271d_b nur über run_all.
