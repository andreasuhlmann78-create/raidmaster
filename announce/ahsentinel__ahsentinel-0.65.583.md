## AHSentinel 0.65.583

**Deutsch**
- AHledger-Preise für weitere Märkte: AHSentinel liest zusätzlich die neue Datei des Uploaders (AHSentinel_Fremd/Maerkte.lua) und nimmt je Figur die Preise ihres eigenen Markts. Fehlt die Datei oder der Markt, gilt wie bisher die bekannte Datei für WoW Forever (Horde, EU). Vom Uploader als veraltet gemeldete Preise zählen nie in einer Rechnung.
- Schnell-Vollscan: Antwortet der Server langsam, wartet AHSentinel jetzt weiter (Hinweis „Server antwortet langsam“, höchstens 5 Min.) und liest eine späte Liste noch ein – vorher wurde sie nach 90 s verworfen und die Erlaubnis des Servers war verbraucht. Verwirft der Server die Anfrage, kommt der nächste Versuch nach 15 Min., sonst nach 5 Min.
- Markt-Kennung je Figur: Ausserhalb von WoW Forever wird der Markt jetzt auch gespeichert, wenn der Realm-Name keinen Regelsatz verrät (z. B. „era.?.horde.eu.thunderstrike“) – Version, Fraktion, Region und Realm müssen belegt sein. In WoW Forever bleibt es wie bisher.

**English**
- AHledger prices for more markets: AHSentinel also reads the uploader's new file (AHSentinel_Fremd/Maerkte.lua) and uses, per character, the prices of that character's own market. If the file or the market is missing, the known file for WoW Forever (Horde, EU) applies as before. Prices the uploader marks as outdated never count in a calculation.
- Fast full scan: if the server answers slowly, AHSentinel now keeps waiting (notice “Server is answering slowly”, at most 5 min) and still reads a late list – before, it was thrown away after 90 s and the server’s allowance was used up. If the server drops the request, the next try comes after 15 min, otherwise after 5 min.
- Market id per character: outside WoW Forever the market is now also saved when the realm name does not reveal the ruleset (e.g. “era.?.horde.eu.thunderstrike”) – version, faction, region and realm must be known. WoW Forever stays as before.
