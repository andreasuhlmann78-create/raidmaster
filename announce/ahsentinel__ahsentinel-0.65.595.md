## AHSentinel 0.65.595

**Deutsch**
- Vorbereitet: Startwerte. Liegt eine mitgelieferte Datei mit Startpreisen bei, zeigen Item-Tooltip und Markt-Details „Startwert (Stand <Datum>)“ für Items, zu denen du noch keinen eigenen Preis (und keinen AHledger-Preis) hast. Nur Anzeige – Sniper, Einkauf und Verkaufen nutzen ihn nie. Eigene Scans ersetzen ihn sofort. Credits: ein Satz zu Startwerten und dazu, dass AHSentinel das Addon AHledger liest.
- Farm-Sitzungen: Eine Reparatur kurz nach dem Ende einer Sitzung zählte auch für eine neue Sitzung, die innerhalb dieser 10 Minuten begann. Jede Reparatur gehört jetzt genau einer Sitzung.
- Tooltip gekürzter Tabellenzellen: Ein Text, der schon im Tooltip steht, wird nicht mehr ein zweites Mal angehängt (z. B. Markt › Überfüllt).
- Markt-Details: „Absatz ~?/Tag“ ohne Wert heisst jetzt „Absatz: noch nicht gemessen“; in umbrechenden Spalten stehen Zahl und „%“ nie mehr auf zwei Zeilen.
- Buchhaltung (alle Ansichten): Die Zusammenfassung neben den Ansichts-Knöpfen wird nach gemessener Breite stufenweise gekürzt (nie mehr über die Seitenwahl oder in die Zeile darunter); die ganze Zeile steht im Tooltip.
- Der Hintergrund des AHSentinel-Fensters ist jetzt voll deckend – vom Auktionshaus-Fenster darunter schimmert nichts mehr durch.
- Buchhaltung › Statistik: Der Vergleich „Vorhersage gegen Verkauf“ war falsch („100 % zu tief“): Seit der Vorhersage der Verkaufsdauer wurden die vorhergesagten Stunden mit dem Verkaufspreis verglichen. Preis und Dauer werden jetzt getrennt gespeichert; die Zeile heisst „Preis-Vorhersage beim Einstellen: im Schnitt x % zu hoch/zu tief gegenüber dem erzielten Preis“, mit Erklärung im Tooltip und Item-Klassen mit Namen statt „#0“. Ältere falsche Werte zählen nicht mehr.

**English**
- Prepared: starting values. If a bundled file with starting prices is present, the item tooltip and the market details show "Starting value (as of <date>)" for items you have no own price for yet (and no AHledger price). Display only – the sniper, buying and selling never use it. Your own scans replace it right away. Credits: one sentence on starting values and on reading the AHledger addon.
- Farm sessions: a repair shortly after a session ended was also counted for a new session that started within those 10 minutes. Each repair now belongs to exactly one session.
- Tooltips of truncated table cells: a text that is already in the tooltip is no longer added a second time (e.g. Market › Crowded).
- Market details: "sales ~?/day" without a value now reads "sales: not measured yet"; in wrapping columns a number and its "%" are never split across two lines.
- Ledger (all views): the summary line next to the view buttons is shortened step by step to the measured width (never over the page selection or into the line below); the full line is in the tooltip.
- The AHSentinel window background is now fully opaque – nothing of the auction house window shines through anymore.
- Ledger › Statistics: the comparison "forecast vs. sale" was wrong ("100 % too low"): since the sales-duration forecast the forecast hours were compared with the sale price. Price and duration are now stored separately; the line reads "Price forecast when posting: on average x % too high/low compared with the price achieved", with an explanation in the tooltip and item classes by name instead of "#0". Older wrong values no longer count.
