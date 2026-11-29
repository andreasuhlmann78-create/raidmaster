# Nachbau TS-M1-ERR1: geschützte Werte, deren "boolescher Test" wirft (wie im Client Forever)
# Lua 5.1 kennt keinen Metamethoden-Haken für Wahrheitstests – darum ein Zeilen-Haken: steht in der gerade ausgeführten Zeile von
# Messung.lua eine lokale Variable mit geschütztem Wert in and/or/not/if…then, wirft er wie der Client.
import sys
from lupa.lua51 import LuaRuntime
path = sys.argv[1]
src = open(path, encoding="utf-8").read()
lua = LuaRuntime(unpack_returned_tuples=True)
lua.globals().M1SRC = src
lua.globals().M1LINES = lua.table_from(src.split("\n"))
print(lua.execute(r'''
local SB = newproxy(false)   -- geschützter Wahrheitswert
local SN = newproxy(false)   -- geschützte Zahl
local function IsS(v) return v == SB or v == SN end
local lines = M1LINES
local function boolctx(t, n)
  -- jede Stelle von n: wird n selbst als Wahrheitswert benutzt? (nicht: Vergleich n == …/… == n, Aufruf-Argument, Feldzugriff)
  local init = 1
  while true do
    local a, b = t:find("%f[%w_.:]" .. n .. "%f[^%w_]", init)
    if not a then return false end
    init = b + 1
    local left, right = t:sub(1, a - 1), t:sub(b + 1)
    local cmpR = right:find("^%s*[=~]=") or right:find("^%s*[<>]")
    local cmpL = left:find("[=~<>]=%s*$") or left:find("[<>]%s*$")
    local kwL = left:find("%f[%w_]and%s+$") or left:find("%f[%w_]or%s+$") or left:find("%f[%w_]not%s+$")
      or left:find("%f[%w_]if%s+$") or left:find("%f[%w_]elseif%s+$") or left:find("%f[%w_]while%s+$")
    local kwR = right:find("^%s+and%f[^%w_]") or right:find("^%s+or%f[^%w_]") or right:find("^%s+then%f[^%w_]")
    if (kwL and not cmpR) or (kwR and not cmpL and not left:find("[%(,]%s*$")) then return true end
  end
end
local hits = {}
local function hook(ev, line)
  local info = debug.getinfo(2, "S")
  if not info or info.source ~= "=Messung.lua" then return end
  local t = lines[line] or ""
  for i = 1, 250 do
    local n, v = debug.getlocal(2, i)
    if not n then break end
    if IsS(v) and n:sub(1,1) ~= "(" and boolctx(t, n) then
      hits[#hits + 1] = "Messung.lua:" .. line .. ": local '" .. n .. "'"
      error("Messung.lua:" .. line .. ": attempt to perform boolean test on local '" .. n .. "' (a secret boolean value)", 0)
    end
  end
end
-- Nachbau-Umgebung
ThreatSentinelDB = {}
date = os.date
local ns = { version = "x", flavor = "forever", db = {}, groupUnits = {}, blocked = {}, errorCount = 0, class = "WARRIOR" }
ns.L = setmetatable({}, { __index = function(_, k) return k end })
ns.IsSecret = function(v) return IsS(v) end
ns.Safe = function(v, d) if IsS(v) then return d, true end return v, false end
function ns:On() end
function ns:IsDev() return false end
function ns:ThreatMode() return "DISPLAY" end
function ns:MyRole() return "TANK" end
function ns:Print() end
function ns:PLHit() end
function ns:RequireDev() return false end
ns.diag = 0
ns.Diag = function() ns.diag = ns.diag + 1 end
local uf = { aggroHighlight = { IsShown = function() return SB end } }
local plates = { { namePlateUnitToken = "nameplate1", UnitFrame = uf }, { namePlateUnitToken = "nameplate2", UnitFrame = uf } }
ns.API = {
  C_NamePlate = { GetNamePlates = function() return plates end },
  UnitCanAttack = function() return true end,
  UnitIsUnit = function() return SB end,
  UnitExists = function() return true end,
  UnitThreatSituation = function() return 3 end,
  UnitDetailedThreatSituation = function() return SB, SN, SN, SN, SN end,
  IsInInstance = function() return true, "party" end,
  GetInstanceInfo = function() return "x", "party", 1, "n", 5, 0, false, 47 end,
  InCombatLockdown = function() return true end,
  -- TS-M1-c: Lage und Mob-Art, ebenfalls geschützt (strengster Fall)
  UnitLevel = function() return SN end,
  UnitClassification = function() return SB end,
  UnitAffectingCombat = function() return SB end,
  IsInRaid = function() return SB end,
  GetNumGroupMembers = function() return SN end,
  debugprofilestop = function() return os.clock() * 1000 end,
}
local chunk = assert(loadstring(M1SRC, "=Messung.lua"))
chunk("ThreatSentinel", ns)
local M1 = ns.M1
debug.sethook(hook, "l")
local ok1, e1 = pcall(function() M1:BeginFight() end)
local ok2, e2 = pcall(function() M1:FightPass() end)
local ok3, e3 = pcall(function() M1:EndFight() end)
debug.sethook()
local run = ThreatSentinelDB.m1 and ThreatSentinelDB.m1.runs and ThreatSentinelDB.m1.runs[1]
return string.format("Kampfbeginn %s · Durchlauf %s%s · Kampfende %s · geschützte Tests gefunden %d%s · Messung aus %s, Protokoll %d · gespeichert: %s",
  tostring(ok1), tostring(ok2), ok2 and "" or (" (" .. tostring(e2) .. ")"), tostring(ok3), #hits, #hits > 0 and (" [" .. table.concat(hits, ", ") .. "]") or "",
  tostring(M1.off == true), ns.diag, run and (tostring(run.p) .. " | tMe " .. tostring(run.q and run.q:match("tMe=([^;]+)"))) or "-")
'''))
