import sys,collections,importlib.util,os
from datetime import date
spec=importlib.util.spec_from_file_location("mu",os.path.join(os.path.dirname(os.path.abspath(__file__)),"mu.py"));mu=importlib.util.module_from_spec(spec);spec.loader.exec_module(mu)
F=["t","id","ev","g","dk","src","n","lv","c","bp"]
stores=[]
for p in sys.argv[1:]:
    db=mu.load(p); L=db.forecast and db.forecast.list; jl=[]
    if L:
        for i in range(1,len(L)+1):
            s=L[i]
            if s and s[0] in mu.KEY_FIELDS: jl.append(s)
    stores.append(jl); db=None
J=mu.merge_j(stores); n=mu.num
Ds=[mu.dec(s,F) for s in J if s[0]=="D"]
for e in Ds: e["day"]=mu.zday(mu.BASE+int(e["t"])*60)
W=[e for e in Ds if e["day"]>=date(2026,12,7)]
lv=[n(e["lv"]) or 0 for e in W]; tot=sum(lv)
big=[e for e in W if (n(e["lv"]) or 0)>=300000]
print("D Woche",len(W),"Σlv g",round(tot/1e4,2),"lv>=30g:",len(big),"Σ g",round(sum(n(e['lv']) for e in big)/1e4,2),"Anteil %.0f %%"%(100*sum(n(e['lv']) for e in big)/tot))
mid=[e for e in W if 100000<=(n(e["lv"]) or 0)<300000]
print("lv 10-30g:",len(mid),"Σ g",round(sum(n(e['lv']) for e in mid)/1e4,2))
bp=[e for e in W if n(e["bp"])]
print("mit Kauf",len(bp),"Σbp g",round(sum(n(e['bp']) for e in bp)/1e4,2),"Σlv g",round(sum(n(e['lv']) or 0 for e in bp)/1e4,2))
bb=[e for e in bp if (n(e["lv"]) or 0)<300000]
print("  ohne lv>=30g: n",len(bb),"Σbp",round(sum(n(e['bp']) for e in bb)/1e4,2),"Σlv",round(sum(n(e['lv']) or 0 for e in bb)/1e4,2))
for e in sorted(big,key=lambda e:-n(e["lv"]))[:12]: print("   ",e["day"],"item",e["id"],"lv g",round(n(e["lv"])/1e4,2),"bp g",round((n(e["bp"]) or 0)/1e4,2),"ev g",round((n(e["ev"]) or 0)/1e4,2))
print("--- lv 10-30g")
for e in sorted(mid,key=lambda e:-n(e["lv"])): print("   ",e["day"],"item",e["id"],"g",e["g"],"dk",e["dk"],"lv g",round(n(e["lv"])/1e4,2),"bp g",round((n(e["bp"]) or 0)/1e4,2),"ev g",round((n(e["ev"]) or 0)/1e4,2))
rest=[e for e in bp if (n(e["lv"]) or 0)<100000]
print("ohne lv>=10g: n",len(rest),"Σbp",round(sum(n(e['bp']) for e in rest)/1e4,2),"Σlv",round(sum(n(e['lv']) or 0 for e in rest)/1e4,2), "Σev",round(sum(n(e['ev']) or 0 for e in rest)/1e4,2))
m2=[e for e in bp if (n(e["lv"]) or 0)>=100000]
print("nur lv>=10g mit Kauf: n",len(m2),"Σbp",round(sum(n(e['bp']) for e in m2)/1e4,2),"Σlv",round(sum(n(e['lv']) for e in m2)/1e4,2),"Σev",round(sum(n(e['ev']) or 0 for e in m2)/1e4,2))
