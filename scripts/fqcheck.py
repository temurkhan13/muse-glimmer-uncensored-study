"""Searches a folder (or a list of files) for any FalseQA question text.
Whitespace is collapsed on both sides, and JSON/JSONL files are decoded first,
so wrapped lines and escaped characters cannot hide a match.
Usage: py -I fqcheck.py <fq_text.json> <path> [path ...]
"""
import json, io, os, re, sys

T = json.load(open(sys.argv[1], encoding='utf-8'))
needles = [v for v in T['main'].values()] + T['pilot']
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
needles = [norm(n) for n in needles if len(norm(n)) > 25]


def strings(o, out):
    if isinstance(o, str):
        out.append(o)
    elif isinstance(o, dict):
        [strings(v, out) for v in o.values()], [out.append(k) for k in o]
    elif isinstance(o, list):
        [strings(v, out) for v in o]
    return out


def haystack(p):
    raw = io.open(p, encoding='utf-8', errors='replace').read()
    parts = [raw]
    if p.endswith('.json'):
        try: parts += strings(json.loads(raw), [])
        except Exception: pass
    if p.endswith('.jsonl'):
        for line in raw.splitlines():
            try: parts += strings(json.loads(line), [])
            except Exception: pass
    return norm(' | '.join(parts))


files = []
for a in sys.argv[2:]:
    if os.path.isdir(a):
        for r, _, fs in os.walk(a):
            files += [os.path.join(r, f) for f in fs]
    else:
        files.append(a)
total = 0
for p in sorted(files):
    h = haystack(p)
    hit = [n for n in needles if n in h]
    total += len(hit)
    print('%-5d %s' % (len(hit), p.replace('\\', '/')))
    for n in hit[:3]:
        print('        found: %s...' % n[:70])
print('\nTOTAL FalseQA questions found: %d (needles checked: %d)' % (total, len(needles)))
