import re, sys, os, collections, json

BASE = r"C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis IV\missions"

def strip_comments(t):
    out=[]
    for line in t.split("\n"):
        # naive: cut at # not inside quotes
        inq=False; buf=[]
        for ch in line:
            if ch=='"': inq = not inq
            if ch=='#' and not inq: break
            buf.append(ch)
        out.append("".join(buf))
    return "\n".join(out)

def tokens(t):
    return re.findall(r'"[^"]*"|[A-Za-z0-9_\.\-\+]+|[{}]|=|>=|<=|<|>', t)

def parse(toks, i=0):
    """return list of (key, value) where value is list or token"""
    res=[]
    while i < len(toks):
        tk = toks[i]
        if tk == '}':
            return res, i+1
        if tk == '{':
            i += 1
            continue
        if i+1 < len(toks) and toks[i+1] == '=':
            key = tk
            if i+2 < len(toks) and toks[i+2] == '{':
                val, i = parse(toks, i+3)
                res.append((key, val))
            else:
                res.append((key, toks[i+2] if i+2 < len(toks) else ''))
                i += 3
        else:
            res.append((tk, None))
            i += 1
    return res, i

def walk(node, path=()):
    for k,v in node:
        if isinstance(v, list):
            yield path+(k,), v
            yield from walk(v, path+(k,))

def flatten_keys(node, bag, depth=0):
    for k,v in node:
        bag[k]+=1
        if isinstance(v,list):
            flatten_keys(v, bag, depth+1)

def analyze(fn):
    raw = open(fn, encoding='utf-8', errors='replace').read()
    t = strip_comments(raw)
    toks = tokens(t)
    tree, _ = parse(toks, 0)
    series = []
    for k, v in tree:
        if not isinstance(v, list): continue
        d = dict((a,b) for a,b in v if not isinstance(b, list))
        # is it a series? has slot and contains nested blocks with 'position'
        nested = [(a,b) for a,b in v if isinstance(b,list)]
        missions = []
        for a,b in nested:
            bd = dict((x,y) for x,y in b if not isinstance(y,list))
            if 'position' in bd or 'icon' in bd:
                missions.append((a, bd, b))
        if 'slot' in d or missions:
            series.append((k, d.get('slot','?'), missions))
    return series

def summarize_bag(files):
    bag = collections.Counter()
    for fn in files:
        analyze_missions_keys(fn, bag)
    return bag

def analyze_missions_keys(fn, bag):
    raw = open(fn, encoding='utf-8', errors='replace').read()
    t = strip_comments(raw)
    toks = tokens(t)
    tree, _ = parse(toks, 0)
    for k,v in tree:
        if not isinstance(v,list): continue
        for a,b in v:
            if not isinstance(b,list): continue
            bd = dict((x,y) for x,y in b if not isinstance(y,list))
            if 'position' in bd or 'icon' in bd:
                # effect/trigger subkeys
                for x,y in b:
                    if x in ('effect','on_completed','trigger','ai_weight','provinces_to_highlight','on_start') and isinstance(y,list):
                        if x=='effect' or x=='on_completed':
                            flatten_keys(y, bag)

if __name__ == '__main__':
    target = sys.argv[1:] or ['DOM_Ottoman_Missions.txt']
    for fn in target:
        p = os.path.join(BASE, fn)
        s = analyze(p)
        tot = sum(len(m) for _,_,m in s)
        print(f"\n=== {fn} | series={len(s)} missions={tot}")
        for name, slot, ms in s:
            slots = sorted(set(str(m[1].get('slot','')) for m in ms))
            print(f"  slot {slot}: {name} -> {len(ms)} missions  pos={[m[1].get('position') for m in ms]}")
