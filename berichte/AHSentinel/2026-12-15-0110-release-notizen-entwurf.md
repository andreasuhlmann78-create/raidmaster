<!-- ENTWURF der Spieler-Notizen für CurseForge (Sammelupdate seit 0.65.665) – AHS 15.12., zur Prüfung durch den Supervisor. Version wird beim Kandidaten eingesetzt. -->
## AHSentinel 0.65.7xx – Sammelupdate seit 0.65.665 / Collected update since 0.65.665

> Beta-Version. Bitte melde Fehler in den Kommentaren auf CurseForge, am besten mit der Lua-Fehlermeldung und der WoW-Version.
> Beta version. Please report errors in the comments on CurseForge, ideally with the Lua error message and your WoW version.

### Deutsch

**Was du davon hast:** Der Sniper zeigt nur noch echte Treffer und zählt sie richtig, Tooltip und „lohnt bis“ rechnen vorsichtiger und nachvollziehbar, und die Buchhaltung bucht Entzauber-Beute nur noch einmal.

**Ihr habt gemeldet – erledigt:**
- **Farm-Leiste:** Sie heisst jetzt sichtbar „AHSentinel · Farmen live“. Das X blendet sie nur für diese Sitzung aus (steht im Tooltip). Dauerhaft aus: Rechtsklick auf die Leiste, Optionen › Anzeige & Tooltip oder `/ahs farmleiste aus`.
- **Preise neuer Tränke:** Wir haben die Preise der neuen Tränke und Elixiere geprüft – bei uns kommen sie frisch aus jedem Scan. Neu: `/ahs preisquelle <Item>` zeigt, woher ein Preis kommt und wie alt er ist. Siehst du alte Preise, gib bitte diesen Befehl ein und schreib uns das Ergebnis.

**Sniper**
- Keine falschen Treffer mehr: Beim Wechsel zwischen Zielen konnte das Spiel kurz Angebote eines anderen Items liefern (z. B. „Wollstoff für 40c“). Solche Zeilen werden verworfen.
- „Heute x Treffer“ zählt jedes Angebot einmal; die Chat-Zeile „Treffer: …“ kommt einmal je Angebot, auch wenn der Server eine Suche nicht beantwortet.
- Der Sniper merkt sich je Item deine letzten Einstellungen (Menge, Budget, Max, Filter) und trägt sie beim erneuten Setzen ein – im Sniper, aus dem Markt und vom Wächter. Der Max geht nie ohne deine Bestätigung über „lohnt bis“.
- Das Formular schlägt „lohnt bis“ als Max vor und warnt, wenn dein Max darüber liegt. Bei ausgeschaltetem Sniper zeigen alte Treffer „veraltet“.
- Höchstpreis prüft den Gesamtpreis eines Stapels (nie über Max × Menge).

**Geld-Eingabe**
- Ein Betrag mit doppelt getippter Einheit (z. B. „45c45c“) wird nicht mehr zusammengezählt – das Feld zeigt „Betrag unklar“, nichts wird mit einem falschen Betrag gesetzt.

**Tooltip und Entzaubern**
- Gewinn-Zeilen zeigen den Prozentsatz vom Kaufpreis; der Materialblock zeigt „Materialien − Gebühren = Wert“ – jede Zahl lässt sich nachrechnen.
- Ohne genug eigene Entzauberungen gilt die Tabelle – keine Hochrechnung nach oben mehr. „Lohnt bis“ ist dadurch vorsichtiger.
- Entzauberungen mit und ohne Salvager-Buff werden getrennt gezählt; die Kaufgrenze nutzt nur Werte ohne Buff. `/ahs salvager` ordnet alte Entzauberungen zu (Vorschau, dann „übernehmen“, mit Sicherung und „zurück“).
- Markt › Entzaubern legt kein Sniper-Ziel an, wenn die Materialpreise alt sind, und sagt, welches Material.
- Beim Öffnen des Auktionshauses holt AHSentinel die nötigen Materialpreise vorab.

