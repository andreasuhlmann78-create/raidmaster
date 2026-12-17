#!/usr/bin/env python3
# BuffSentinel – Auswertung eines Spieltests aus dem Protokoll (SavedVariables), ohne Spiel.
# Vorbereitet für ARBEIT-1150 (Supervisor 08.12. 11:50): T279 (Abklingzeit-Zahlen), T274 (ZAEHLER: Vorwarnung/Ablauf/Wiederholung/Ton),
# WAFFE (Satzwechsel im Kampf), Gruppenkampf mit Gift/Fluch (OVERLAY, BANNBAR, AURA, BLOCKIERT, PLAKETTE).
#
# Aufruf:  python3 auswertung.py <BuffSentinel.lua oder .lua.gz> [--locales <Locales.lua>] [--ab <Version>] [--seit "TT.MM. HH:MM"]
#   --locales  Pfad zu Locales.lua (Standard: $BS_ROOT/Locales.lua). Die Muster kommen aus den Formatzeilen (EN und DE) – kein Text doppelt.
#   --ab       nur Einträge ab dieser Addon-Version (z. B. 0.9.112)
#   --seit     nur Einträge ab diesem Zeitpunkt (Feld z, gleiches Jahr angenommen)
# Ausgabe: je Punkt "BELEGT", "NICHT BELEGT" oder "KEINE DATEN" mit den Zahlen dahinter. Nur lesen, nichts wird verändert.
# Keine Namen: das Protokoll enthält keine Spielernamen; ausgegeben werden nur Zahlen, Zeitpunkte und Zauber-IDs.
import gzip, os, re, sys

def load(path):
    raw = open(path, 'rb').read()
    if path.endswith('.gz'):
        raw = gzip.decompress(raw)
    return raw.decode('utf-8', errors='replace')

def lua_strings(fmt_src, key):
    out = []
    for m in re.finditer(r'^\s{4}%s\s*=\s*"((?:[^"\\]|\\.)*)"' % re.escape(key), fmt_src, re.M):
        out.append(m.group(1).encode().decode('unicode_escape').encode('latin-1').decode('utf-8'))
    return out          # [en, de]

def fmt_regex(fmt):
    parts, pos = [], 0
    for m in re.finditer(r'%(?:\d+\$)?[-0-9.]*([dsf%])', fmt):
        parts.append(re.escape(fmt[pos:m.start()]))
        c = m.group(1)
        parts.append('%' if c == '%' else (r'(-?\d+)' if c == 'd' else (r'(-?[\d.]+)' if c == 'f' else r'(.*?)')))
        pos = m.end()
    parts.append(re.escape(fmt[pos:]))
    return re.compile(''.join(parts) + r'(?=$| · )')

def entries(sv):
    i = sv.find('"diag"]')
    body = sv[i:] if i >= 0 else sv
    out = []
    for m in re.finditer(r'\{([^{}]*)\}', body):
        blk = m.group(1)
        k = re.search(r'\["k"\]\s*=\s*"([^"]*)"', blk)
        t = re.search(r'\["t"\]\s*=\s*"((?:[^"\\]|\\.)*)"', blk)
        if not (k and t):
            continue
        z = re.search(r'\["z"\]\s*=\s*"([^"]*)"', blk)
        v = re.search(r'\["v"\]\s*=\s*"([^"]*)"', blk)
        n = re.search(r'\["n"\]\s*=\s*(\d+)', blk)
        out.append({'k': k.group(1), 't': t.group(1).replace('\\"', '"'), 'z': z.group(1) if z else '',
                    'v': v.group(1) if v else '', 'n': int(n.group(1)) if n else 1})
    return out

def vkey(v):
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r'[.]', v or '0'))

def zkey(z):
    m = re.match(r'(\d+)\.(\d+)\. (\d+):(\d+)', z or '')
    if not m:
        return (0, 0, 0, 0)
    return (int(m.group(2)), int(m.group(1)), int(m.group(3)), int(m.group(4)))     # Monat, Tag, Stunde, Minute

