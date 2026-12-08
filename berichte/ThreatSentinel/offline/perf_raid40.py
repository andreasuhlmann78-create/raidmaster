"""TU9 – ThreatSentinel-Testroutine offline im nachgebauten Spiel der Addon-Prüfung (addon-check/ladetest.py).
Aufruf (aus dem raidmaster-Repo):
    mkdir -p /tmp/ts && unzip -o -q download/ThreatSentinel-<Version>.zip -d /tmp/ts
    python3 -I berichte/ThreatSentinel/offline/routine_offline.py /tmp/ts/ThreatSentinel Forever     # oder Era, dazu optional ein Bereich (a … k, u)
    python3 -I berichte/ThreatSentinel/offline/routine_offline.py download/ThreatSentinel-<Version>.zip Era
    python3 -I berichte/ThreatSentinel/offline/routine_offline.py                 # neueste download/ThreatSentinel-*.zip, Forever
    TS_FRAME_MS=0 python3 -I … Forever alles   # Pause nach jeder Prüfung (Coroutine-Weg von "/ts testroutine alles")
Läuft dieselbe Routine wie /ts testroutine im Spiel, mit simulierten Kämpfen (Lagen als Zeitreihe, Zufallsfälle).
Die Nachbildung ist gutmütig (Frames ohne Rechtecke, kein echter Chat): Fälle, die nur im echten Client gehen, sind
SKIP/CLIENT; die Liste NACHBILDUNG unten nennt die Fälle, die in der Nachbildung aus bekannten Gründen FEHLER sind.
Ende: Zeile "Offline: FEHLER ausserhalb der Nachbildungs-Liste: n" und Rückgabewert 1, wenn n > 0.
Braucht Python 3 mit lupa (pip install lupa).
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "addon-check")))
import ladetest as LT
from lupa.lua51 import LuaRuntime

# Argumente: [ZIP oder Ordner] [Forever|Era] [Bereich]. Ohne Quelle (oder mit Forever/Era als erstem Argument):
# die neueste download/ThreatSentinel-*.zip. Eine ZIP wird in einen leeren Arbeitsordner ausgepackt.
import glob, re as _re, tempfile, zipfile
args = sys.argv[1:]
src = None
if args and args[0] not in ("Forever", "Era"):
    src = args.pop(0)
if not src:
    def _ver(p):
        m = _re.search(r"ThreatSentinel-([\d.]+)\.zip$", p)
        return tuple(int(x) for x in m.group(1).split(".")) if m else ()
    zips = sorted(glob.glob(os.path.join(HERE, "..", "..", "..", "download", "ThreatSentinel-*.zip")), key=_ver)
    if not zips:
        sys.exit("keine download/ThreatSentinel-*.zip gefunden")
    src = zips[-1]
if src.lower().endswith(".zip"):
    work = tempfile.mkdtemp(prefix="ts-offline-")
    with zipfile.ZipFile(src) as z:
        z.extractall(work)
    folder = os.path.join(work, "ThreatSentinel")
    print("Quelle: " + os.path.basename(src))
else:
    folder = src
flavor = {"Forever": "WoW Forever", "Era": "Classic Era"}[args[0] if len(args) > 0 else "Forever"]
area = args[1] if len(args) > 1 else ""

toc = open(os.path.join(folder, "ThreatSentinel.toc"), encoding="utf-8").read()
files = [l.strip() for l in toc.splitlines() if l.strip().endswith(".lua")]

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute('GS_LOCALE = "deDE"')
lua.execute(LT.MOCK)
lua.execute(LT.FLAVOR_LUA[flavor])
g = lua.globals()
g.GS_OWN = lua.table_from({"ThreatSentinelDB": True})
g.GS_PREFIX = lua.table_from(["ThreatSentinel", "GoldSentinel", "Threat"])
lua.execute(LT.GLOBALS_GUARD.replace("local own, ownPrefix = ...", "local own, ownPrefix = GS_OWN, GS_PREFIX"))
# reichere Frames (nur lokal, für Plakettentests): Grösse, Ebene, Farbe, Animationen, Deckkraft
lua.execute("""
local MT = getmetatable(CreateFrame("Frame"))
local oldIndex = MT.__index
MT.__index = function(t, k)   -- eigene Felder (klein geschrieben) wie im Spiel: nil statt Attrappe
  if type(k) == "string" and k:match("^[a-z_]") and rawget(MT, k) == nil then return nil end
  return oldIndex(t, k)
