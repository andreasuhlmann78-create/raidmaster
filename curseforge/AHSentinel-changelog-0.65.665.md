## AHSentinel 0.65.665 – Sammelupdate seit 0.65.486 / Collected update since 0.65.486

> Beta-Version. Bitte melde Fehler in den Kommentaren auf CurseForge, am besten mit der Lua-Fehlermeldung und der WoW-Version.
> Beta version. Please report errors in the comments on CurseForge, ideally with the Lua error message and your WoW version.

### Deutsch

- **Entzauber-Schnäppchen (Einkauf):** Übersicht der günstigen Teile zum Entzaubern mit Wert, „lohnt bis“, Gewinn und Rendite – dieselben Zahlen wie im Tooltip. Nur Stufen mit genug Angebot (einstellbar), Variante im Namen, iLvl-Filter, Rechtsklick-Menü. Das Mausrad scrollt nur, gekauft wird nur über „Nächstes kaufen“; die Kauf-Meldung erklärt den Gewinn („Wert − Preis“).
- **Entzauberwert je Stufenband:** Ab 30 eigenen Entzauberungen rechnet AHSentinel mit den echten Anteilen deines Bandes, sonst mit der Tabelle; der Tooltip sagt, womit gerechnet wird. Mindestrendite ab 20 % einstellbar.
- **Tooltip stimmt immer:** Tooltip, Liste, Markt und „lohnt bis“ nutzen eine Rechnung; eine Selbstprobe zeigt „wird geprüft“ statt einer falschen Zahl. Bei offenem Auktionshaus holt der Tooltip nach kurzem Verweilen den aktuellen Preis („live vor x s“) – ohne Sniper oder Wächter zu stören.
- **Einkauf live:** Suche läuft bis alle Angebote da sind, günstigste zuerst, Statuszeile zeigt den Fortschritt.
- **Markt › Entzaubern:** Live-Prüfung der gezeigten Items; der Knopf „Sniper“ nimmt genau „lohnt bis“ der Zeile.
- **Sniper:** Kein Fenster „Budget auffüllen?“ mehr – das Budget je Ziel ist eine feste Grenze. Preis-Eingabe versteht „2s 42“.
- **Keine Tagesgrenzen für dich:** Das Lern-Tagesbudget sperrt keinen Kauf mehr, nur noch ein Hinweis. Der Schutz je Kauf bleibt.
- **Vollscan sicherer:** Ein unvollständiger Scan (z. B. Auktionshaus verlassen) überschreibt keine Preise; die Meldung nennt die Uhrzeit des nächsten möglichen Vollscans; „letzter Scan“ ändert sich erst nach Erfolg.
- **Neu: Farmen.** Farm-Sitzungen (Buchhaltung › Farmen oder /ahs farm) mit Mob-Gold, Beute und Gold pro Stunde je Gebiet. Dazu die verschiebbare Leiste „Farmen live“ (sicheres Gold, geschätzte Beute, je Stunde, beste Beute mit Kupfer und „Händler“) und ein Verkaufsplan für die Beute: Auktionshaus, Händler oder Entzaubern, je Item der beste Weg.
- **Neu: Startpreise** für rund 7'500 Items (WoW Forever, Horde), bis deine eigenen Scans da sind – nur zur Anzeige, nie für Sniper oder Käufe.
- **Preise von AHledger (ahledger.com)** als zweite Meinung in WoW Forever: im Tooltip, im Markt und beim Verkaufen, immer mit Quelle. Kauf-Vorschläge stützen sich nie allein darauf. Neuer Reiter „Credits“ mit allen Quellen.
- **Meine Auktionen:** Knöpfe „Aktiv“ und „Verkauft“; „Verkauft“ zeigt das Gold, das noch unterwegs ist. Ein Verkauf bei offenem Auktionshaus wechselt sofort nach „Verkauft“. Spalte „Billiger“ (günstigstes / gleich / n Stück billiger). Ein Knopf „Aktualisieren“ prüft auch die Unterbietung.
- **Ton bei Verkauf:** Standard ist der Münz-Ton, genau einmal je Verkauf – auch in WoW Forever bei offenem Auktionshaus.
- **Verkaufen:** Preisvorschlag bleibt vor und nach dem Einstellen gleich; Verkaufschance mit Dauer („62 % · ca. 6 Std.“); klarere Warnungen (Einstellgebühr mit Item und Preis, Gewinn negativ, zu billig / verkauft sich langsam).
- **Einkauf:** Knopf „Kaufen“ in den Einkaufslisten (ein Angebot je Klick, nie automatisch); günstigste Angebote immer oben, gleiche Angebote als eine Zeile; vom Sniper Gekauftes verschwindet aus der Liste.
- **Buchhaltung:** Herkunft des Golds auf den Kupfer genau (Handel, Mob-Gold, Quests, Händler, Kosten, Post); Herkunft der Ware (Beute, Sammeln, Quest, Hergestellt); Knopf „Von Hand“ für Geschäfte ausserhalb des Spiels; Handel mit Spielern zuverlässig gebucht; Gold an Twinks zählt nicht als Handel.
- **Markt und „Heute tun“:** Vorschläge nur noch geprüft; solange ein Weg noch lernt, „Beobachten“ bzw. kleiner Probekauf; einzelne überteuerte Angebote verfälschen keine Werte mehr.
- **Tooltip:** schmaler und sauber umbrochen; Gewinn-Zeile mit Rechnung; Shift zeigt den Preisverlauf der letzten 7 Tage.
- **Weniger Ruckeln:** beim Öffnen des Auktionshauses, im Einkauf, nach dem Vollscan, beim Öffnen eines Berufsfensters und beim Einstellen.
- **WoW Forever:** Item-Daten an allen Stellen lesbar (Marktrichtung je Stufe, Lager-Abgleich, Markt-Ansicht); Verkäufe bleiben nicht mehr fälschlich „im Briefkasten“.
- **Übersetzungen:** rund 60 noch englische Texte in neun Sprachen übersetzt; beschädigte gespeicherte Daten führen nicht mehr zu Lua-Fehlern.

