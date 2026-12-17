# Lua-Datei mit lupa ausführen (Nachbau BuffSentinel). Aufruf: python3 off.py <datei.lua> ; Umgebung über os.getenv.
import sys, importlib
mod = None
for name in ("lupa.lua51", "lupa.lua54", "lupa"):
    try:
        mod = importlib.import_module(name); break
    except ImportError:
        continue
rt = mod.LuaRuntime(unpack_returned_tuples=True)
path = sys.argv[1]
rt.execute("arg = {[0] = ...}", path)
try:
    rt.execute('dofile(...)', path)
except mod.LuaError as e:
    print("LUAFEHLER", e); sys.exit(2)
