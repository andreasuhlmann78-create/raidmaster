-- T261-Nachbau: Ereignis-Sturm nach dem Einloggen, zählt Neuplanungen (P:Replan) und fertige Planungen (DoReplan)
local dir = arg[0]:match("^(.*)/[^/]*$") or "."
PRE_RUN = function(LP)
  local P = LP.Planner
  local calls, runs, cpu = 0, 0, 0
  local oR = P.Replan
  P.Replan = function(self, ...) calls = calls + 1 return oR(self, ...) end
  local oD = P.DoReplan
  P.DoReplan = function(self, ...) runs = runs + 1 local t = os.clock() local r = { oD(self, ...) } cpu = cpu + (os.clock() - t) return unpack(r) end
  Advance(5, 0.05)
  calls, runs, cpu = 0, 0, 0
  local gap = tonumber(os.getenv("EVGAP") or "0.5")
  local t = 0
  while t < 60 do
    FireEvent(os.getenv("EV") or "QUEST_LOG_UPDATE")
    Advance(gap, 0.05) t = t + gap
  end
  Advance(5, 0.05)
  print(("== EV %s alle %.2f s, 60 s: P:Replan %d×, Planungen (DoReplan) %d×, Rechenzeit DoReplan %.0f ms"):format(os.getenv("EV") or "QUEST_LOG_UPDATE", gap, calls, runs, cpu * 1000))
  os.exit(0)
end
dofile(dir .. "/test40n.lua")
