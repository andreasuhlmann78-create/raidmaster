for i = 1, #arg do local f, e = loadfile(arg[i]) if not f then print("SYNTAX", e) end end
print("geprueft", #arg)