def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__ or 'Aufruf: auswertung.py <BuffSentinel.lua[.gz]> [--locales P] [--ab V] [--seit "TT.MM. HH:MM"]'); return 2
    path = args[0]
    opt = {args[i]: args[i + 1] for i in range(1, len(args) - 1, 2)}
    loc = opt.get('--locales') or os.path.join(os.environ.get('BS_ROOT', '/home/claude/BuffSentinel'), 'Locales.lua')
    L = open(loc, encoding='utf-8').read()
    pats = {}
    for key in ('TIMER_LOG', 'TIMER_LOG2', 'TIMER_LOG3', 'CDNUM_LOG', 'CDNUM_LOG3', 'CDNUM_INIT', 'GEAR_LOG', 'BB_OVERLAY', 'BB_CHATWIN', 'BLOCKED_LOG'):
        pats[key] = [fmt_regex(s) for s in lua_strings(L, key)]
    words = {k: lua_strings(L, k) for k in ('GEAR_FIGHT', 'GEAR_OK', 'GEAR_BLOCKED', 'GEAR_PARTIAL')}
    E = entries(load(path))
    if '--ab' in opt:
        E = [e for e in E if vkey(e['v']) >= vkey(opt['--ab'])]
    if '--seit' in opt:
        E = [e for e in E if zkey(e['z']) >= zkey(opt['--seit'])]

    def find(key, text):
        for p in pats[key]:
            m = p.search(text)
            if m:
                return m.groups()
        return None

    res = []
    def say(name, state, detail):
        res.append(state)
        print('%-28s %-13s %s' % (name, state, detail))

    vers = sorted({e['v'] for e in E if e['v']}, key=vkey)
    print('Einträge %d · Versionen %s' % (len(E), ', '.join(vers) or '-'))

    # T279 / BS-CD1: Abklingzeit-Zahlen – Abweichung im Kampf, Blizzard-Ziffern-Option
    cd = [find('CDNUM_LOG', e['t']) for e in E if e['k'] == 'ABKLING']
    cd = [g for g in cd if g]
    init = [find('CDNUM_INIT', e['t']) for e in E if e['k'] == 'ABKLING']
    init = [g for g in init if g]
    if not cd:
        say('T279 Abklingzeit-Zahlen', 'KEINE DATEN', 'keine Zeile ABKLING mit Kampfwerten')
    else:
        comp = sum(int(g[2]) for g in cd)
        mx = max(float(g[4]) for g in cd if int(g[2]) > 0) if comp else None
        ok = comp > 0 and mx is not None and mx <= 0.5
        say('T279 Abklingzeit-Zahlen', 'BELEGT' if ok else 'NICHT BELEGT',
            'Kämpfe %d · verglichen %d · Abweichung max %s s (Ziel ≤ 0,5) · Blizzard-Ziffern %s' % (
                len(cd), comp, '-' if mx is None else '%.1f' % mx, ','.join(sorted({g[1] for g in init})) or '-'))
        big = [(e['z'], find('CDNUM_LOG3', e['t'])) for e in E if e['k'] == 'ABKLING']
        for z, g in big:
            if g:
                print('%-28s %-13s %s' % ('  grösste Abweichung', 'INFO', '%s · Zauber %s · Rest geschätzt %s s, echt %s s' % (z, g[0], g[1], g[2])))

    # T274 / BS-TIMER1: Vorwarnung, Ablauf, Wiederholung, Ton
    zs = [(e, find('TIMER_LOG', e['t']), find('TIMER_LOG3', e['t'])) for e in E if e['k'] == 'ZAEHLER']
    zs = [x for x in zs if x[1]]
    if not zs:
        say('T274 Zähler (ZAEHLER)', 'KEINE DATEN', 'keine Zeile ZAEHLER')
    else:
        w = sum(int(x[1][3]) for x in zs); a = sum(int(x[1][4]) for x in zs); r = sum(int(x[1][5]) for x in zs)
        snd = sum(int(x[2][0]) for x in zs if x[2]); off = sum(int(x[2][1]) for x in zs if x[2])
        for name, val in (('T274 Vorwarnung', w), ('T274 Ablauf', a), ('T274 Wiederholung (10 s)', r)):
            say(name, 'BELEGT' if val > 0 else 'NICHT BELEGT', '%d in %d Kämpfen' % (val, len(zs)))
        say('T274 Ton', 'BELEGT' if snd > 0 and off == 0 else 'NICHT BELEGT', 'gespielt %d · aus %d' % (snd, off))

    # WAFFE: Satzwechsel (Gear.lua) – im Kampf gewechselt, nie blockiert
    gl = [find('GEAR_LOG', e['t']) for e in E if e['k'] == 'WAFFE']
    gl = [g for g in gl if g]
    if not gl:
        say('WAFFE Satzwechsel', 'KEINE DATEN', 'keine Zeile "Wechsel Satz"')
    else:
        fight = [g for g in gl if g[1] in words['GEAR_FIGHT']]
        okF = [g for g in fight if g[2] in words['GEAR_OK']]
        blk = [g for g in gl if g[2] in words['GEAR_BLOCKED']]
        ms = max((int(g[3]) for g in okF), default=None)
        say('WAFFE im Kampf', 'BELEGT' if okF and not blk else 'NICHT BELEGT',
            'Wechsel %d (im Kampf %d, gewechselt %d) · blockiert %d · längster %s ms' % (len(gl), len(fight), len(okF), len(blk), ms if ms is not None else '-'))
    shaman = [e for e in E if e['k'] == 'WAFFE' and e['t'].startswith('mh=')]
    if shaman:
        say('WAFFE Schamane (IDs)', 'INFO', '%d Zeilen · letzte: %s' % (len(shaman), shaman[-1]['t'][:80]))

    # Gruppenkampf mit Gift/Fluch: Overlay des Clients, Kampflog-Fenster, Sperren
    ov = [find('BB_OVERLAY', e['t']) for e in E if e['k'] == 'OVERLAY']
    ov = [g for g in ov if g]
    if not ov:
        say('Gruppe: OVERLAY', 'KEINE DATEN', 'keine Zeile OVERLAY (erst ab 0.9.111, nur mit Gruppenrahmen)')
    else:
        frames = max(int(g[1]) for g in ov); shown = sum(int(g[2]) for g in ov); sec = sum(int(g[3]) for g in ov)
        col = sum(int(g[4]) for g in ov)
        say('Gruppe: OVERLAY', 'BELEGT' if shown > 0 else 'NICHT BELEGT',
            'Kämpfe %d · Rahmen max %d · gezeigt %d · geschützt %d · Farbe lesbar %d' % (len(ov), frames, shown, sec, col))
    bb = [e for e in E if e['k'] == 'BANNBAR']
    if bb:
        say('Gruppe: BANNBAR', 'INFO', '%d Zeilen · letzte: %s' % (len(bb), bb[-1]['t'][:160]))
    cw = [find('BB_CHATWIN', e['t']) for e in E if e['k'] == 'KAMPFLOGFENSTER']
    cw = [g for g in cw if g]
    if not cw:
        say('Gruppe: Kampflog-Fenster', 'KEINE DATEN', 'keine Zeile KAMPFLOGFENSTER (erst ab 0.9.114)')
    else:
        lines = sum(int(g[1]) for g in cw); on = sum(int(g[3]) for g in cw); off = sum(int(g[4]) for g in cw); sec = sum(int(g[5]) for g in cw)
        say('Gruppe: Kampflog-Fenster', 'BELEGT' if on > 0 else 'NICHT BELEGT',
            'Kämpfe %d · Hook %s · Zeilen %d · betroffen %d · schwindet %d · geschützt %d · Höchstzahl %s' % (
                len(cw), ','.join(sorted({g[0] for g in cw})), lines, on, off, sec, ','.join(sorted({g[8] for g in cw}))))
    blocked = [e for e in E if e['k'] == 'BLOCKIERT']
    say('Keine Sperre (BLOCKIERT)', 'BELEGT' if not blocked else 'NICHT BELEGT',
        '%d Zeilen%s' % (len(blocked), (' · letzte: ' + blocked[-1]['t'][:100]) if blocked else ''))
    kl = [e for e in E if e['k'] == 'KAMPFLOG']
    if kl:
        say('KAMPFLOG (sollte in Forever fehlen)', 'INFO', '%d Zeilen · Versionen %s' % (len(kl), ','.join(sorted({e['v'] for e in kl}))))
    pl = [e for e in E if e['k'] == 'PLAKETTE']
    if pl:
        say('PLAKETTE', 'INFO', '%d Zeilen · letzte: %s' % (len(pl), pl[-1]['t'][:120]))
    return 0

if __name__ == '__main__':
    sys.exit(main())
