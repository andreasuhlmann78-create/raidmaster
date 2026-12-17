-- Testroutine im Mock komplett laufen lassen
local dir = arg[0]:match("^(.*)/[^/]*$") or "."
-- Spielversion: FOREVER=1 (WoW Forever 1.60.1), sonst FLAVOR=era (Classic Era 1.15) oder FLAVOR=tbc (TBC Classic 2.5)
if os.getenv("FOREVER") == "1" then
    function GetBuildInfo() return "1.60.1", "60001", "Nov 1 2026", 16001 end
    WOW_PROJECT_ID, WOW_PROJECT_CAMELOT = 99, 99
    IS_SECRET = {}
    function issecretvalue(v) return v ~= nil and IS_SECRET[v] == true end
elseif os.getenv("FLAVOR") == "tbc" then
    function GetBuildInfo() return "2.5.4", "44833", "Jun 1 2024", 20504 end
    WOW_PROJECT_ID, WOW_PROJECT_BURNING_CRUSADE_CLASSIC, WOW_PROJECT_CLASSIC = 5, 5, 2
else
    function GetBuildInfo() return "1.15.7", "61000", "Jun 1 2025", 11507 end
    WOW_PROJECT_ID, WOW_PROJECT_CLASSIC = 2, 2
end
local function tocField(addon, field)
    local root = addon == "LevelPilot" and arg[1] or os.getenv("PACKDIR")
    local f = io.open(root .. "/" .. addon .. ".toc") if not f then return nil end
    local t = f:read("*a") f:close()
    return t:match("## " .. field .. ":%s*([^\r\n]+)")
end
C_AddOns = C_AddOns or {}
C_AddOns.GetAddOnMetadata = tocField
C_AddOns.IsAddOnLoaded = function(a) return a == "LevelPilot" or a == "LevelPilot_Data" end
GetZoneText = GetZoneText or function() return "Durotar" end
GetSubZoneText = GetSubZoneText or function() return "" end
GetRealZoneText = GetRealZoneText or function() return "Durotar" end
GetRealmName = GetRealmName or function() return "Testrealm" end
dofile(dir .. "/mock2.lua")
local LP = NS
print("== Testmodus: " .. tostring(_G.GoldSentinelDev and _G.GoldSentinelDev.IsDev and _G.GoldSentinelDev:IsDev("LevelPilot")) .. " LP._dev " .. tostring(LP._dev))
Advance(90)
for i, m in ipairs(CHAT or {}) do print("== CHAT " .. i .. ": " .. tostring(m):sub(1, 220)) end
