# Heuristik: Werte aus pcall(API...) / API-Aufrufen, die im selben Block in and/or/not/if benutzt werden, BEVOR sie mit IsSecret/Safe geprüft sind
import re,glob,sys
def boolctx(t,n):
    for m in re.finditer(r'(?<![\w.:])'+re.escape(n)+r'(?![\w])',t):
        a,b=m.start(),m.end(); left,right=t[:a],t[b:]
        cmpR=re.match(r'\s*([=~<>]=|[<>])',right); cmpL=re.search(r'([=~<>]=|[<>])\s*$',left)
        kwL=re.search(r'\b(and|or|not|if|elseif|while)\s+$',left)
        kwR=re.match(r'\s+(and|or|then)\b',right)
        if (kwL and not cmpR) or (kwR and not cmpL and not re.search(r'[(,]\s*$',left)): return True
    return False
hits=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.lua')):
    base=f.split('/')[-1]
    if base.startswith('GoldSentinel') or base.startswith('TestRoutine') or base in('Locales.lua',): continue
    lines=open(f,encoding='utf-8').read().split('\n')
    for i,l in enumerate(lines):
        m=re.match(r'\s*local\s+([\w\s,]+)=\s*(pcall\(\s*)?(API\.|ns\.API\.)(Unit\w+|GetThreat\w*|C_\w+\.\w+|IsInRaid|GetNumGroupMembers)',l)
        if not m: continue
        names=[x.strip() for x in m.group(1).split(',')]
        if m.group(2): names=names[1:]
        for n in names:
            if not n or n=='_': continue
            for j in range(i, min(i+20,len(lines))):
                t=lines[j]
                if re.search(r'(IsSecret|Safe|issecret|issecretvalue|AnySecret)\s*\([^)]*\b'+re.escape(n)+r'\b',t): break
                if j>i and re.match(r'\s*(local\s+)?function\b|^end\b',t): break
                code=t.split('--')[0]
                if boolctx(code,n) and not (j==i):
                    hits.append(f"{base}:{j+1}: '{n}' <- {m.group(4)} | {t.strip()[:120]}"); break
print(len(hits)); print("\n".join(hits))
