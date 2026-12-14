import sys,collections,importlib.util,os
from datetime import date
spec=importlib.util.spec_from_file_location("mu",os.path.join(os.path.dirname(os.path.abspath(__file__)),"mu.py"));mu=importlib.util.module_from_spec(spec);spec.loader.exec_module(mu)
stores=[]
for p in sys.argv[1:]:
    db=mu.load(p); L=db.forecast and db.forecast.list; jl=[]
    if L:
        for i in range(1,len(L)+1):
            s=L[i]
            if s and s[0] in mu.KEY_FIELDS: jl.append(s)
    stores.append(jl); db=None
J=mu.merge_j(stores); n=mu.num
Bs=[mu.dec(s,mu.B_F) for s in J if s[0]=="B"]
for e in Bs: e["ts"]=mu.BASE+int(e["t"])*60; e["day"]=mu.zday(e["ts"])
def rep(lbl,sel):
    d=[e for e in sel if n(e["rv"]) is not None and (n(e["rq"]) or 0)>0 and n(e["pr"])]
    c=[n(e["pr"])*n(e["rq"]) for e in d]; w=[n(e["rv"])>n(e["pr"])*n(e["rq"]) for e in d]
    ev=sum((n(e["ev"]) or 0)*n(e["rq"]) for e in d); rv=sum(n(e["rv"]) for e in d)
    print(lbl,"n",len(d),"Treffer je Fall %.0f %%"%(100*sum(w)/len(d)) if d else "", "nach Einsatz %.0f %%"%(100*sum(x for x,y in zip(c,w) if y)/sum(c)) if d else "", "Fehler |Σrv-Σev|/Σev %.1f %%"%(100*abs(rv-ev)/ev) if ev else "", "Rendite %.1f %%"%(100*(rv/sum(c)-1)) if d else "")
W0=date(2026,12,7)
sn=[e for e in Bs if e["src"]=="sniper" and e["day"]>=W0]
rep("sniper Woche",sn)
for dd in sorted({e["day"] for e in sn}): rep("  sniper "+str(dd),[e for e in sn if e["day"]==dd])
rep("  sniper Woche >=1g",[e for e in sn if n(e["pr"])>=10000]); rep("  sniper Woche <1g",[e for e in sn if n(e["pr"])<10000])
rep("sniper vorher (bis 06.12.)",[e for e in Bs if e["src"]=="sniper" and e["day"]<W0])
rep("Weg d Woche",[e for e in Bs if e["way"]=="d" and e["day"]>=W0])
