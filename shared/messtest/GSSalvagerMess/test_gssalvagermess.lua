-- Tests für GSSalvagerMess (lua5.1, ohne Spiel). Aufruf: lua5.1 test_gssalvagermess.lua [Pfad zu GSSalvagerMess.lua]
local FILE = arg and arg[1] or "GSSalvagerMess.lua"
local pass, fail = 0, 0
local function check(c, name) if c then pass = pass + 1 else fail = fail + 1; print("FEHLER: " .. name) end end

local ITEMS = {   -- itemID -> quality, ilvl, equipLoc, classID
    [100] = { 2, 28, "INVTYPE_CHEST", 4 }, [101] = { 2, 29, "INVTYPE_LEGS", 4 }, [200] = { 2, 28, "INVTYPE_WEAPON", 2 },
    [300] = { 3, 28, "INVTYPE_CHEST", 4 }, [400] = { 2, 12, "INVTYPE_FEET", 4 },
}
local function L(id) return "|cff1eff00|Hitem:" .. id .. "::::::::60:::::|h[x]|h|r" end

local function World()
    local W = { t = 100, auras = {}, bags = {}, loot = {}, timers = {}, chat = {} }
    local env = setmetatable({}, { __index = _G }); env._G = env
    env.GetTime = function() return W.t end
    env.date = function() return "11.12. 20:00:00" end
    env.GetBuildInfo = function() return "1.60.1", "1", "Dez", 16001 end
    env.DEFAULT_CHAT_FRAME = { AddMessage = function(_, s) W.chat[#W.chat + 1] = s end }
    env.SlashCmdList = {}
    env.CreateFrame = function()
        local fr = {}
        function fr:RegisterEvent() end
        function fr:SetScript(_, fn) W.onEvent = fn end
        return fr
    end
    env.GetContainerNumSlots = function(bag) return bag == 0 and 16 or 0 end
    env.GetContainerItemLink = function(bag, slot) return W.bags[bag .. ":" .. slot] end
    env.GetItemInfo = function(link)
        local id = tonumber(tostring(link):match("item:(%d+)")); local it = ITEMS[id]
        if not it then return nil end
        return "x", link, it[1], it[2], 1, "", "", 1, it[3], "", 1, it[4]
    end
    env.UnitAura = function(_, i) local a = W.auras[i]; if not a then return nil end return a[1], nil, 0, nil, 0, 0, nil, nil, nil, a[2] end
    env.GetNumLootItems = function() return #W.loot end
    env.GetLootSlotLink = function(i) return L(W.loot[i][1]) end
    env.GetLootSlotInfo = function(i) return nil, "x", W.loot[i][2] end
    env.C_Timer = { After = function(s, fn) W.timers[#W.timers + 1] = fn end }
    local chunk = assert(loadfile(FILE)); setfenv(chunk, env); chunk()
    W.env = env
    function W.ev(e, ...) W.onEvent(nil, e, ...) end
    function W.de(slot, loot, opts)
        opts = opts or {}
        W.ev("UNIT_SPELLCAST_START", "player", "g", 13262)
        W.t = W.t + 3
        if opts.fail then W.ev("UNIT_SPELLCAST_INTERRUPTED", "player", "g", 13262); return end
        if not (opts.bagLate or opts.afterClose or opts.never) then W.bags["0:" .. slot] = nil end
        W.loot = loot
        if opts.lootFirst then W.ev("LOOT_READY") ; W.ev("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 13262)
        else W.ev("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 13262); W.ev("LOOT_READY") end
        if opts.bagLate then W.bags["0:" .. slot] = nil; for _, fn in ipairs(W.timers) do fn() end; W.timers = {} end
        if opts.afterClose then W.t = W.t + 0.3; W.bags["0:" .. slot] = nil; W.ev("LOOT_CLOSED") end
        if opts.never then W.t = W.t + 11; local ts = W.timers; W.timers = {}; for _, fn in ipairs(ts) do fn() end end
        W.loot = {}
        W.t = W.t + 2
    end
    return W
end

-- 1) ohne Buff: grüne Rüstung 28 (Band 4 = 26-30), 2 Seelenstaub
local W = World()
W.bags["0:1"] = L(100)
W.de(1, { { 11083, 2 } })
local g = W.env.GSSalvagerMessDB.groups["2:4:a:ohne"]
check(g and g.n == 1 and g.mats[11083].total == 2 and g.over == 0, "ohne Buff gezählt, kein Über-Max")

-- 2) mit Buff (Aura-ID): 3 Seelenstaub -> über Max
W.auras = { { "Boosted Disenchanting", 1283701 } }
W.bags["0:2"] = L(101)
W.de(2, { { 11083, 3 } })
g = W.env.GSSalvagerMessDB.groups["2:4:a:mit"]
check(g and g.n == 1 and g.over == 1, "mit Buff gezählt, 3 Staub = über Max")

-- 3) Beute kommt vor SUCCEEDED (automatisches Plündern)
W.bags["0:3"] = L(100)
W.de(3, { { 11082, 2 } }, { lootFirst = true })
check(W.env.GSSalvagerMessDB.groups["2:4:a:mit"].n == 2, "Beute vor SUCCEEDED wird gezählt")

-- 4) Tasche erst später aktualisiert (C_Timer)
W.auras = {}
W.bags["0:4"] = L(100)
W.de(4, { { 11083, 1 } }, { bagLate = true })
check(W.env.GSSalvagerMessDB.groups["2:4:a:ohne"].n == 2, "Tasche später aktualisiert: richtige Gruppe")

-- 5) abgebrochener Zauber zählt nicht; fremdes Beute-Fenster (Monster) zählt nicht
W.bags["0:5"] = L(100)
W.de(5, { { 11083, 2 } }, { fail = true })
W.t = W.t + 30
W.loot = { { 2589, 3 } }; W.ev("LOOT_READY"); W.loot = {}
check(W.env.GSSalvagerMessDB.groups["2:4:a:ohne"].n == 2, "Abbruch und Monster-Beute nicht gezählt")

-- 6) Waffe getrennt, Splitter/Blau eigene Gruppe, Band 1 (bis 15)
W.bags["0:6"] = L(200); W.de(6, { { 10939, 2 } })
W.bags["0:7"] = L(300); W.de(7, { { 11084, 1 } })
W.bags["0:8"] = L(400); W.de(8, { { 10940, 2 } })
local G = W.env.GSSalvagerMessDB.groups
check(G["2:4:w:ohne"] and G["2:4:w:ohne"].n == 1, "Waffe eigene Gruppe")
check(G["3:4:a:ohne"] and G["3:4:a:ohne"].kinds.splitter == 1, "Blau eigene Gruppe, Splitter gezählt")
check(G["2:1:a:ohne"] and G["2:1:a:ohne"].over == 0, "Band 1: 2 Staub ist nicht über Max")

