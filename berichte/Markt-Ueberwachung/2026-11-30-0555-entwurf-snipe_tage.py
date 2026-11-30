import sys, json, collections
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib.util
spec=importlib.util.spec_from_file_location("mu",__import__("os").path.join(__import__("os").path.dirname(__file__), "2026-11-30-0555-entwurf-markt_ueberwachung.py")); mu=importlib.util.module_from_spec(spec); spec.loader.exec_module(mu)
stores=[]
for p in sys.argv[1:]:
    x=mu.extract(p); stores.append(x["jl"])
J=mu.merge_j(stores)
Bs=[mu.dec(s,mu.B_F) for s in J if s[0]=="B"]
days=collections.defaultdict(lambda:[0,0,0,0,0])
for e in Bs:
    if e["way"]=="d" and e["src"] in("sniper","watcher"):
        d=mu.zday(mu.BASE+int(e["t"])*60)
        x=days[d]
        if e["r"]=="c":
            q=mu.num(e["q"]) or 1
            x[0]+=mu.num(e["pr"])*q; x[1]+=mu.num(e["rv"]) or 0; x[2]+=(mu.num(e["ev"]) or 0)*q; x[3]+=1
        else: x[4]+=1
errs=[]
for d in sorted(days):
    c,rv,ev,n,o=days[d]
    if n and c and ev:
        e=min(9.99,abs(rv-ev)/ev); errs.append((d,e,n))
        print(d,"n",n,"offen",o,"Einsatz %.2fg Erlös %.2fg ev %.2fg"%(c/1e4,rv/1e4,ev/1e4),"Rendite %+.0f%%"%(100*(rv/c-1)),"Fehler %.0f%%"%(100*e),"Treffer" if rv/c>=1.2 else "")
    else: print(d,"n",n,"offen",o)
L=errs[-8:]
print("letzte 8 Tage ungewichtet", round(100*sum(e for _,e,_ in L)/len(L)), "% ; gewichtet nach ev:", round(100*sum(abs(days[d][1]-days[d][2]) for d,_,_ in L)/sum(days[d][2] for d,_,_ in L)),"%")
