# Forever-AH-Daten (Blizzard-API) – Nutzungsrechte, erste Klärung (Supervisor, 18.12.2026)

Auftrag Nutzer 18.12. 05:18: "es muss abgeklärt werden, wie wir die Daten verwenden dürfen".
Grundlage: Blizzard Developer API Terms of Use ("Last updated October 1, 2019"), ausgewertet am 04.12. (berichte/Discord/2026-12-04-2014-w4-messen.txt, vom
Supervisor angenommen). Die Forever-Schnittstelle (dynamic-forever-eu) ist nicht eigens dokumentiert, läuft aber über denselben Developer-Zugang -> es gelten
dieselben Bedingungen (Verdacht, zu prüfen: eigene Zusatzregeln für Forever sind nicht bekannt).

## Was die Bedingungen sagen (eigene Worte)
| Punkt | Regel | Folge für uns |
|---|---|---|
| 2.3 / 2.5 | Daten dürfen Endnutzern für den persönlichen Gebrauch über die eigene, registrierte Application gezeigt werden, nicht ausserhalb | Bot (registrierte Application mit unserem Zugang) darf Gildenmitgliedern Preise zeigen |
| 2.13 | Blizzard deutlich als Quelle nennen, keine Billigung vortäuschen, keine Blizzard-Marken im Namen | jede Anzeige: "Daten: Blizzard Entertainment" |
| 2.18 | höchstens 30 Tage speichern | stündliche Kennzahlen höchstens 30 Tage auf dem Server, dann löschen |
| 2.2 / 2.8 / 2.9 | nichts verkaufen, keine Gebühren, Daten (auch abgeleitete) nicht verkaufen, lizenzieren oder an Dritte übertragen | alles gratis; keine Dateien mit den Daten an Dritte |
| 2.10 | Daten sollen öffentlich/dynamisch verfügbar sein, nicht in physische Produkte | Anzeige im Discord/Addon ja, kein Export als Produkt |

## Bewertung je Verwendung
1. **Stündlich abfragen + Kennzahlen 30 Tage auf dem Server speichern:** erlaubt (eigene Application, ≤ 30 Tage). -> Auftrag FOREVER-STUENDLICH angepasst (30 Tage = Pflicht).
2. **Bot zeigt der Gilde Preise im Discord (mit Quellenangabe, gratis):** nach 2.3/2.13 erlaubt, solange der Bot die Application ist und nichts weiterverkauft wird.
3. **Abgeleitete Preise im Gehirn/AHSentinel-Empfehlungen (ohne Rohdaten):** Graubereich (F4: auch abgeleitete Daten sind "Data"). Sichtbar mit Quellenangabe wie W4.
4. **Daten im öffentlichen Addon-Zip (CurseForge/GitHub):** offene Fragen F1–F4 vom 04.12. (Addon keine registrierte Application? Zip > 30 Tage abrufbar? CurseForge = Dritter?).
   Nutzer hat am 16.12. 04:39 für W4 entschieden, dieses Risiko zu tragen; gilt sinngemäss auch für Forever, wenn er es so will.
5. **Rohdaten oder Dateien an andere weitergeben (auch Daten-Repo, öffentliches Repo):** nicht erlaubt.

## Offen beim Nutzer
- Ob Forever-Preise wie W4 ins Addon dürfen (Risiko F1–F4 wie am 16.12. getragen), oder nur Bot/Discord.
- Forumsfrage an Blizzard nur mit OK des Nutzers zum Text (Support-Anfrage ausgeschlossen, Entscheid 04.12. 20:25).
Keine Rechtsberatung – Einschätzung aus dem Wortlaut der Bedingungen.
