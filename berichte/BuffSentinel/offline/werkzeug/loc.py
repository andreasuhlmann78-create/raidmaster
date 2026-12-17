# Locales.lua direkt bearbeiten: python3 loc.py <json-Datei mit {KEY: [en, de]}>   (ersetzt bestehende Werte, neue Schlüssel ans Blockende)
import json, re, sys
P = '/home/claude/BuffSentinel/Locales.lua'
s = open(P, encoding='utf-8').read()
data = json.load(open(sys.argv[1], encoding='utf-8'))
def lua(v): return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
def block(name):
    a = s.index('local %s = {\n' % name); b = s.index('\n}\n', a); return a, b
for i, lang in enumerate(('enUS', 'deDE')):
    for k, v in data.items():
        a, b = block(lang)
        body = s[a:b]
        m = re.search(r'\n    %s\s+= "(?:[^"\\]|\\.)*",' % re.escape(k), body)
        line = '\n    %s = %s,' % (k.ljust(58), lua(v[i]))
        if m:
            body = body[:m.start()] + line + body[m.end():]
        else:
            body = body + line
        s = s[:a] + body + s[b:]
open(P, 'w', encoding='utf-8').write(s)
print("ok", len(data))
