local dir = arg[0]:match("^(.*)/[^/]*$") or "."
PRE_RUN = function(LP)
  Advance(3, 0.05)
  local t = {}
  for k = 1, 15 do collectgarbage("collect") local t0 = os.clock() LP.Danger:Build() t[#t+1] = string.format("%.0f", (os.clock()-t0)*1000) end
  print("== Danger:Build ms " .. table.concat(t, " "))
  os.exit(0)
end
dofile(dir .. "/test40n.lua")
