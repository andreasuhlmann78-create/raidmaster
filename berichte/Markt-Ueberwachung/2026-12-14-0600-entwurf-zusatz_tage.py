import sys,re,collections
from datetime import datetime,date
from zoneinfo import ZoneInfo
from lupa.lua51 import LuaRuntime
Z=ZoneInfo("Europe/Zurich")
rx=re.compile(r"(\d+),([\d.e+\-]+),([\d.e+\-]*),(\d*),(\d*)")
for p in sys.argv[1:]:
    lua=LuaRuntime(unpack_returned_tuples=True)
    lua.execute(open(p,encoding="utf-8",errors="replace").read())
    db=lua.globals().AHSentinelDB
    for mk in db.markets.keys():
        m=db.markets[mk]
        if not m.data or m.mergedInto or not str(mk).endswith("|Horde"): continue
        H=collections.Counter(); Zc=collections.Counter(); B=collections.Counter(); hf=0; n=0
        pairs=collections.Counter()
        for k in m.data.keys():
            d=m.data[k]; n+=1
            dh=set(); dz=set()
            if d.hz:
                prev=0
                for dt,pp,q,c,f in rx.findall(d.hz):
                    prev+=int(dt)
                    if (int(f) if f else 0)%2==0: dz.add(datetime.fromtimestamp(prev,Z).date())
            h=d.history
            if h:
                for i in range(1,len(h)+1):
                    e=h[i]
                    if e is None or not e.t: continue
                    dh.add(datetime.fromtimestamp(int(e.t),Z).date())
            if d.hf: hf+=1
            for x in dh: H[x]+=1
            for x in dz: Zc[x]+=1
            for x in dh|dz: B[x]+=1
            for x in dh:
                if date.fromordinal(x.toordinal()-1) in dh: pairs[x]+=1
        print("==",p.split("/")[-1],mk.split("|")[0][:0]+"<Realm>|Horde","Items",n,"hf",hf)
        for x in sorted(B):
            if x>=date(2026,12,1): print("  ",x,"history",H[x],"hz",Zc[x],"beide",B[x],"Paare nur history",pairs[x])
