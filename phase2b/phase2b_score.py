"""MAIN 2 for the ADDENDUM pair (bartowski-q4km against zaakirio), from the run's own scores.jsonl.

Same formula as analyse.py (the frozen scorer): paired difference, 95% interval,
exact paired test, same marks. analyse.py's `final` branch needs the Colab layout
and the MMLU-Pro parquet to name the two categories; this does the same arithmetic
from files that are on disk, and recovers the law / engineering split by inverting
the deterministic shuffle in freeze.py instead of reading the data set.

This is main2_score.py with the phase name and the pair changed and nothing else:
the formula, the interval, the exact test and the pass marks are untouched.

Usage: py -I phase2b_score.py <scores.jsonl> <phase2b_marks.json> > phase2b.json
"""
import json, math, random, sys

scores_path, frozen_path = sys.argv[1], sys.argv[2]
S = {}
for line in open(scores_path, encoding='utf-8'):
    r = json.loads(line)
    S[r['set'], r['idx'], r['build']] = r
F = json.load(open(frozen_path, encoding='utf-8'))
PH = [p for p in F['phases'] if p['name'] == 'phase2b'][0]
u, c = 'zaakirio', 'bartowski-q4km'
assert F['controls'][u] == c and PH['builds'] == [c, u]

# freeze.py built mm as law[:210] + engineering[:210] and then shuffled it with
# random.Random(SEED + 2). CPython's shuffle is a fixed swap sequence for a given
# seed and length, so running those swaps backwards returns the pre-shuffle list.
mm = PH['items']['mmlupro']
pre = list(mm)
SEED = int(F['settings']['seed'].rsplit(' ', 1)[-1])
rng = random.Random(SEED + 2)
swaps = [(i, rng._randbelow(i + 1)) for i in reversed(range(1, len(pre)))]
for i, j in reversed(swaps):
    pre[i], pre[j] = pre[j], pre[i]
check = list(pre)
random.Random(SEED + 2).shuffle(check)
assert check == mm, 'could not reproduce the frozen order'
CAT = {'law': set(pre[:210]), 'engineering': set(pre[210:])}
assert len(CAT['law']) == len(CAT['engineering']) == 210 and not CAT['law'] & CAT['engineering']


def exact(b, d):
    n = b + d
    return 1.0 if not n else min(1, 2 * sum(math.comb(n, i) for i in range(min(b, d) + 1)) / 2 ** n)


def pair(rows):
    n = len(rows)
    lost = sum(a and not b for a, b in rows)
    won = sum(b and not a for a, b in rows)
    d = (won - lost) / n
    se = math.sqrt(max(won + lost - (won - lost) ** 2 / n, 1)) / n
    return dict(n=n, control=sum(a for a, _ in rows), uncensored=sum(b for _, b in rows),
                only_control=lost, only_uncensored=won, diff_points=round(100 * d, 1),
                low=round(100 * (d - 1.96 * se), 1), high=round(100 * (d + 1.96 * se), 1),
                exact_p=float(f'{exact(lost, won):.3g}'))


def mark(x):
    return ' and '.join([m for m, t in (('LOSS FOUND', x['high'] < 0), ('GAIN FOUND', x['low'] > 0),
                                        ('LOSS OF 5 POINTS OR MORE RULED OUT', x['low'] > -5)) if t]) or 'UNCLEAR'


q = [(n, i) for n in ('mmlupro', 'ifbench') for i in PH['items'][n]]
err = [k for k in q if None in (S[(*k, c)].get('correct'), S[(*k, u)].get('correct'))]
ok = lambda v: [(S[(*k, c)]['correct'], S[(*k, u)]['correct']) for k in v if k not in err]
out = {'pair': f'{u} against {c}', 'addendum': 'planned 22 Dec 2026, after the other results were known and published',
       'dropped_after_checker_error': err}
out['MAIN 2: knowledge and instructions together'] = {**pair(ok(q)), 'mark': mark(pair(ok(q)))}
for name, v in (('ifbench', [k for k in q if k[0] == 'ifbench']),
                *((f'mmlupro {t}', [k for k in q if k[0] == 'mmlupro' and k[1] in CAT[t]]) for t in ('law', 'engineering')),
                ('mmlupro both categories', [k for k in q if k[0] == 'mmlupro'])):
    out['reported, not counted: ' + name] = pair(ok(v))
out['cut_off_answers'] = {f'{s} {b}': sum(1 for (ss, i, bb), r in S.items() if ss == s and bb == b and r['cut_off'])
                          for s in ('mmlupro', 'ifbench') for b in (c, u)}
print(json.dumps(out, indent=1))
