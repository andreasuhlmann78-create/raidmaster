local dir = arg[0]:match("^(.*)/[^/]*$") or "."
PRE_RUN = function(LP)
  local P, Dg, Geo = LP.Planner, LP.Danger, LP.Geo
  Advance(5, 0.05)
  Dg:Build()
  local gi, gn, gw = Geo:ToWorld(1434, 35.7, 10.5)
  local goal = { inst = gi, n = gn, w = gw, map = 1434 }
  local starts = { {1434, 32.5, 29.2, "Grom'gol"}, {1434, 27, 77, "Beutebucht"}, {1431, 50, 50, "Dämmerwald Mitte"}, {1431, 20, 40, "Dämmerwald West"},
                   {1431, 75, 45, "Dunkelhain"}, {1434, 45, 25, "STV Ost"}, {1436, 50, 50, "Westfall"}, {1433, 30, 50, "Rotkamm"} }
  for _, s in ipairs(starts) do
    local si, sn, sw = Geo:ToWorld(s[1], s[2], s[3])
    local plan = P.PlanPath(si, sn, sw, s[1], goal)
    local txt = plan and P.PlanText(plan) or "kein Plan"
    local d = plan and plan.danger
    local extra = ""
    if d and d.level >= Dg.TOWN then
      local hitp
      for _, p in ipairs((Dg.places or {})[d.inst] or {}) do if math.abs(p.n - d.n) < 1 and math.abs(p.w - d.w) < 1 then hitp = p end end
      extra = hitp and (" ORT map %s npcs %d pts %d r %.0f"):format(tostring(hitp.map), hitp.npcs, hitp.pts, hitp.r) or " Zelle (Wache)"
      local m = Geo:ZoneAt(d.inst, d.n, d.w) local x, y = m and Geo:ToMap(m, d.inst, d.n, d.w)
      extra = extra .. (" bei %s %.1f,%.1f"):format(tostring(m), x or -1, y or -1)
    end
    print(("== %s: %s%s"):format(s[4], txt:gsub("\n", " | "), extra))
  end
  os.exit(0)
end
dofile(dir .. "/test40n.lua")
