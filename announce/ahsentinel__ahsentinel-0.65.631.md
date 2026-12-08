## AHSentinel 0.65.631

**Deutsch**
- Leistung: Entzauber-Erträge werden je Item zwischengespeichert (eine gemeinsame Tabelle je Entzauber-Gruppe) statt bei jedem Vollscan für jedes Item neu gebaut – weniger Speicher-Abfall nach dem Scan. Werte unverändert; „nie entzauberbar“ wird weiter jedes Mal geprüft.

**English**
- Performance: disenchant yields are now cached per item (one shared table per disenchant group) instead of rebuilt for every item on every full scan – less memory churn after a scan. Values are unchanged; "never disenchantable" is still checked every time.
