## AHSentinel 0.65.612

(enthält auch 0.65.611 / includes 0.65.611)

**Deutsch**
- Markt › Flippen: Solange der Weg Flippen noch lernt (zu wenig eigene Fälle), schlägt die Liste keinen Kauf mehr vor. Die Zeilen heissen „Beobachten: …“, der Knopf zeigt nur noch „Details“.
- Markt › Unter Ø30: Liegen deine eigenen Preise der letzten 7 Tage selbst schon so tief, fehlt das Item in der Liste. Dann passt der 30-Tage-Schnitt von AHledger nicht zum Markt; es ist kein Schnäppchen.
- Buchhaltung, Tagesbilanz: Alte, längst abgeholte Verkäufe, die beim Abgleich mit dem Briefkasten als „abgeholt“ markiert wurden, zählen nicht mehr als Gold am Tag der Markierung. Am 06.12. erschienen so 185g „gebucht“, ohne dass Gold floss.
- Buchhaltung: Ein Handel mit Spielern ohne Ware gegen Gold (nur Gold, Tausch) zählt als Gold ausserhalb des Handels. Die Tagesbilanz geht damit auf.
- Buchhaltung: Die Rechnung „Gewinn = Erlös − eingesetzt − …“ im Tooltip nennt jetzt auch die Entzauber-Ausbeute, sodass die Zahlen aufgehen.
- Preisverlauf-Fenster: Die Item-Liste baut sich mit Suchtext in kleineren Schritten auf (weniger Ruckeln).
- Entzaubern: Geteilte Entzauber-Ergebnisse eines Mitspieler-Kontos gingen beim /reload verloren (an ihrer Stelle blieb eine alte Kopie). Behoben – sie bleiben erhalten und kommen mit der nächsten Sendung wieder vollständig an.
- Test- und Entwicklerbefehle melden ohne Entwicklermodus jetzt „Nur im Entwicklermodus – einschalten mit /ahs entwickler an“ (vorher irreführend „gehört zum Testmodus“).
- Fusszeile: „Empfangen: … Daten“ heisst jetzt „Preise empfangen: …“ – gezählt werden übernommene Preise anderer Spieler, nicht alle Sendungen.
- Trend aus AHledger: Weicht der 7-Tage-Schnitt von AHledger mehr als 1,5-fach von deinem eigenen Marktwert ab (Ausreisser), steht „AHledger-Schnitt unzuverlässig (Ausreisser)“ statt einer Trend-Aussage.
- Kaufen › Schnäppchen: „Stand: Scan vor …“ überdeckt die Seiten-Leiste nicht mehr; Beträge bis 99g 99s 99c passen in die Zahlen-Spalten.
- Kauf-Vorschläge (Markt › Flippen, Heute, Details, „Lohnt bis“): kein Kauf-Vorschlag mehr, dessen Wiederverkaufspreis nur aus AHledger kommt. Ohne deinen eigenen Marktwert gibt es keinen Vorschlag; mit ihm darf AHledger den Wiederverkaufspreis nur senken (vorsichtiger).
- Nach einem /reload nach einem fertigen Vollscan stand in der Fusszeile „letzter Scan vor 22 Std. (letzter Versuch ohne Antwort …)“: der fertige Scan galt als unterbrochener Versuch und „letzter Scan“ wurde zurückgesetzt. Behoben – ein fertiger Scan bleibt der letzte Scan.
- Markt › Unter Ø30: Ein jetzt-Preis unter 10 % des 30-Tage-Schnitts ist ein Lockangebot, kein Marktpreis, und steht nicht mehr in der Liste. Jede Zeile nennt jetzt, woher der jetzt-Preis kommt („eigener Scan vor …“); das AHledger-Datum gehört zum 30-Tage-Schnitt.
- Aktualisieren: „Stand hh:mm“ zeigt die Zeit, zu der die Ansicht wirklich fertig neu gerechnet ist (auch nach einem Klick). Nach einem Scan rechnet die sichtbare Markt-Ansicht selbst neu. „Wird berechnet …“ zeigt nach 20 Sekunden, wie lange es schon läuft, und nennt den Grund, wenn der Ruhemodus des Snipers Hintergrund-Rechnungen pausiert. Jedes Aktualisieren steht im Diagnose-Protokoll.
- Lua-Fehler „attempt to perform arithmetic/compare on a secret number value“ im Item-Tooltip (WoW Forever schützt manche Werte der spieleigenen Tooltip-Zeilen): solche Werte werden jetzt ausgelassen. Diese Fehler konnten auch andere Addons stören.
- „Entzaubern lohnt: 1 Teil …“ statt „1 Teile“.
- Selbsttest: Daten anderer Spieler, die während des Abschlusses des Selbsttests ankommen, werden zurückgehalten und danach angewendet (vorher konnten sie geteilte Entzauber-Daten verändern).
- Buchhaltung: Der Tooltip „Gewinn“ nennt die Basis der Rendite („Rendite = Gewinn aus Ware mit Einkauf ÷ Eingesetzt, ohne Herkunft unbekannt und Gefarmtes“).

