import sys, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mission_stats import strip_comments, tokens, parse, BASE

def blocks(p):
    tree, _ = parse(tokens(strip_comments(open(p, encoding='utf-8', errors='replace').read())), 0)
    series = []
    for k, v in tree:
        if not isinstance(v, list):
            continue
        hdr = dict((a, b) for a, b in v if not isinstance(b, list))
        if 'slot' not in hdr and 'potential' not in hdr:
            continue
        ms = []
        for a, b in v:
            if not isinstance(b, list):
                continue
            d = dict((x, y) for x, y in b if not isinstance(y, list))
            if 'position' in d or 'icon' in d:
                ms.append((a, d, b))
        series.append((k, hdr, ms))
    return series

def keys_of(node, out):
    for a, b in node:
        if isinstance(b, list):
            out.append(a)
            keys_of(b, out)
        else:
            out.append(a)

def flatvals(node, out):
    for a, b in node:
        if isinstance(b, list):
            flatvals(b, out)
        else:
            out.append((a, b))

def show(fn, only=None):
    p = os.path.join(BASE, fn)
    s = blocks(p)
    for name, hdr, ms in s:
        print(f"\n### SERIES {name}  slot={hdr.get('slot')}  n={len(ms)}")
        pot = [x for x in hdr.items() if x[0] in ('potential', 'potential_on_load')]
        # potential is a list, printed separately
        for a, b in [(a, b) for a, b in [(k, v) for k, v in [] ]]:
            pass
        for mname, d, body in ms:
            req = d.get('required_missions', '')
            trig = [x for x in body if x[0] == 'trigger']
            eff = [x for x in body if x[0] in ('effect', 'on_completed')]
            tk = []
            for _, t in trig:
                keys_of(t, tk)
            ek = []
            for _, e in eff:
                keys_of(e, ek)
            flags = sorted(set(v for k, v in
                               [(k, v) for _, e in eff for k, v in [] ] ))
            print(f"\n-- {mname}  pos={d.get('position')} icon={d.get('icon')} req={req if not isinstance(req,list) else ''}")
            if isinstance(req, list):
                print(f"   required={[a for a,b in req if isinstance(b,list)] or [a for a,b in req]}")
            print(f"   TRIGGER: {' '.join(dict.fromkeys(tk))[:400]}")
            print(f"   EFFECT : {' '.join(dict.fromkeys(ek))[:400]}")

if __name__ == '__main__':
    show(sys.argv[1] if len(sys.argv) > 1 else 'WoC_Austrian_Missions.txt')
