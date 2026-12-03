## AHSentinel 0.65.520

**Deutsch**
- Robusteres Laden der gespeicherten Daten: ein einzelner beschädigter Eintrag in den SavedVariables (falscher Typ, z. B. Text statt Tabelle, oder leere Fenstergrösse) führt nicht mehr zu einem Lua-Fehler. Nur der beschädigte Eintrag wird auf den Standard zurückgesetzt, alle anderen Daten bleiben.

**English**
- More robust loading of saved data: a damaged single entry in the saved variables (wrong type, e.g. text instead of a table, or an empty window size) no longer causes a Lua error. Only the damaged entry is reset to its default; all other data stays.