**English**
- Market › Flip: while the flip path is still learning (too few own cases), the list no longer suggests buying. Rows read "Watch: …" and the button only shows "Details".
- Market › Under Ø30: if your own prices of the last 7 days are already that low, the item is left out. In that case AHledger's 30-day average does not match the market; it is not a bargain.
- Bookkeeping, daily balance: old sales that were collected long ago and only marked as "collected" when the mailbox was checked no longer count as gold on the day of the marking. On 06.12. this showed 185g "booked" without any gold flow.
- Bookkeeping: a trade with players that is not goods for gold (gold only, swap) counts as gold outside trading. The daily balance now adds up.
- Bookkeeping: the "Profit = revenue − invested − …" line in the tooltip now also names the disenchant yield, so the numbers add up.
- Price history window: the item list with search text is built in smaller steps (less stutter).
- Disenchanting: shared disenchant results of another player's account were lost on /reload (an old copy stayed instead). Fixed – they are kept and come back complete with the next transmission.
- Test and developer commands without developer mode now say "Developer mode only – turn it on with /ahs entwickler an" (previously the misleading "belongs to test mode").
- Footer: "Received: … data" now reads "Prices received: …" – it counts accepted prices from other players, not all transmissions.
- Trend from AHledger: if AHledger's 7-day average differs from your own market value by more than 1.5 times (outliers), it shows "AHledger average unreliable (outliers)" instead of a trend.
- Buy › Bargains: "As of: scan …" no longer covers the page bar; amounts up to 99g 99s 99c fit into the number columns.
- Buy suggestions (Market › Flip, Today, details, "worth up to"): no buy suggestion any more whose resale price comes only from AHledger. Without your own market value there is no suggestion; with it, AHledger may only lower the resale price (more careful).
- After a /reload following a finished full scan, the footer showed "last scan 22 h ago (last attempt without answer …)": the finished scan was treated as an interrupted attempt and "last scan" was set back. Fixed – a finished scan stays the last scan.
- Market › Under Ø30: a "now" price below 10 % of the 30-day average is a bait offer, not a market price, and no longer appears in the list. Each row now says where the "now" price comes from ("own scan … ago"); the AHledger date belongs to the 30-day average.
- Refresh: "As of hh:mm" shows the time when the view has really finished recalculating (also after a click). After a scan the visible market view recalculates by itself. "Calculating …" shows after 20 seconds how long it has been running and, if the sniper's quiet mode pauses background work, says so. Each refresh is written to the diagnostics log.
- Lua errors "attempt to perform arithmetic/compare on a secret number value" in the item tooltip (WoW Forever protects some values of the game's own tooltip lines): such values are now skipped. These errors could also taint other addons.
- "Worth disenchanting: 1 piece …" instead of "1 pieces".
- Self-test: data from other players that arrives while the self-test is finishing is now held back and applied afterwards (before, it could change shared disenchanting data).
- Accounting: the profit tooltip names the basis of the return ("return = profit from goods with a purchase ÷ invested, without unknown origin and farmed goods").
