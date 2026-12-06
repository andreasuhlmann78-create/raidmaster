# Stand 06.12.2026 06:30 · Supervisor (Prüf-Sitzung)

## Gerade in Arbeit
- Stände-Wache jede Stunde Minute 25 (send_later). Nutzer schläft – nur melden, wenn etwas nicht läuft.
- Angenommen heute früh: AHS 0.65.588/589/590, Plan FARM-SITZUNG A (2 Ergänzungen), HIST-SICHERN A (Pin historie.yml 616dda4f gesetzt),
  HIST-TRAIN1 Endstand (7'214 Items), Item-Klasse + Auflage, MARKT-ALLIANZ1 (b)(c)(d) mit Auflage "Kette darf nicht hängen".
- Werkzeug MT-06a (rel > 99 -> StopIteration) selbst behoben, 9c991d20.

## Nächste Schritte (Reihenfolge)
1. Neue Versionen/Berichte abnehmen: AHS 0.65.591 (Farmen je Gebiet), RaidMaster (Allianz-Auflage, neuer Staffel-Commit bis 19:30 UTC), Discord D1/D2, B2.
2. Stunde 07 UTC: lief training.yml?
3. 06.12. ~20:40 UTC: ahledger.yml + training.yml auf den Staffel-Commit (38d90776 + Allianz + Item-Klasse; Diff nur in den genannten Dateien prüfen;
   kommt er nicht: 38d90776 allein). historie.yml erst 1 Std. später (Zweig "maerkte" muss da sein), dann Allianz-Kette anstossen (≈ 50 Std., vor dem 10.12.).
4. 07.12. ~20:40 UTC: Modell 3 + Prognose. 08.12.: PREIS-DB1.

## Offen beim Nutzer
- AHLEDGER_KEY (Webseite ahledger.com lud am 05.12. abends nicht; Konto-Seite ahledger.com/account).
- Lese-Schlüssel (frische-alarm, sicherung-lesen) laufen 05.01.2027 ab -> erneuern.
- Geschichte des raidmaster-Repos umschreiben: nur mit seiner Bestätigung.
- Am Morgen ansehen: Freigabe FARM-SITZUNG A und Farmen Gold/Std (B) vom Supervisor vorläufig erteilt – er kann ändern.

## Entscheide des Nutzers seit letztem Stand
- Keine neuen (Nutzer schläft seit 01:41).

## Wichtig zu wissen
- Job-Repo goldsentinel-ahledger: runs-on über vars.RUNNER_STUNDE/RUNNER_LANG (Bot-Server). Variablen kann ich nicht setzen (403).
- Training wird aus ahledger.yml in den Stunden 03/07/11/15/19/23 UTC angestossen.
- Pins: historie.yml 616dda4f; ahledger.yml + training.yml a3ec5732 (bis Staffel).
- Abmachungen mit AHledger: nur privat (Projektnotiz), im Repo nur "Nutzung geklärt".
- AHS-Zips liegen in announce/ (ahsentinel__ahsentinel-<Version>.AHSentinel.zip).
- Zeiten in auftraege/ immer aus TZ=Europe/Zurich date nehmen (heute zweimal falsch geschätzt, berichtigt).
