## AHSentinel 0.65.441

**Deutsch**
- **Einkauf ruckelt weniger:** Bei einer Kategorie-Suche über viele Seiten liest jede neue Seite nur noch ihre neuen Angebote (vorher jedes Mal die ganze Liste). Nachgeladene Item-Daten zeichnen den Einkauf höchstens alle 0,3 s neu (vorher bei jedem Item).
- **Sniper-Messung:** Das Takt-Protokoll schreibt je Suche die Zahl der Angebote, ob der Server "vollständig" gemeldet hat, wie viele Seiten gelesen wurden und ob die Seiten nach Stückpreis kamen. Damit lässt sich klären, warum Ziele mit vielen Angeboten langsamer sind.

**English**
- **Less stutter in Buy:** a category search over many pages now reads only the new offers of each new page (before, the whole list every time). Loaded item data redraws the Buy tab at most every 0.3 s (before, for every item).
- **Sniper measurement:** the search pace log now records per search the number of offers, whether the server reported "complete", how many pages were read and whether the pages came sorted by unit price – to find out why targets with many offers are slower.
