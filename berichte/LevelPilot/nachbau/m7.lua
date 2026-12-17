local dir = arg[0]:match("^(.*)/[^/]*$") or "."
PRE_RUN = function(LP)
  local P, Geo = LP.Planner, LP.Geo
  Advance(5, 0.05)
  local names = {}
  for k, tx in pairs(LP.db.taxi or {}) do names[#names+1] = k .. "@" .. tostring(tx.map) end
  for k, tx in pairs(LP.Seed.taxi or {}) do if not (LP.db.taxi or {})[k] then names[#names+1] = "S:" .. k .. "@" .. tostring(tx.map) end end
  table.sort(names)
  if os.getenv("LIST") then print("== FP " .. table.concat(names, " | ")) os.exit(0) end
  local known = {}
  for w in (os.getenv("KNOWN") or ""):gmatch("[^;]+") do known[w] = true end
  LP.char.taxiKnown = known
  LP.db.taxi = LP.db.taxi or {}
  for k in pairs(known) do if not LP.db.taxi[k] and LP.Seed.taxi and LP.Seed.taxi[k] then LP.db.taxi[k] = LP.Seed.taxi[k] end end
  local GM, GX, GY = tonumber(os.getenv("GM") or 1443), tonumber(os.getenv("GX") or 55.4), tonumber(os.getenv("GY") or 55.8)
  local gi, gn, gw = Geo:ToWorld(GM, GX, GY)
  local si, sn, sw = Geo:ToWorld(1454, tonumber(os.getenv("SX") or 45), tonumber(os.getenv("SY") or 60))
  LP.Planner.NAV_EXPAND = tonumber(os.getenv("NAVEX") or LP.Planner.NAV_EXPAND)
  local tp0 = os.clock() local plan = P:TravelPlan(si, sn, sw, 1454, { inst = gi, n = gn, w = gw, map = GM }) local tpms = (os.clock() - tp0) * 1000
  local tp1 = os.clock() P:TravelPlan(si, sn, sw, 1454, { inst = gi, n = gn, w = gw, map = GM }) print(("== Zeit TravelPlan %.0f ms, zweiter Aufruf %.0f ms"):format(tpms, (os.clock() - tp1) * 1000))
  print("== loading " .. tostring(LP.Graph.loading))
  for _, ex in ipairs({ 4000, 20000, 100000 }) do local p2, k2 = LP.Graph:Path(si, sn, sw, 1454, gi, gn, gw, 1443, ex) print(("== expand %d: %s %d Punkte"):format(ex, tostring(k2), #(p2 or {}))) end
  LP.Planner.NAV_EXPAND = tonumber(os.getenv("NAVEX") or LP.Planner.NAV_EXPAND) local t0 = os.clock() local path, kind = LP.Graph:Path(si, sn, sw, 1454, gi, gn, gw, 1443, LP.Planner.NAV_EXPAND) print(("== Wegsuche %.0f ms"):format((os.clock()-t0)*1000))
  local tot, big = 0, {}
  for j = 2, #(path or {}) do local a, b = path[j-1], path[j] local d = Geo:Dist(a[2], a[3], b[2], b[3]) tot = tot + d
    if d > 300 then local za = Geo:ZoneAt(a[1], a[2], a[3]) local zb = Geo:ZoneAt(b[1], b[2], b[3])
      local xa, ya = Geo:ToMap(za or 1414, a[1], a[2], a[3]) local xb, yb = Geo:ToMap(zb or 1414, b[1], b[2], b[3])
      big[#big+1] = ("%.0f yd %s(%.0f,%.0f)->%s(%.0f,%.0f) via %s"):format(d, tostring(za), xa or -1, ya or -1, tostring(zb), xb or -1, yb or -1, tostring(b.via)) end end
  local zs, last = {}, nil
  for j = 1, #(path or {}) do local z = Geo:ZoneAt(path[j][1], path[j][2], path[j][3]) if z ~= last then zs[#zs+1] = tostring(z) last = z end end
  print(("== WEG %s, %d Punkte, %.0f yd, Zonen %s"):format(tostring(kind), #(path or {}), tot, table.concat(zs, ">")))
  for _, b in ipairs(big) do print("== GROSS " .. b) end
  local tb = LP.db.taxi["Thunder Bluff, Mulgore"]
  local pp = P.PlanPath(si, sn, sw, 1454, { inst = gi, n = gn, w = gw, map = 1443 }, LP.Planner.NAV_EXPAND)
  print("== PLANPATH " .. (pp and P.PlanText(pp):gsub("\n", " | ") or "nil") .. " kind " .. tostring(pp and pp.kind))
  for _, l in ipairs(plan and plan.legs or {}) do if l.path then
    local zs, last, mind = {}, nil, 1e9
    local sr = LP.db.taxi["Sonnenfels, Steinkrallengebirge"]
    local _, _, _, si2, sn2, sw2 = Geo:TaxiPoint(sr)
    for _, p in ipairs(l.path) do
      local z
      for _, m in ipairs({ 1413, 1442, 1443, 1412, 1441 }) do local x, y = Geo:ToMap(m, p[1], p[2], p[3]) if x and x >= 0 and x <= 100 and y >= 0 and y <= 100 then z = m break end end
      if z ~= last then zs[#zs+1] = tostring(z) last = z end
      local d = Geo:Dist(p[2], p[3], sn2, sw2) if d < mind then mind = d end
    end
    print("== WALK-ZONEN " .. table.concat(zs, ">") .. (" · nächster Punkt zu Sonnenfels-Flugpunkt %.0f yd"):format(mind))
  end end
  print("== PLAN " .. (plan and P.PlanText(plan):gsub("\n", " | ") or "kein Plan") .. " kind " .. tostring(plan and plan.kind) .. " hearth " .. tostring(plan and plan.hearth) .. " NAV " .. tostring(P.NAV_EXPAND))
  for _, k in ipairs({ "Thunder Bluff, Mulgore", "Sonnenfels, Steinkrallengebirge", "Shadowprey, Desolace", "Crossroads, Brachland", "Camp Taurajo, Brachland" }) do
    local tx = LP.db.taxi[k] or (LP.Seed.taxi or {})[k]
    if tx then local _, _, _, i, tn, tw = Geo:TaxiPoint(tx) print(("== %s: Welt %s %.0f/%.0f, Luftlinie zum Ziel %.0f yd"):format(k, tostring(i), tn or 0, tw or 0, (i == gi) and Geo:Dist(tn, tw, gn, gw) or -1)) end
  end
  os.exit(0)
end
dofile(dir .. "/test40n.lua")
