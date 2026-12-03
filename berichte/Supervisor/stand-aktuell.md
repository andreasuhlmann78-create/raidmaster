# Stand Supervisor (Prüf-Sitzung)

## Stand 03.12.2026 16:54 · AHS 0.65.532 abgenommen (CF = 0.65.486) · Uploader 2.3.36 angenommen (main 2.3.35, ff ausstehend) · LP 3.13.36

## Gerade in Arbeit
- AHS arbeitet durch bis 04.12. 06:15 (Entscheid 15:59). Erwartet: 0.65.533 BUY-QUAL2, 0.65.534 UI_Watcher 440->425 (NUR diese Zahl), dann L1-Zähler.
- Wecker send_later alle 30 Min.; letzte Runde ca. 06:15 -> stand neu + Zusammenfassung an den Nutzer.
- NEU (Entscheid 16:54): Uploader aller Rechner + AHledger-Teilen überwachen – jede Runde `python3 /home/claude/rechner_stand.py`
  (liest stand.json + Zweig "ahledger" im Daten-Repo; nur Rechner-Nr., keine Namen). Auffälliges dem Nutzer melden.

## Nächste Schritte (Reihenfolge)
1. Jede Runde: AHS-Versionen prüfen (md5, diff, SN-cmp, Test + Gegenprobe, Ausgabe gleich, addon_check), Uploader-Überwachung.
2. Uploader 2.3.36 auf main bestätigen (md5 66bfcd80…), dann im Feld: PC (heute Abend) Zeile "über öffentlichen Namensdienst abgerufen".
3. AHS: BUY-QUAL2, UI_Watcher-Zahl, L1-Zähler, offene Befunde (POST-HINW1, Hand-OK sichtbar), danach Masterplan.
4. RaidMaster offen: UP-UPD-NETZ erledigt in 2.3.35; Feldbelege 502->base_tree und erste echte Teilung ausstehend.

## Offen beim Nutzer
- 04.12. am Rechner: Job-Repo für UP-FREMD-ZENTRAL (Weg B) nach Anleitung von RaidMaster anlegen, Schlüssel als Geheimnis, "Run workflow" (Testlauf). Nutzer erst morgen am Rechner (19:55).
- 04.12. ab ca. 06:15 Laptop (Swisscom-Hotspot): Uploader-Fenster zeigen – übernimmt er die geteilte Tabelle oder holt er selbst über DoH? (Feldbeleg DoH am Laptop fehlt noch). PC 18:16 übernommen, 502->base_tree belegt.
- PC zu Hause: Uploader starten (2.3.32 -> 2.3.36), Bild vom Fenster (AHledger-Weg), danach /reload, Tooltip "Marktwert (AHledger, …)".
- Offizier 2 (Rechner 1, 2.3.30, letzte Lieferung 30.11.): Uploader läuft nicht, obwohl er heute spielte – starten lassen.
- Spieltests 04.12.: Einkauf Rüstung ab Grün (0.65.530), 3 Vollscans in EINER Sitzung (LECK1 b), "Item #…" nach Login, Einzahlung beim Einstellen.

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md)
- 16:54 Uploader aller Rechner + AHledger-Teilen überwachen.
- 16:47 Swisscom-Umleitung von api.ahledger.com im Uploader umgehen (DoH nur für AHledger, Zertifikat geprüft) -> 2.3.36.
- 16:03 Freigabe UI_Watcher NUR 440->425; L1-Messweg "Zähler im Addon".
- 15:59 AHS durcharbeiten bis 04.12. 06:15. 15:38 AHledger-Tabelle gildenweit teilen (keine Mail an AHledger). 15:20 Teilen PC/Laptop.

## Wichtig zu wissen
- Laptop-Netzprobleme heute: (1) Router liess GitHub nicht durch (bis 15:06), (2) Swisscom-DNS leitet api.ahledger.com auf 195.186.4.216/217 um
  (Reset); über Cloudflare 162.159.140.98 sofort 200 OK – belegt mit curl am Laptop.
- Rechner-Zuordnung nur über Nummern (stand.json-Reihenfolge): 0 Laptop, 2 PC, 3 Offizier 1, 1 Offizier 2 (Zuordnung über Online-Zeiten, Verdacht).
- Heute abgenommen: AHS 0.65.522–0.65.532; Uploader 2.3.33–2.3.36. Befunde: BUY-QUAL2 (Wettlauf), DepositIsEstimate-Hinweis (NIEDRIG).
