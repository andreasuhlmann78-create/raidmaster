## AHSentinel 0.65.500

**Deutsch**
- Herstell-Ketten: eine Kette wird nicht mehr empfohlen, wenn das einzige Angebot des Produkts weit über seinem Marktwert liegt (mehr als das 3-Fache, z. B. ein einzelnes Angebot zu 20 Gold für ein Item, das 1 Gold wert ist) oder der Gewinn unglaubwürdig ist (1000 % und mehr) – dieselben Regeln wie in Kaufen > Schnäppchen.
- Ruhiger: der Hintergrund-Schritt, der nach dem Einloggen den Preisverlauf vorbereitet, gibt jetzt nach jedem Item ab (vorher lief er am Stück durch alle Items).
- Das alte Fenster "Heute tun" rechnet im Hintergrund statt am Stück.
- Entwickler-Protokoll: die Messung "unter Händlerpreis" sagt jetzt, ob sie als Hintergrund-Aufgabe oder direkt lief (mit Aufrufer), und trennt Wandzeit und eigene Rechenzeit; der Bericht der Testroutine listet alle Hintergrund-Aufgaben über der Grenze vollständig.

**English**
- Crafting chains: a chain is no longer recommended when the only offer of the product is far above its market value (more than 3×, e.g. one listing at 20 gold for an item worth 1 gold) or when the profit is implausible (1000 % and more) – the same rules as Buy > Bargains.
- Smoother: the background step that prepares the price history after login now pauses after every item (before it ran through all items in one piece).
- The old "Today" window calculates in the background instead of all at once.
- Developer log: the "below vendor price" measurement now says whether it ran as a background task or directly (with the caller), and separates wall time from own computing time; the test-routine report lists all background tasks over the limit in full.
