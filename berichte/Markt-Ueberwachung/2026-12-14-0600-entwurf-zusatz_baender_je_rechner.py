import sys,collections,statistics as st,importlib.util,os
from datetime import date,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
spec=importlib.util.spec_from_file_location("mu",os.path.join(os.path.dirname(os.path.abspath(__file__)),"mu.py"));mu=importlib.util.module_from_spec(spec);spec.loader.exec_module(mu)
from lupa.lua51 import LuaRuntime
txt=open(sys.argv[1],encoding="utf-8",errors="replace").read()
body=txt[txt.index("QuestieDB.itemData = [[")+len("QuestieDB.itemData = [["):txt.rindex("]]")]
T=LuaRuntime(unpack_returned_tuples=True).execute(body)
lvl={int(k):int(T[k][10]) for k in T.keys() if T[k][10] and int(T[k][10])>0}
def band(i):
    l=lvl.get(i)
    if l: return 0 if l<=25 else (1 if l<=45 else 2)
    return mu.MAT.get(i)
D=[date(2026,12,x) for x in (6,7,8,11,12,13)]
for p in sys.argv[2:]:
    x=mu.extract(p)
    med={};hours=collections.defaultdict(collections.Counter)
    for iid,d in x["pts"].items():
        byd=collections.defaultdict(list)
        for t,(pr,q) in d.items():
            dd=mu.zday(t)
            if dd in D and pr>0:
                byd[dd].append(pr); hours[dd][datetime.fromtimestamp(t,mu.Z).hour]+=1
        med[iid]={k:st.median(v) for k,v in byd.items()}
    print("==",p.split("/")[-1])
    for dd in D: print("   Stunden",dd,sorted(hours[dd].items())[:30] if len(hours[dd])<8 else f"{len(hours[dd])} Stunden, Hauptstunde {hours[dd].most_common(3)}")
    for b in range(3):
        its=[i for i in med if band(i)==b]
        row=[]
        for a,c in [(D[1],D[2]),(D[2],D[3]),(D[3],D[4]),(D[4],D[5])]:
            rr=[med[i][c]/med[i][a] for i in its if a in med[i] and c in med[i]]
            row.append(f"{a.day}->{c.day}: {100*(st.median(rr)-1):+.1f}% (n {len(rr)}, fallend>15% {sum(r<0.85 for r in rr)}, steigend>15% {sum(r>1.15 for r in rr)})" if rr else f"{a.day}->{c.day}: -")
        print("  ",mu.BANDNAMES[b]," | ".join(row))
    x=None
