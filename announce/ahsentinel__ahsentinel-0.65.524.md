## AHSentinel 0.65.524

**Deutsch**
- Ruhiger nach dem Vollscan: AHSentinel fragt unbekannte Items höchstens 50-mal je Sekunde beim Server an, gleichmässig verteilt (vorher bis zu 200 auf einmal zu Beginn jeder Sekunde).
- Kaufen > Einkauf: die Statuszeile liegt nicht mehr unter dem Knopf „Entzaubern lohnt“; eine leere Suche zeigt den Hinweis nicht mehr doppelt (grau in der Liste und rot darunter).
- Gewinn-Rechner: der Hinweis unten bricht innerhalb des Kastens um, statt rechts hinauszuragen. In der Ansicht „Unter Händlerpreis“ sind die Spaltenköpfe kurz und in allen Sprachen ganz lesbar („Preis“, „Händler“, „Stk.“, „Bester/Stk.“, „Summe“); „Bester/Stk.“ ist der Gewinn des günstigsten Stücks, „Summe“ zählt alle Stücke unter dem Händlerpreis zusammen (teurere Stücke bringen weniger, darum ist die Summe kleiner als Bester/Stk. × Stk.).
- Für Entwickler: die Messung des eigenen Speichers nach dem Vollscan (ein kurzer Ruckler von etwa 60 ms) läuft jetzt nur noch, solange der Prüflisten-Punkt „Zwei Vollscans“ offen ist oder der Selbsttest misst (neuer Standard „pruefung“; /ahs speichermessung immer stellt das alte Verhalten her). Die Oberflächen-Prüfung meldet kyrillische, koreanische oder chinesische Namen nicht mehr als „Zahl gekürzt“.

**English**
- Smoother after a full scan: AHSentinel asks the server for unknown items at most 50 times per second, evenly spread (before: up to 200 at once at the start of each second).
- Buy tab: the status line no longer sits under the "Worth disenchanting" button; an empty search no longer shows the hint twice (grey in the list and red below).
- Profit calculator: the hint at the bottom wraps inside the box instead of running past the right edge. In the view "Below vendor price" the column headers are short and fully readable in all languages ("Price", "Vendor", "Pcs", "Best/ea", "Total"); "Best/ea" is the profit of the cheapest piece, "Total" adds up all pieces below the vendor price (more expensive pieces earn less, so Total is less than Best/ea × Pcs).
- Developers: the measurement of AHSentinel's own memory after a full scan (one short freeze of about 60 ms) now only runs while the check-list item "two full scans" is open or the self-test measures (new default "pruefung"; /ahs speichermessung immer restores the old behaviour). The interface check no longer reports Cyrillic, Korean or Chinese names as "number cut off".