### English

- **Disenchant bargains (Buy):** overview of cheap items to disenchant with value, "worth up to", profit and return – the same numbers as the tooltip. Only levels with enough offers (adjustable), variant in the name, iLvl filter, right-click menu. The mouse wheel only scrolls, buying only via "Buy next"; the purchase message explains the profit ("value − price").
- **Disenchant value per level band:** from 30 own disenchants AHSentinel uses the real shares of your band, otherwise the table; the tooltip says which. Minimum return adjustable from 20 %.
- **Tooltip always right:** tooltip, list, market and "worth up to" use one calculation; a self-check shows "being checked" instead of a wrong number. With the auction house open the tooltip fetches the current price after a short hover ("live x s ago") – without disturbing sniper or watcher.
- **Live buying:** the search runs until all offers are in, cheapest first, the status line shows progress.
- **Market › Disenchant:** live check of the shown items; the "Sniper" button uses exactly the row's "worth up to".
- **Sniper:** no more "refill budget?" window – the budget per target is a fixed limit. Price input understands "2s 42".
- **No daily limits for you:** the learning daily budget no longer blocks purchases, only a note. Per-purchase protection stays.
- **Safer full scan:** an incomplete scan (e.g. leaving the auction house) does not overwrite prices; the message names the time of the next possible full scan; "last scan" changes only after success.
- **New: Farming.** Farming sessions (Accounting › Farming or /ahs farm) with mob gold, loot and gold per hour per zone. Plus the movable "Farm live" bar (safe gold, estimated loot, per hour, best loot with copper and "Vendor") and a sell plan for your loot: auction house, vendor or disenchant – the best way per item.
- **New: start prices** for about 7,500 items (WoW Forever, Horde) until your own scans are in – display only, never used for the sniper or purchases.
- **Prices from AHledger (ahledger.com)** as a second opinion on WoW Forever: in the tooltip, the market and when selling, always with source. Buy suggestions never rely on it alone. New "Credits" tab with all sources.
- **My auctions:** "Active" and "Sold" buttons; "Sold" shows gold still on the way. A sale while the auction house is open moves to "Sold" at once. "Cheaper" column (cheapest / equal / n pieces cheaper). One "Refresh" button also checks undercuts.
- **Sale sound:** the default is the coin sound, exactly once per sale – also on WoW Forever with the auction house open.
- **Sell:** the price suggestion stays the same before and after posting; sale chance with duration ("62% · approx. 6 h"); clearer warnings (deposit with item and price, negative profit, too cheap / sells slowly).
- **Buy:** "Buy" button in shopping lists (one offer per click, never automatic); cheapest offers always on top, identical offers as one row; items the sniper bought disappear from the list.
- **Accounting:** where your gold comes from, to the copper (trade, mob gold, quests, vendor, costs, mail); where goods come from (loot, gathering, quest, crafted); "Manual" button for deals outside the game; player trades booked reliably; gold sent to alts no longer counts as trade.
- **Market and "Do today":** only checked suggestions; while a way is still learning, "Watch" or a small trial buy; single overpriced offers no longer distort values.
- **Tooltip:** narrower and cleanly wrapped; profit line with the calculation; Shift shows the price history of the last 7 days.
- **Less stutter:** when opening the auction house, in Buy, after a full scan, when opening a profession window and when posting.
- **WoW Forever:** item data readable everywhere (market direction by level, stock correction, market view); sales no longer stay "in the mailbox" by mistake.
- **Translations:** about 60 remaining English texts translated in nine languages; damaged saved data no longer causes Lua errors.
