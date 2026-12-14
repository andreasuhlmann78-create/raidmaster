import sys,collections
from datetime import datetime
from zoneinfo import ZoneInfo
from lupa.lua51 import LuaRuntime
Z=ZoneInfo("Europe/Zurich")
lua=LuaRuntime(unpack_returned_tuples=True); lua.execute(open(sys.argv[1],encoding="utf-8",errors="replace").read())
L=lua.globals().AHSentinelDB.books.log
mats=collections.defaultdict(lambda:[0,0,0,[]])  # qty, value, n, unitprices
cost=0;val=0;nde=0
for i in range(1,len(L)+1):
    b=L[i]
    if not b or b.k!="de" or not b.t or b.t<1797116400: continue  # ab 13.12. 00:00? 
    nde+=1; cost+=b.cost or 0
    if b.m:
        for j in range(1,len(b.m)+1):
            m=b.m[j]; mid,q,v=int(m[1]),int(m[2] or 1),int(m[3] or 0)
            x=mats[mid]; x[0]+=q; x[1]+=v; x[2]+=1; x[3].append(round(v/q))
            val+=v
print("de-Buchungen ab",datetime.fromtimestamp(1797116400,Z),"n",nde,"Kosten g",round(cost/1e4,2),"Materialwert g",round(val/1e4,2))
for mid,x in sorted(mats.items(),key=lambda kv:-kv[1][1]):
    up=sorted(x[3]); print("  mat",mid,"Stück",x[0],"Wert g",round(x[1]/1e4,2),"Anteil %.0f %%"%(100*x[1]/val),"Stückpreis min/med/max",up[0],up[len(up)//2],up[-1])
