# Stand 04.12.2026 19:00 · Version 0.65.557 veröffentlicht und abgenommen (18:30) · Selbstlauf-Ende 19:00 – ANGEHALTEN

## Gerade in Arbeit
- Nichts. Selbstlauf 14:20–19:00 beendet (Auftrag Nutzer 14:17): 548–557 veröffentlicht, alle abgenommen.
- Entwurf (NICHT veröffentlicht): SA10 "Markt-Angaben und Vollscan-Fähigkeit messen" (nur lesen) in AutoTest.lua, Zweig ahs-entwurf-sa10
  im Code-Repo (1 Commit auf main 0.65.557). Nachbau deDE: s497 PASS mit SA10. Erlaubt laut Abnahme Plan 18:40 ("darf vorbereitet werden").

## Nächste Schritte (Reihenfolge)
1. Beim Start: git pull, offen-ahsentinel.txt, Entscheide des Nutzers zu MARKT-OHNE-UPLOADER (a/b/c) und MARKT-ALLE lesen.
2. SA10 fertig machen: Test (eigenes Szenario, 12 Sprachen, Gegenprobe 557), s497/s498-Schleifen auf SA10 erweitern, FULL, als 0.65.558.
3. Markt-Kennung (MARKT-ALLE Schritt 1) erst nach Plan RaidMaster festlegen (gleiche Kennung) – nichts vorher umbauen.
4. s448_remember1_messung im nächsten FULL beobachten (1× rot im FULL 557, Wiederholungen grün, Ursache nicht belegt).
5. Gesperrt/wartet: B2, F2, B11, GEHIRN-PLUS (AUSWERTUNG1 Teil 2), LECK1 b (Upload).

## Offen beim Nutzer
- MARKT-OHNE-UPLOADER (gefragt 19:05 vom Supervisor): (a) AHledgerAPI nutzen? (b) eigene Forever-Scans mitliefern? (c) W4 Blizzard-Daten im Zip?
- B2. Im Spiel: "Test" -> SA8 soll grün sein (557).

## Entscheide des Nutzers seit letztem Stand
- keine neuen seit 17:40 (MARKT-OHNE-UPLOADER, Plan abgelegt 17:56, angenommen 18:40).

## Wichtig zu wissen
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
- Release-Workflow läuft nur bei Push auf main mit geänderter AHSentinel.toc – Entwurfs-Zweige lösen nichts aus.
