-- GSSalvagerMess – passives Messwerkzeug der Prüf-Sitzung (11.12.2026, Auftrag des Nutzers 19:57 "baue doch kurz ein Miniaddon,
-- das es messen kann").
--
-- Frage: Gibt der Arcane Salvager (Lagerfeuer-Objekt, Buff "Boosted Disenchanting", Aura 1283701) beim Entzaubern wirklich
-- mehr Staub / Essenz? Wie viel im Mittel? Auch bei Splittern? Nur bei grünen Teilen?
--
-- So misst es (nur lesen, kauft nichts, ändert nichts, ruft keine geschützte Funktion auf):
--   * Beim Wirken von Entzaubern (Zauber 13262) merkt es sich den Tascheninhalt und ob der Buff gerade aktiv ist
--     (Aura 1283701; zur Sicherheit auch jeder Buff, dessen Name "Disenchant", "Entzauber" oder "Salvag" enthält).
--   * Gelingt der Zauber, ist das entzauberte Teil das, was danach in der Tasche fehlt (Itemstufe, Qualität, Rüstung/Waffe).
--   * Die Beute kommt aus dem Beute-Fenster (auch mit automatischem Plündern): Material und Menge.
--   * Gezählt wird je Gruppe "Qualität:Stufenband:Rüstung/Waffe" getrennt MIT und OHNE Buff: Anzahl, je Material wie oft
--     und wie viele, und wie oft die Menge ÜBER dem Tabellen-Höchstwert lag (das kann nur ein Bonus sein).
--
-- Bedienung: einfach entzaubern – einmal am Lagerfeuer mit Salvager, einmal ohne, am besten gleiche Itemstufe.
--   /gssal          Stand: je Gruppe mit/ohne Buff, Ø Staub und Ø Essenz je Entzauberung, Unterschied
--   /gssal buffs    zeigt die Buffs, die gerade aktiv sind (mit Zauber-ID) – zum Prüfen, ob die Aura-ID stimmt
--   /gssal leeren   alles löschen
-- Ergebnis: beim Ausloggen oder /reload als "GSDIAG1|GSSalvagerMess|…" in GSSalvagerMessDB.export (RaidMasterUploader bringt es
-- nach testberichte/diagnose/GSSalvagerMess/). Ohne Uploader: /gssal und die Zeilen aus dem Chat schicken.
-- Keine Spielernamen im Ergebnis (nur ItemIDs, Zahlen, Buff-Namen).
--
-- 1.1 (Protokoll 11.12. 21:59: alle 141 Entzauberungen als "?:?:?" – das Teil verschwand erst NACH dem Beute-Fenster aus der Tasche):
--   das entzauberte Teil wird bis 10 s lang gesucht (bei LOOT_CLOSED, BAG_UPDATE_DELAYED und alle 0,5 s), erst dann gezählt;
--   jede Beute wird gezählt, auch wenn das Teil nie gefunden wird ("?"). Aura 1283701 = "Verbesserte Entzauberung" im Spiel bestätigt.

local ADDON, VERSION = "GSSalvagerMess", "1.1"
local DE_SPELL = 13262
local AURA_ID = 1283701
local AURA_WORDS = { "disenchant", "entzauber", "salvag" }
local MAXLOG = 3000
local LOOT_WAIT = 8            -- Sekunden: so lange nach dem Zauber gehört ein Beute-Fenster zu dieser Entzauberung

-- Entzauber-Tabelle (wie AHSentinel Disenchant.lua, Disenchantry/warcraft.wiki.gg): grün je Itemstufe bis
-- { bis, Staub, Staub max, Essenz (Rüstung), Essenz max, Splitter }
local STRANGE, SOUL, VISION, DREAM, ILLUSION = 10940, 11083, 11137, 11176, 16204
local LMAGIC, GMAGIC, LASTRAL, GASTRAL = 10938, 10939, 10998, 11082
local LMYSTIC, GMYSTIC, LNETHER, GNETHER, LETERNAL, GETERNAL = 11134, 11135, 11174, 11175, 16202, 16203
local SGLIMMER, LGLIMMER, SGLOW, LGLOW = 10978, 11084, 11138, 11139
local SRADIANT, LRADIANT, SBRILLIANT, LBRILLIANT, NEXUS = 11177, 11178, 14343, 14344, 20725
local BANDS = {
    { 15, STRANGE, 2, LMAGIC, 2, SGLIMMER }, { 20, STRANGE, 3, GMAGIC, 2, SGLIMMER }, { 25, STRANGE, 6, LASTRAL, 2, SGLIMMER },
    { 30, SOUL, 2, GASTRAL, 2, LGLIMMER }, { 35, SOUL, 5, LMYSTIC, 2, SGLOW }, { 40, VISION, 2, GMYSTIC, 2, LGLOW },
    { 45, VISION, 5, LNETHER, 2, SRADIANT }, { 50, DREAM, 2, GNETHER, 2, LRADIANT }, { 55, DREAM, 5, LETERNAL, 2, SBRILLIANT },
    { 60, ILLUSION, 2, GETERNAL, 2, LBRILLIANT }, { 65, ILLUSION, 5, GETERNAL, 3, LBRILLIANT },
}
local KIND = {}            -- itemID -> "staub" | "essenz" | "splitter"
for _, id in ipairs({ STRANGE, SOUL, VISION, DREAM, ILLUSION }) do KIND[id] = "staub" end
for _, id in ipairs({ LMAGIC, GMAGIC, LASTRAL, GASTRAL, LMYSTIC, GMYSTIC, LNETHER, GNETHER, LETERNAL, GETERNAL }) do KIND[id] = "essenz" end
for _, id in ipairs({ SGLIMMER, LGLIMMER, SGLOW, LGLOW, SRADIANT, LRADIANT, SBRILLIANT, LBRILLIANT, NEXUS }) do KIND[id] = "splitter" end

local S = { pending = nil, bags = nil }
_G.GSSalvagerMess = S

local function DB()
    GSSalvagerMessDB = type(GSSalvagerMessDB) == "table" and GSSalvagerMessDB or {}
    local d = GSSalvagerMessDB
    d.groups = type(d.groups) == "table" and d.groups or {}
    d.log = type(d.log) == "table" and d.log or {}
    d.auraNames = type(d.auraNames) == "table" and d.auraNames or {}
    return d
end

local function Now() return (GetTime and GetTime()) or 0 end
local function Clock() return (date and date("%d.%m. %H:%M:%S")) or "?" end
local function Say(s) if DEFAULT_CHAT_FRAME then DEFAULT_CHAT_FRAME:AddMessage("|cff33ccffGSSalvagerMess|r " .. s) end end

local function Log(s)
    local d = DB()
    d.log[#d.log + 1] = Clock() .. " " .. s
    while #d.log > MAXLOG do table.remove(d.log, 1) end
end

local function IDFromLink(link)
    if type(link) ~= "string" then return nil end
    return tonumber(link:match("item:(%d+)"))
end

local function NumSlots(bag)
    if C_Container and C_Container.GetContainerNumSlots then return C_Container.GetContainerNumSlots(bag) or 0 end
    return (GetContainerNumSlots and GetContainerNumSlots(bag)) or 0
end
local function SlotLink(bag, slot)
    if C_Container and C_Container.GetContainerItemLink then return C_Container.GetContainerItemLink(bag, slot) end
    return GetContainerItemLink and GetContainerItemLink(bag, slot)
end

-- Tascheninhalt: "Tasche:Platz" -> Link
local function SnapBags()
    local t = {}
    for bag = 0, 4 do
        for slot = 1, NumSlots(bag) do
            local l = SlotLink(bag, slot)
            if l then t[bag .. ":" .. slot] = l end
        end
    end
    return t
end

-- Buff aktiv? Rückgabe: ja/nein, Name (falls gefunden)
local function AuraAt(i)
    if UnitAura then
        local name, _, _, _, _, _, _, _, _, spellId = UnitAura("player", i, "HELPFUL")
        return name, spellId
    end
    if C_UnitAuras and C_UnitAuras.GetAuraDataByIndex then
        local a = C_UnitAuras.GetAuraDataByIndex("player", i, "HELPFUL")
        if a then return a.name, a.spellId end
    end
    return nil
end
local function BuffActive()
    local d = DB()
    for i = 1, 40 do
        local name, id = AuraAt(i)
        if not name then break end
        local low = string.lower(name)
        local word = false
        for _, w in ipairs(AURA_WORDS) do if low:find(w, 1, true) then word = true end end
        if id == AURA_ID or word then
            local key = tostring(name) .. " (" .. tostring(id) .. ")"
            if not d.auraNames[key] then d.auraNames[key] = true; Log("BUFF erkannt: " .. key) end
            return true, key
        end
    end
    return false
end

local function BandOf(ilvl)
    for k, b in ipairs(BANDS) do if ilvl <= b[1] then return k, b end end
    return #BANDS, BANDS[#BANDS]
end

-- Gruppe für das entzauberte Teil
local function GroupOf(link)
    if not (GetItemInfo and link) then return nil end
    local _, _, quality, ilvl, _, _, _, _, equipLoc, _, _, classID = GetItemInfo(link)
    if not (quality and ilvl) then return nil end
    local weapon = (classID == 2) or (type(equipLoc) == "string" and equipLoc:find("WEAPON") ~= nil)
    local k = BandOf(ilvl)
    return quality .. ":" .. k .. ":" .. (weapon and "w" or "a"), quality, ilvl, k, weapon
end

local function OnCastStart(spellID)
    if spellID ~= DE_SPELL then return end
    local buff, name = BuffActive()
    S.pending = { t = Now(), bags = SnapBags(), buff = buff, buffName = name, ok = false }
end

local function OnCastSucceeded(spellID)
    if spellID ~= DE_SPELL or not S.pending then return end
    S.pending.ok = true
    S.pending.okT = Now()
    -- Buff auch beim Ende prüfen (falls er während des Zaubers kam oder ging)
    local buff = BuffActive()
    S.pending.buffEnd = buff
end

local function OnCastFailed(spellID)
    if spellID == DE_SPELL and S.pending and not S.pending.ok then S.pending = nil end
end

-- Was fehlt jetzt in der Tasche (das entzauberte Teil)?
local function FindGone(before)
    local now = SnapBags()
    for key, link in pairs(before or {}) do
        if now[key] ~= link then
            local id = IDFromLink(link)
            if id and not KIND[id] then
                local g = GroupOf(link)
                if g then return link end
            end
        end
    end
    return nil
end

local Count
local function OnLoot()
    local p = S.pending
    -- Beute gehört zur Entzauberung, wenn sie bis LOOT_WAIT s nach dem Ende kommt (mit automatischem Plündern kann
    -- LOOT_READY auch vor UNIT_SPELLCAST_SUCCEEDED eintreffen – dann zählt der Beginn + Zauberzeit)
    if not (p and Now() - (p.okT or p.t) <= LOOT_WAIT) then return end
    S.pending = nil
    local n = (GetNumLootItems and GetNumLootItems()) or 0
    local mats = {}
    for i = 1, n do
        local link = GetLootSlotLink and GetLootSlotLink(i)
        local _, _, qty = GetLootSlotInfo(i)
        local id = IDFromLink(link)
        if id then mats[#mats + 1] = { id = id, qty = tonumber(qty) or 1 } end
    end
    if #mats == 0 then Log("BEUTE leer – nicht gezählt"); return end
    local link = FindGone(p.bags)
    if link then Count(p, mats, link); return end
    -- 1.1: das Teil verschwindet in Forever erst, wenn das Beute-Fenster zu ist -> bis 10 s nachsehen
    S.waiting = { p = p, mats = mats, t = Now() }
    local function try()
        local w = S.waiting
        if not w then return end
        local l = FindGone(w.p.bags)
        if l or Now() - w.t >= 10 then
            S.waiting = nil
            Count(w.p, w.mats, l)
        elseif C_Timer and C_Timer.After then
            C_Timer.After(0.5, try)
        end
    end
    S.Try = try
    if C_Timer and C_Timer.After then C_Timer.After(0.5, try) else S.waiting = nil; Count(p, mats, nil) end
end

Count = function(p, mats, link)
    local key, quality, ilvl, k, weapon = GroupOf(link)
    if not key then key, quality, ilvl, k = "?:?:?", 0, 0, 0 end
    local buff = p.buff or p.buffEnd
    local gkey = key .. ":" .. (buff and "mit" or "ohne")
    local d = DB()
    local g = d.groups[gkey] or { n = 0, mats = {}, over = 0, kinds = {} }
    d.groups[gkey] = g
    g.n = g.n + 1
    local band = BANDS[k]
    local over, parts = false, {}
    for _, m in ipairs(mats) do
        local s = g.mats[m.id] or { times = 0, total = 0, max = 0 }
        g.mats[m.id] = s
        s.times, s.total = s.times + 1, s.total + m.qty
        if m.qty > s.max then s.max = m.qty end
        local kind = KIND[m.id] or "anderes"
        g.kinds[kind] = (g.kinds[kind] or 0) + m.qty
        if band and quality == 2 then
            if (m.id == band[2] and m.qty > band[3]) or (m.id == band[4] and m.qty > band[5])
                or (m.id == GMAGIC and m.qty > 2) or (kind == "splitter" and m.qty > 1) then over = true end
        end
        parts[#parts + 1] = m.id .. "x" .. m.qty
    end
    if over then g.over = g.over + 1 end
    if p.buff ~= p.buffEnd then g.wechsel = (g.wechsel or 0) + 1 end
    Log(string.format("DE %s ilvl %s item %s buff %s%s → %s%s", gkey, tostring(ilvl), tostring(IDFromLink(link) or "?"),
        buff and "ja" or "nein", (p.buff ~= p.buffEnd) and " (Wechsel)" or "", table.concat(parts, " "), over and " ÜBER-MAX" or ""))
end

local function PerDE(g, kind) return (g and g.n > 0) and ((g.kinds[kind] or 0) / g.n) or nil end

local function SummaryLines()
    local d = DB()
    local base = {}
    for gkey in pairs(d.groups) do base[gkey:gsub(":mit$", ""):gsub(":ohne$", "")] = true end
    local keys = {}
    for b in pairs(base) do keys[#keys + 1] = b end
    table.sort(keys)
    local out = {}
    for _, b in ipairs(keys) do
        local m, o = d.groups[b .. ":mit"], d.groups[b .. ":ohne"]
        local function f(g)
            if not g then return "–" end
            return string.format("n %d · Ø Staub %.2f · Ø Essenz %.2f · Ø Splitter %.2f · über Max %d", g.n,
                PerDE(g, "staub") or 0, PerDE(g, "essenz") or 0, PerDE(g, "splitter") or 0, g.over or 0)
        end
        out[#out + 1] = b .. " MIT: " .. f(m)
        out[#out + 1] = b .. " OHNE: " .. f(o)
        if m and o and m.n > 0 and o.n > 0 then
            local dm = (PerDE(m, "staub") + PerDE(m, "essenz")) - (PerDE(o, "staub") + PerDE(o, "essenz"))
            out[#out + 1] = string.format("%s Unterschied Staub+Essenz je Entzauberung: %+.2f (mit %d / ohne %d)%s", b, dm, m.n, o.n,
                (m.n < 40 or o.n < 40) and " – noch zu wenige (je 40+)" or "")
        end
    end
    if #out == 0 then out[1] = "noch keine Entzauberung gezählt" end
    return out
end
S.SummaryLines = SummaryLines

local function BuildExport()
    local d = DB()
    local lines = {}
    lines[#lines + 1] = string.format("GSSalvagerMess %s · %s · Client %s (%s)", VERSION, (date and date("%d.%m.%Y %H:%M")) or "?",
        tostring((GetBuildInfo and select(1, GetBuildInfo())) or "?"), tostring((GetBuildInfo and select(4, GetBuildInfo())) or "?"))
    lines[#lines + 1] = ""
    lines[#lines + 1] = "== Zusammenfassung (Gruppe = Qualität:Stufenband:a/w; Band 1 = bis 15, 2 = 16-20 … 11 = 61-65)"
    for _, s in ipairs(SummaryLines()) do lines[#lines + 1] = "  " .. s end
    local an = {}
    for k in pairs(d.auraNames) do an[#an + 1] = k end
    table.sort(an)
    lines[#lines + 1] = "  erkannte Buffs: " .. (#an > 0 and table.concat(an, ", ") or "keiner")
    lines[#lines + 1] = ""
    lines[#lines + 1] = string.format("== Einträge (%d, neueste zuerst)", #d.log)
    for i = #d.log, 1, -1 do lines[#lines + 1] = d.log[i] end
    d.export = "GSDIAG1|" .. ADDON .. "|" .. VERSION .. "|" .. table.concat(lines, "\n")
    return d.export
end
S.BuildExport = BuildExport

local f = CreateFrame("Frame")
for _, e in ipairs({ "PLAYER_LOGIN", "PLAYER_LOGOUT", "UNIT_SPELLCAST_START", "UNIT_SPELLCAST_SUCCEEDED", "UNIT_SPELLCAST_FAILED",
    "UNIT_SPELLCAST_INTERRUPTED", "LOOT_READY", "LOOT_OPENED", "LOOT_CLOSED", "BAG_UPDATE_DELAYED" }) do f:RegisterEvent(e) end
f:SetScript("OnEvent", function(_, ev, a1, a2, a3)
    if ev == "PLAYER_LOGIN" then DB(); return end
    if ev == "PLAYER_LOGOUT" then BuildExport(); return end
    if ev == "LOOT_READY" or ev == "LOOT_OPENED" then
        local w = S.waiting                           -- 1.1: offene Zählung der vorigen Entzauberung zuerst abschliessen
        if w then S.waiting = nil; Count(w.p, w.mats, FindGone(w.p.bags)) end
        OnLoot(); return
    end
    if ev == "LOOT_CLOSED" or ev == "BAG_UPDATE_DELAYED" then if S.Try then S.Try() end return end
    if a1 ~= "player" then return end
    -- Classic: unit, castGUID, spellID
    local spellID = tonumber(a3)
    if ev == "UNIT_SPELLCAST_START" then OnCastStart(spellID)
    elseif ev == "UNIT_SPELLCAST_SUCCEEDED" then
        if not S.pending and spellID == DE_SPELL then OnCastStart(spellID) end
        OnCastSucceeded(spellID)
    else OnCastFailed(spellID) end
end)
S.frame = f

SLASH_GSSALVAGERMESS1 = "/gssal"
SlashCmdList.GSSALVAGERMESS = function(arg)
    arg = string.lower(arg or "")
    if arg == "leeren" then
        GSSalvagerMessDB = nil; DB(); Say("gelöscht.")
    elseif arg == "buffs" then
        for i = 1, 40 do
            local name, id = AuraAt(i)
            if not name then break end
            Say(string.format("Buff %d: %s (%s)%s", i, name, tostring(id), id == AURA_ID and " ← Salvager" or ""))
        end
        local on = BuffActive()
        Say("Salvager-Buff jetzt aktiv: " .. (on and "ja" or "nein"))
    else
        for _, s in ipairs(SummaryLines()) do Say(s) end
    end
end