end
function MT:SetScale(s) self._scale = s end
function MT:SetAttribute(k, v) local a = rawget(self, "_attr") or {}; rawset(self, "_attr", a); a[k] = v end
function MT:GetAttribute(k) local a = rawget(self, "_attr"); return a and a[k] end
function MT:SetShown(v) if v then self:Show() else self:Hide() end end
function MT:GetScale() return rawget(self, "_scale") or 1 end
function MT:SetFrameStrata(s) self._strata = s end
function MT:GetFrameStrata() return rawget(self, "_strata") or "MEDIUM" end
function MT:SetVertexColor(r, g, b, a) self._vc = { r, g, b, a } end
function MT:GetVertexColor() local v = rawget(self, "_vc") or { 1, 1, 1, 1 }; return v[1], v[2], v[3], v[4] end
function MT:SetStatusBarColor(r, g, b, a) self._sbc = { r, g, b, a } end
function MT:GetStatusBarColor() local v = rawget(self, "_sbc") or { 1, 1, 1, 1 }; return v[1], v[2], v[3], v[4] end
function MT:Play() self._playing = true end
function MT:Stop() self._playing = false end
function MT:IsPlaying() return rawget(self, "_playing") or false end
function MT:SetAlpha(a) self._alpha = a end
function MT:GetAlpha() return rawget(self, "_alpha") or 1 end
""")
# Zeitgeber: Warteschlange, die der Prüfstand abarbeitet
lua.execute("""
GS_QUEUE = {}
C_Timer = { After = function(d, fn) GS_QUEUE[#GS_QUEUE + 1] = fn end,
            NewTicker = function() return { Cancel = function() end } end,
            NewTimer = function(d, fn) GS_QUEUE[#GS_QUEUE + 1] = fn; return { Cancel = function() end } end }
""")
ns = lua.table()
for f in files:
    src = open(os.path.join(folder, f), encoding="utf-8").read()
    fn = lua.eval("function(src, name, ns) local f, e = loadstring(src, '@' .. name); if not f then error(e) end; return f('ThreatSentinel', ns) end")
    fn(src, f, ns)
lua.execute("""local ok, e = pcall(GS_Fire, 'ADDON_LOADED', 'ThreatSentinel'); if not ok then print('ADDON_LOADED: ' .. tostring(e)) end
local ok2, e2 = pcall(GS_Fire, 'PLAYER_LOGIN'); if not ok2 then print('PLAYER_LOGIN: ' .. tostring(e2)) end""")
g.TSNS = ns
g.PERF_MODE = os.environ.get("PERF_MODE", "open")
if os.environ.get("PERF_BUDGET"): g.PERF_BUDGET = os.environ.get("PERF_BUDGET")
# TR-ALLE: TS_FRAME_MS=0 zwingt eine Pause nach jeder Prüfung (prüft, dass nie über pcall hinweg abgegeben wird)
g.TS_FRAME_MS = float(os.environ["TS_FRAME_MS"]) if os.environ.get("TS_FRAME_MS") else False
out = lua.execute("""
local ns = TSNS
GoldSentinelDev.IsDev = function(self) assert(self == GoldSentinelDev, "IsDev ohne self"); return true end
GoldSentinelDev.Require = function() return true end
local printed = {}
ns.Print = function(_, m) printed[#printed + 1] = tostring(m) end
if TS_FRAME_MS then ns.Routine.FRAME_MS = TS_FRAME_MS end

local R = ns.Routine
local H = R.H
local Scene = H.Scene
local clock = os.clock
local MODE = PERF_MODE or "open"
local function Raid(sc, n)
  sc.raid = n; sc.group = {}; sc.alias.raid1 = "player"
  for i = 2, n do
    sc.units["raid" .. i] = { name = "Raider" .. i, player = true, class = (i % 4 == 0) and "PRIEST" or "MAGE",
      role = (i % 4 == 0) and "HEALER" or "DAMAGER", combat = true, power = 0 }
  end
  sc.units.raid2.role, sc.units.raid2.class, sc.units.raid2.power = "TANK", "WARRIOR", 1
end
local function stats(t)
  table.sort(t)
  local n, sum = #t, 0
  for _, v in ipairs(t) do sum = sum + v end
  local function q(p) return t[math.max(1, math.ceil(n * p))] end
  return string.format("n %d, Mittel %.3f, Median %.3f, 95%% %.3f, 99%% %.3f, max %.3f ms, über 1 ms: %d", n, sum / n, q(0.5), q(0.95), q(0.99), t[n],
    (function() local c = 0; for _, v in ipairs(t) do if v > 1 then c = c + 1 end end return c end)())
end
ns.routineRunning = true
ns.Threat.Clock = function() return os.clock() * 1000 end   -- echte Uhr im Nachbau (sonst greift das Zeitbudget nie)
if PERF_BUDGET then ns.Threat.BUDGET_MS = tonumber(PERF_BUDGET) end
-- 1) Eichung: wie TU1-L04t (Spiel 2.5.19–2.5.21: 3,34–3,40 ms)
local sc = Scene.New(40); Raid(sc, 40)
for i = 1, 40, 3 do Scene.Hold(sc, "tsfake" .. i, "raid" .. (3 + i % 30)) end
local cal = Scene.Run(sc, function()
  ns.simAccess = "open"
  ns.Threat:Tick()
  local t0 = clock()
  for k = 1, 3 do ns.Threat:Tick() end
  return (clock() - t0) * 1000 / 3
end)
printed[#printed + 1] = string.format("EICHUNG TU1-L04t Nachbau %.3f ms je Durchlauf (Spiel 3,34–3,40 ms)", cal)
-- 2) Kampf 5 Min.: Schlachtzug 40, 40 Mobs, Durchlauf alle 0,25 s (1200), je Durchlauf 10 Bedrohungs-Ereignisse (12 000)
local sc2 = Scene.New(40); Raid(sc2, 40)
if MODE == "secret" then sc2.secret = true end
local ticks, evs, mem0, mem1 = {}, {}, 0, 0
Scene.Run(sc2, function()
  ns.simAccess = (MODE == "secret") and "secret" or "open"
  ns.Threat:Tick()
  collectgarbage("collect")   -- nur im Nachbau, vor der Messung
  PROF = {}
  local function wrap(tbl, name, label)
    local orig = tbl[name]
    if type(orig) ~= "function" then return end
    local function after(label, g, ...) PROF[label] = (PROF[label] or 0) + collectgarbage("count") - g; return ... end
    tbl[name] = function(...) local g = collectgarbage("count"); return after(label, g, orig(...)) end
  end
  for _, w in ipairs({ { ns.Threat, "Evaluate" }, { ns.Plates, "Update" }, { ns.Alerts, "Evaluate" }, { ns.HUD, "Update" },
      { ns, "TankUnit" }, { ns, "SameUnit" }, { ns, "Compat" }, { ns, "ThreatMode" }, { ns.Threat, "BuildHint" }, { ns, "Diag" },
      { ns.Log or {}, "Record" }, { ns.Log or {}, "Mob" }, { ns.Sync or {}, "Claim" }, { ns, "IsDev" }, { ns.Meter or {}, "Render" } }) do
    if w[1] then wrap(w[1], w[2], tostring(w[2])) end
  end
  mem0 = collectgarbage("count")
  for s = 1, 1200 do
    if s % 20 == 0 then
      for i = 1, 40, 7 do
        if (s / 20) % 2 == 0 then Scene.Hold(sc2, "tsfake" .. i, "player", { raid5 = 95 })
        else Scene.Hold(sc2, "tsfake" .. i, "raid" .. (3 + i % 30), { player = 80 }) end
      end
    end
    collectgarbage("stop"); local g0 = collectgarbage("count")
    local t0 = clock(); ns.Threat:Tick(); ticks[#ticks + 1] = (clock() - t0) * 1000
    gTick = (gTick or 0) + collectgarbage("count") - g0; collectgarbage("restart")
    evalSum = (evalSum or 0) + (ns.Threat.lastEvaluated or 0)
    for e = 1, 10 do
      local u = "tsfake" .. ((s * 10 + e) % 40 + 1)
      local t1 = clock()
      collectgarbage("stop"); local g1 = collectgarbage("count")
      ns.Threat:EvalOne(u)
      gEv = (gEv or 0) + collectgarbage("count") - g1; collectgarbage("restart")
      if ns.M1 then ns.M1:OnThreatEvent("UNIT_THREAT_LIST_UPDATE", u) end
      evs[#evs + 1] = (clock() - t1) * 1000
    end
  end
  mem1 = collectgarbage("count")
  collectgarbage("stop")
  local gs = collectgarbage("count")
  for k = 1, 100 do
    for i = 1, 24 do
      local mob = "tsfake" .. i
      for _, u in ipairs(ns.groupUnits) do pcall(ns.API.UnitDetailedThreatSituation, u, mob) end
    end
  end
  SCENE_KB = (collectgarbage("count") - gs) / 100
  local fr = CreateFrame("Frame", nil, UIParent)
  local tx = fr:CreateTexture()
  collectgarbage("stop"); local gm = collectgarbage("count")
  for k = 1, 1000 do fr:ClearAllPoints(); fr:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 1, 2); fr:SetAlpha(0.5); tx:SetVertexColor(1, 0, 0, 1); fr:Show() end
  MOCK_KB = (collectgarbage("count") - gm) / 1000
  collectgarbage("restart")
  collectgarbage("restart")
end)
printed[#printed + 1] = "MODUS " .. MODE .. " (Modus des Addons im Kampf: " .. tostring(ns:ThreatMode()) .. ")"
printed[#printed + 1] = "DURCHLAUF (Tick) " .. stats(ticks)
printed[#printed + 1] = "EREIGNIS (UNIT_THREAT_LIST_UPDATE) " .. stats(evs)
printed[#printed + 1] = string.format("BEWERTET je Durchlauf im Mittel %.1f Mobs, Stand höchstens %s Durchläufe alt, Budget %s ms", (evalSum or 0) / 1200, tostring(ns.Threat.maxWait), tostring(ns.Threat.BUDGET_MS))
printed[#printed + 1] = string.format("NEU ANGELEGT: je Durchlauf %.2f KB, je Ereignis %.3f KB", (gTick or 0) / 1200, (gEv or 0) / 12000)
printed[#printed + 1] = string.format("NACHBILDUNG Fenster-Aufrufe (ClearAllPoints+SetPoint+SetAlpha+SetVertexColor+Show): %.3f KB je Satz", MOCK_KB or -1)
printed[#printed + 1] = string.format("NACHBILDUNG allein (UnitDetailedThreatSituation 40 x 24, ohne Addon): %.2f KB", SCENE_KB or -1)
do local ks = {} for k in pairs(PROF) do ks[#ks+1]=k end table.sort(ks, function(a,b) return PROF[a] > PROF[b] end) for i=1, math.min(15,#ks) do printed[#printed+1] = string.format("PROFIL %-14s %9.0f KB", ks[i], PROF[ks[i]]) end end
printed[#printed + 1] = string.format("SPEICHER +%.0f KB in 5 Min. (ohne Bereinigung dazwischen)", mem1 - mem0)
printed[#printed + 1] = string.format("FAKTOR Spiel/Nachbau %.2f (3,37 / %.3f)", 3.37 / cal, cal)
return table.concat(printed, "\\n")
""")
print(out)

# Fälle, die nur in der Nachbildung FEHLER sind (die Nachbildung kann das Spiel dort nicht nachstellen)
NACHBILDUNG = {
    "T02": "Version aus der .toc: GetAddOnMetadata liefert in der Nachbildung nichts",
    "T09": "Ereignis-Anmeldung: Ereignisse der Nachbildung",
    "T20": "UnitIsUnit der Nachbildung vergleicht nicht wie das Spiel",
    "T34": "Positionen: Frames der Nachbildung merken keine Ankerpunkte",
    "T39": "UnitDetailedThreatSituation der Nachbildung liefert Werte ohne Ziel",
    "T133": "Prefix-Anmeldung der Nachbildung",
}
import re
report = out.split("----")[0]
bad = []
for line in report.splitlines():
    m = re.match(r"\s*\[FEHLER\] (\S+)", line)
    if m and m.group(1) not in NACHBILDUNG:
        bad.append(line.strip())
for b in bad:
    print("AUSSERHALB: " + b)
print("Offline: FEHLER ausserhalb der Nachbildungs-Liste: %d" % len(bad))
sys.exit(1 if bad else 0)
