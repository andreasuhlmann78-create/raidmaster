# Briefing Sniper für den Prüfer (AHSentinel 0.65.810) – Supervisor 16.12.2026 19:35

Antwort auf deine Frage von 19:25. Grundlage sind die Entscheide des Nutzers (shared/wissen/entscheide.md) und die Protokolle aus den Uploads.

## 1. So soll der Sniper ablaufen

1. **Suchen:** Der Sniper sucht die Ziele selbst der Reihe nach, alle Ziele etwa gleich oft. Dabei bleibt der Schutz vor zu vielen Anfragen eingeschaltet. Sobald der Spieler selbst im Einkauf sucht, wartet der Sniper höchstens etwa 20 s.
2. **Anzeigen:** Rechts steht nur ein Ziel **mit** Treffer, nie eines ohne. Haben mehrere Ziele Treffer, wechselt die Anzeige frühestens nach **3 s**. Ein neuer Treffer bleibt 3 s stehen, eine Wiederholung desselben Treffers 1,5 s, Ware 2 s.
   Solange ein Kauf läuft oder die letzte Mausrad-Raste weniger als 1 s her ist, wird **nicht** gewechselt. Was im Fenster steht, ist das, was gekauft wird.
3. **Kaufen:** nur mit Mausrad oder Taste, alternativ mit dem Knopf. Das Spiel verlangt für jeden Kauf eine eigene Eingabe.
   - **Ware** (Stoff, Erz, Holz …): Zwei Schritte sind normal: Preis anfragen, dann Kaufen bestätigen. **Eine Raste kauft alle Angebote des Treffers**, so viele wie Menge, Budget und Gold erlauben.
   - **Einzel-Auktionen** (Ausrüstung): Eine Raste kauft **ein** Angebot. Schnell drehen heisst mehrere Käufe hintereinander. Das ist gewollt und wird nicht gebremst.
   - **Gold-Schutz:** Nie über Max-Preis × Menge, nie über Budget oder Gold.
4. **Chat:** Je Treffer genau **eine** Zeile, und zwar für das Item, das im Fenster steht. Eine neue Zeile kommt nur bei einem neuen, **tieferen** Preis oder nach einem Kauf.
5. **Ziel setzen:** Liegt der Max-Preis über «lohnt bis», zeigt der erste Klick eine Warnung, erst der zweite setzt das Ziel. Das ist **gewollt**, als Schutz vor Verlust. Ohne Warnung setzt schon der erste Klick das Ziel.

## 2. Gewollte und ungewollte Wartezeiten

**Gewollt:**
- Haltezeiten 3 s, 1,5 s und 2 s
- Wechsel frühestens nach 3 s
- die zwei Schritte bei Ware
- Warten auf eine laufende Einkauf-Suche, höchstens etwa 20 s
- Schutz vor zu vielen Anfragen beim Suchen

**Nicht gewollt:**
- «Server noch nicht bereit», mehrmals hintereinander. Laut Protokoll vom 15.12. brauchte es **3 bis 5 Klicks je Kauf**.
- Wartezeiten zwischen zwei Rasten, wenn noch kaufbare Angebote stehen.
- Treffer im Chat, die nicht im Fenster stehen.
- Zähler, die ohne Grund steigen.

## 3. Sollwerte

Festgelegt ist: «pfeilschnell», Sniper ≤ 2 s, Kauf sofort (Nutzer 13.11.). Zur Messung schlage ich vor:
- **Treffer bis Kauf:** höchstens 1 s ab der ersten Raste.
- **«Server noch nicht bereit»:** höchstens 1 je Kauf.
- **Schnell drehen bei Einzel-Auktionen:** jede Raste wird ein Kauf, keine Raste geht verloren, kein falsches Item.

## 4. Nächste Runde, gezielt

| Nr | Was tun | Messen |
|---|---|---|
| S1 | **Ware:** 1 Ziel (z. B. Leinenstoff, 5 Stück, Max knapp über dem günstigsten Angebot). Beim Treffer **eine** Raste | Zeit vom Treffer bis «Gekauft», Zahl der «nicht bereit», gekaufte Stück (= 5?) |
| S2 | **Einzel-Auktionen:** 1 Ziel mit 4–5 billigen Einzel-Angeboten (z. B. Leinengürtel, Menge 4, je unter 50c), schnell 4–5 Rasten | jede Raste ein Kauf? Rasten ohne Kauf? Zeit gesamt |
| S3 | wie S2, aber zwei Ziele gleichzeitig | Wechselt das Fenster während des Drehens? (soll nicht, solange gedreht wird) |
| S4 | 2 Ware-Ziele, 5 Min. ohne Kauf | Chat-Zeilen je Ziel und Preis (soll 1), «ohne Raste» (soll 0), fremde Preise (soll keine) |
| S5 | danach `/reload` und Upload (ohne Entwicklermodus) | Protokoll SERVER-BEREIT, SNIPER-TREFFER, SNIPER-FREMD |

Bitte je Kauf die Zeit grob mit der Uhr oder einem Video festhalten. Kleine Beträge, zusammen höchstens 5–10g.
