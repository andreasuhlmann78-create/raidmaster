# RaidMaster

Raid-Werkzeuge für die Gilde auf **WoW Forever**.

## Download Addon

**Aktuelle Version: [RaidMaster-3.0.54.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/RaidMaster-3.0.54.zip)**
(immer die neueste: [RaidMaster-latest.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/RaidMaster-latest.zip))

**Einstellungen:** `/rm` > Einstellungen, `/rm optionen` oder Esc > Optionen > AddOns > RaidMaster („Optionen öffnen“). Das Test-Werkzeug ist seit 3.0.6 nur für den Entwickler; den alten Ordner `RaidMasterTest` bitte löschen.

**☕ Addon unterstützen:** RaidMaster ist kostenlos und entsteht in meiner Freizeit. Wer mag: **[mit PayPal spenden](https://www.paypal.com/ncp/payment/46R68N2BF7BTY)** – im Spiel Knopf „Unterstützen“ oben im Fenster oder `/rm spenden`. Danke!

**Uploader für den PC der Raidleitung (DKP automatisch in Discord):** [RaidMasterUploader.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/RaidMasterUploader.zip) – Anleitung im Spiel: Seite *Discord* oder `/rm discord`

**AHSentinel** (früher AH Analyzer Pro)**:** [AHSentinel-0.65.486.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/AHSentinel-0.65.486.zip)

**BuffSentinel** (Buff-Erinnerungen, Proc-Buttons und Cooldowns mit Ein-Klick-Buttons, alle WoW-Versionen): [BuffSentinel-0.9.101.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/BuffSentinel-0.9.101.zip)

**ThreatSentinel** (hilft Tanks, die Aggro zu halten: lose Mobs leuchten, gehaltene werden ausgeblendet, Aggrometer, Tank-Sync): [ThreatSentinel-2.5.33.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/ThreatSentinel-2.5.33.zip)

**GuildSentinel** (Gildentool: Mitglieder mit Twinks, wer ist wo, Gruppensuche für Gilde und Server, Termine, Brett, Umfragen, Leveling-Rennen, Zugänge und Schlüssel, Gildenziele, Rekrutierung, Berufe – vernetzt mit allen GoldSentinel-Addons): [GuildSentinel-0.9.61.zip](https://github.com/andreasuhlmann78-create/raidmaster/raw/main/download/GuildSentinel-0.9.61.zip)

ZIP entpacken und den Ordner `RaidMaster` nach `Interface/AddOns` kopieren (alten Ordner ersetzen).
Läuft in allen WoW-Versionen (Classic Era, WoW Forever, TBC, Wrath, Cata, MoP Classic, Retail) und in 11 Sprachen – mit allen Raids von Classic bis Midnight (Taktiken, Raidchat-Infos, Markierungsvorlagen).

| Ordner | Inhalt |
|---|---|
| `RaidMaster/` | WoW-Addon: DKP pro Raid, Versteigerung, Loot, PUG mit Soft Reserve, Einteilung, Auto-Einladung, Skillungen |
| `RaidMasterBot/` | Discord-Bot: Anmeldungen, Aufstellung, DKP-Kanäle, Direktnachrichten, Selbst-Update |
| `RaidMasterUploader/` | Uploader für den PC der Raidleitung: schickt die Addon-Daten an den Bot |

Installation und Bedienung: [RaidMasterBot/ANLEITUNG.md](RaidMasterBot/ANLEITUNG.md) und
[RaidMaster/LIESMICH.txt](RaidMaster/LIESMICH.txt).

Server-Installation (Ubuntu/Debian):

```
curl -fsSL https://raw.githubusercontent.com/andreasuhlmann78-create/raidmaster/main/RaidMasterBot/install.sh | sudo bash -s andreasuhlmann78-create/raidmaster
```

Der Bot prüft dieses Repository alle 30 Minuten und installiert neue Versionen selbst.
Neue Addon-Versionen veröffentlicht er in #raid-addon.

## Lizenz

© GoldSentinel – Alle Rechte vorbehalten / All rights reserved. Benutzen erlaubt; verändern, weitergeben oder
veröffentlichen nur mit schriftlicher Erlaubnis. Siehe [LICENSE.txt](LICENSE.txt).