**Buchhaltung**
- Entzauber-Beute wird nur noch einmal gebucht (vorher doppelt, danach als „Fehlbestand“ ausgebucht). Alte Fälle korrigiert `/ahs fehlbestand de übernehmen` (erst Vorschau mit `/ahs fehlbestand de`, mit Sicherung, `… zurück` macht es rückgängig). Gold und Gewinn bleiben gleich.
- Post-Rechnungen werden genauer dem richtigen Verkauf zugeordnet; Verkäufe bei offenem Auktionshaus werden nicht mehr als ganze Zeile gebucht.

**Farmen**
- Kurze Pausen (bis 30 Min.) zählen zur Farmzeit – Gold pro Stunde ist nicht mehr zu hoch.

**Einkauf und Markt**
- Entzauber-Schnäppchen: „Nächstes kaufen“ kauft nur, was die Liste zeigt; Stückzahlen je Stufe aus dem letzten Vollscan; die Kauf-Meldung nennt den erwarteten Gewinn.
- Markt: Rechtsklick öffnet das Item-Menü (Watchlist, Einkaufsliste, In den Sniper übernehmen).
- Dunkelmond-Karten und -Decks rechnen nur mit Preisen seit dem Hotfix (keine alten Preise mehr).

### English

**What you get:** the sniper shows only real hits and counts them correctly, the tooltip and "worth up to" calculate more carefully and traceably, and accounting books disenchant loot only once.

**You reported – done:**
- **Farming bar:** it now visibly says "AHSentinel · Farming live". The X only hides it for this session (said in the tooltip). Permanently off: right-click the bar, Options › Display & tooltip or `/ahs farmbar off`.
- **Prices of new potions:** we checked the prices of the new potions and elixirs – for us they come fresh from every scan. New: `/ahs pricesource <item>` shows where a price comes from and how old it is. If you see old prices, please run it and post the result.

**Sniper**
- No more wrong hits: when switching targets the game could briefly deliver offers of another item (e.g. "Wool Cloth for 40c"). Such rows are discarded.
- "Today x hits" counts each offer once; the chat line "Hit: …" appears once per offer, even when the server does not answer a search.
- The sniper remembers your last settings per item (quantity, budget, max, filters) and fills them in when you set the item again – in the sniper, from the market and from the watcher. The max never goes above "worth up to" without your confirmation.
- The form suggests "worth up to" as max and warns if your max is higher. With the sniper off, old hits show "stale".
- The max price checks a stack's total (never above max × quantity).

**Money input**
- An amount with a unit typed twice (e.g. "45c45c") is no longer added up – the field shows "amount unclear", nothing is set with a wrong amount.

**Tooltip and disenchanting**
- Profit lines show the percentage of the purchase price; the material block shows "materials − fees = value" – every number can be recalculated.
- Without enough own disenchants the table applies – no more extrapolation upwards. "Worth up to" is more careful.
- Disenchants with and without the Salvager buff are counted separately; the buy limit uses only values without buff. `/ahs salvager` assigns old disenchants (preview, then "apply", with backup and "undo").
- Market › Disenchant does not create a sniper target when the material prices are old, and says which material.
- When the auction house opens, AHSentinel fetches the needed material prices in advance.

**Accounting**
- Disenchant loot is booked only once (before twice, then written off as "missing"). Old cases are fixed with `/ahs shortage de apply` (preview first with `/ahs shortage de`, with backup, `… undo` reverts). Gold and profit stay the same.
- Mail invoices are matched to the right sale more precisely; sales with the auction house open are no longer booked as a whole row.

**Farming**
- Short breaks (up to 30 min) count as farming time – gold per hour is no longer too high.

**Buy and market**
- Disenchant bargains: "Buy next" buys only what the list shows; pieces per level from the last full scan; the purchase message names the expected profit.
- Market: right-click opens the item menu (watchlist, shopping list, add to sniper).
- Darkmoon cards and decks use only prices since the hotfix (no old prices).