-- 7) Buff nur über Namen erkannt (andere ID)
W.auras = { { "Verstärktes Entzaubern", 999 } }
W.bags["0:9"] = L(100); W.de(9, { { 11083, 2 } })
check(G["2:4:a:mit"].n == 3, "Buff über Namen erkannt")
check(W.env.GSSalvagerMessDB.auraNames["Verstärktes Entzaubern (999)"], "Buff-Name festgehalten")

-- 8) Zusammenfassung mit Unterschied, Export
local sum = table.concat(W.env.GSSalvagerMess.SummaryLines(), "\n")
check(sum:find("2:4:a Unterschied", 1, true) ~= nil, "Unterschied mit/ohne in der Zusammenfassung")
check(sum:find("noch zu wenige", 1, true) ~= nil, "Hinweis zu wenige Fälle")
W.ev("PLAYER_LOGOUT")
local ex = W.env.GSSalvagerMessDB.export
check(ex:sub(1, 23) == "GSDIAG1|GSSalvagerMess|", "Export-Kopf GSDIAG1")
check(ex:find("== Einträge", 1, true) ~= nil and ex:find("ÜBER-MAX", 1, true) ~= nil, "Export mit Einträgen")

-- 9) Befehle, keine fremden Globalen
W.env.SlashCmdList.GSSALVAGERMESS(""); W.env.SlashCmdList.GSSALVAGERMESS("buffs")
check(#W.chat > 3, "Befehle antworten")
W.env.SlashCmdList.GSSALVAGERMESS("leeren")
check(next(W.env.GSSalvagerMessDB.groups) == nil, "leeren")
local allowed = { GSSalvagerMessDB = true, GSSalvagerMess = true, SLASH_GSSALVAGERMESS1 = true }
for k in pairs(W.env) do
    if not allowed[k] and type(k) == "string" and k:match("^GS") then check(false, "fremde Globale " .. k) end
end

-- 9b) 1.1: Teil verschwindet erst beim Schliessen des Beute-Fensters (Forever); Teil nie gefunden -> trotzdem gezählt als "?"
local V = World()
V.auras = { { "Verbesserte Entzauberung", 1283701 } }
V.bags["0:1"] = L(100); V.de(1, { { 11083, 6 } }, { afterClose = true })
check(V.env.GSSalvagerMessDB.groups["2:4:a:mit"] and V.env.GSSalvagerMessDB.groups["2:4:a:mit"].over == 1, "1.1: Teil nach LOOT_CLOSED erkannt, 6 Staub über Max")
V.bags["0:2"] = L(100); V.de(2, { { 11083, 2 } }, { never = true })
check(V.env.GSSalvagerMessDB.groups["?:?:?:mit"] and V.env.GSSalvagerMessDB.groups["?:?:?:mit"].n == 1, "1.1: nie gefunden -> nach 10 s als ? gezählt")
-- zwei Entzauberungen kurz hintereinander, das erste Teil verschwindet erst nach der zweiten Beute
V.bags["0:3"] = L(100); V.bags["0:4"] = L(101)
V.ev("UNIT_SPELLCAST_START", "player", "g", 13262); V.t = V.t + 3
V.loot = { { 11083, 3 } }; V.ev("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 13262); V.ev("LOOT_READY"); V.loot = {}
V.bags["0:3"] = nil
V.ev("UNIT_SPELLCAST_START", "player", "g", 13262); V.t = V.t + 3
V.bags["0:4"] = nil
V.loot = { { 11083, 4 } }; V.ev("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 13262); V.ev("LOOT_READY"); V.loot = {}
V.ev("LOOT_CLOSED")
check(V.env.GSSalvagerMessDB.groups["2:4:a:mit"].n == 3, "1.1: zwei schnelle Entzauberungen beide gezählt")

-- 10) Zufallslauf: 2000 Entzauberungen, Summen gehen auf
local R = World()
math.randomseed(7)
local tot = { mit = 0, ohne = 0 }
for i = 1, 2000 do
    local buff = math.random() < 0.5
    R.auras = buff and { { "Boosted Disenchanting", 1283701 } } or {}
    R.bags["0:1"] = L(100)
    local q = math.random(1, 2) + ((buff and math.random() < 0.4) and 1 or 0)
    R.de(1, { { 11083, q } })
    local k = buff and "mit" or "ohne"
    tot[k] = tot[k] + q
end
local GR = R.env.GSSalvagerMessDB.groups
check(GR["2:4:a:mit"].kinds.staub == tot.mit and GR["2:4:a:ohne"].kinds.staub == tot.ohne, "Zufall: Summen gehen auf")
check(GR["2:4:a:mit"].n + GR["2:4:a:ohne"].n == 2000, "Zufall: alle 2000 gezählt")

print(string.format("GSSalvagerMess-Tests: %d OK, %d FEHLER", pass, fail))
os.exit(fail == 0 and 0 or 1)
