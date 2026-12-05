# AHledger-Quellcode – Erkenntnisse (Supervisor 05.12.2026 22:25)

Quelle: github.com/DeepCapt/ahledger-sync, Stand 0b545fe (05.12.2026), Addon 0.16.3. Lizenz "source-available, all rights reserved":
lesen erlaubt, NICHT übernehmen -> hier nur Erkenntnisse in eigenen Worten, kein Code. Webseite/API/Datenbank sind nicht veröffentlicht
(wie Median, Tiefst-/Höchstwerte und die Stundenwerte der Geschichte gerechnet werden, steht dort NICHT).

## 1. Vollscan (wichtig für AHS Vollscan.lua)
- Gleicher Aufruf wie wir (C_AuctionHouse.ReplicateItems). Blizzard drosselt auf ~1 Vollscan je 15 Min.; AHledger hält das ein und zeigt den Countdown.
- KEINE feste Wartegrenze: Erfahrung von AHledger – eine frühere 45-s-Grenze warf Listen weg, die nach 46 s kamen, und hatte die 15-Min.-Erlaubnis
  schon verbraucht. Nach 90 s nur ein Hinweis "dauert lange", nach 180 s "fast sicher verworfen". Ende des Wartens nur durch das Ereignis
  AUCTION_HOUSE_THROTTLED_MESSAGE_DROPPED (Server hat die Anfrage verworfen) oder Schliessen des AH.
- Einlesen in Zeitscheiben über mehrere Bilder (gegen Ruckeln), wie bei uns.
- Letzte Scan-Zeit wird zusätzlich in Addon-CVars gespiegelt, damit der 15-Min.-Countdown einen /reload übersteht.
- Grösse: EU PvP Horde (unser Markt) hatte am 07.11. 249'456 Angebote; AHledger erlaubt bis 600'000 je Scan.

## 2. Daten, die AHledger bekommt und liefert
- Hochgeladen je Angebot: Item, Menge, Sofortkauf, Gebot, Restzeit (0–4) – keine Namen von Verkäufern. Scans älter als 7 Tage werden abgelehnt;
  gespeichert wird bis 90 Tage.
- Ausreisser werden beim Hochladen verworfen: Stückpreis über dem 20-fachen oder unter 1/20 des 30-Tage-Medians; ohne Median über 50'000 g;
  immer über 250'000 g (Spass-Angebote, z. B. Splittriger Bärenzahn für 999'999 g).
- Preistabelle (/v1/pricetable, AHledger_Data.lua): id:median:minBuyout:menge:med7:med30:tief30:hoch30:absatz×10 – gleiche Felder wie bei uns.
- Absatz je Tag: aus vollen Scans, die 20–60 Min. auseinander liegen; erst ab ~6 Std. solcher Scans je Woche. Fehlt er, sagt ihr Tooltip das offen.
- Die Sync-App holt alle 30 Min. neue Preistabellen.

## 3. Ideen für uns (eigene Umsetzung, nichts kopieren)
- Verkaufsdauer (AHS-VERKAUFSDAUER1): AHledger teilt in schnell / stetig / langsam / kaum ein und rechnet "Tage = Menge im AH ÷ Absatz je Tag".
  Einstell-Plan: höchstens ~2 Tage Absatz einstellen, den Rest zurückhalten; nichts verkauft in einer Woche -> 1 Stück für 48 Std. testen.
- Schnäppchen: günstigstes Angebot x % unter dem 30-Tage-Median (Vorgabe 30 %), Mindestwert, wahlweise nur Items mit ≥ 1 Verkauf/Tag; Klick sucht im AH,
  kauft nie selbst.
- Beute-/Händler-/Quest-Beobachtungen je Quelle und Stunde (Observe.lua) – passt zu AHS-ALLES-TRACKEN / FARM-SITZUNG und ProfessionSentinel.
- Hinweis Datenschutz: mit Option "Spieler gesehen" schickt AHledger gesehene Spielernamen (Ziel, Gruppe, Gilde, /who) an ahledger.com.
  Unsere Addons tun das nie (Repo öffentlich, keine Spielernamen).
