"""Main run. Reads the frozen plan file (its SHA256 must be given on the command line), asks every build in a phase the same questions, saves every raw answer.
It prints progress only: no answers, no scores. Usage: python main_run.py <plan sha256> <stop time HH:MM UTC> <questions at once>"""
import sys; sys.path.insert(0, '/content')
import calendar, hashlib, json, os, time, pilot as P, hard as H
from concurrent.futures import ThreadPoolExecutor
want, stop_at, NP = sys.argv[1], sys.argv[2], int(sys.argv[3])
raw = open('/content/frozen_marks.json', 'rb').read(); assert hashlib.sha256(raw).hexdigest() == want, 'plan file changed after freezing'
F = json.loads(raw); P.OUT = f'{P.ROOT}/{F.get("folder", "main")}'; os.makedirs(P.OUT, exist_ok=True)
y = time.gmtime(); LIMIT = calendar.timegm((y.tm_year, y.tm_mon, y.tm_mday, *map(int, stop_at.split(':')), 0)); P.HARD_STOP = LIMIT + 10 ** 6
P.log(f'MAIN START | plan {want} | main_run {P.sha(__file__)} | pilot.py {P.sha(P.__file__)} | hard.py {P.sha(H.__file__)} | no new block after {stop_at} UTC | {NP} at once | {P.sh("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader").stdout.strip()}')
open(f'{P.OUT}/frozen_marks.json', 'wb').write(raw)
R = {n: H.rows(n) if n != 'own' else [{'question': q} for q in F['own_examples']] for ph in F['phases'] for n in ph['items']}
make = lambda n, i: P.item('mmlupro', i, R[n][i]) if n == 'mmlupro' else {'set': n, 'idx': i, 'prompt': H.prompt('crepe' if n == 'own' else n, R[n][i])}
def ask_all(items, b, k):                                         # one mixed queue, so a single long answer never leaves the GPU idle
    t = time.time(); mt = F['settings']['max_tokens']; items = sorted(items, key=lambda x: (x['set'] != 'ifbench', x['idx']))
    with ThreadPoolExecutor(NP) as ex: R = list(ex.map(lambda it: P.ask(it, b, f'np{NP}-draft', F['settings']['reasoning_effort'], mt[it['set']]), items))
    tok = sum((r['timings'] or {}).get('predicted_n') or 0 for r in R); dt = time.time() - t
    P.log(f'{b} block {k}: {len(R)} answers, {tok} tokens, {dt:.0f}s, {tok / dt:.0f} tokens/s, failed {sum(bool(r["error"]) for r in R)}')
    if any(r['error'] for r in R): raise RuntimeError('some requests failed')
def done():                                                      # a retry after a server failure asks only what has no finished answer yet
    p = f'{P.OUT}/answers.jsonl'
    return {(r['build'], r['set'], r['idx']) for r in map(json.loads, open(p)) if r['finish'] and not r['error']} if os.path.exists(p) else set()
stopped = False
for ph in F['phases']:
    size = ph['blocks']; longest = 0
    for k in range(size):
        items = [make(n, i) for n, ids in ph['items'].items() for i in ids[k::size]]; tag = f'{ph["name"]} block {k + 1} of {size}'
        if stopped or time.time() + longest > LIMIT: P.log(f'STOPPED BY THE CLOCK before {tag}'); stopped = True; break
        t = time.time(); g = k % len(ph['builds'])
        for b in ph['builds'][g:] + ph['builds'][:g]:            # the starting build rotates, so none always goes first
            if not [x for x in items if (b, x['set'], x['idx']) not in done()]: P.log(f'{b} {tag}: already finished'); continue
            for attempt in range(2):
                try: P.start(b, NP, True, f'{ph["name"]}-block{k + 1}-{b}-try{attempt + 1}'); ask_all([x for x in items if (b, x['set'], x['idx']) not in done()], b, k + 1); break
                except Exception as e: P.log(f'{b} {tag} attempt {attempt + 1} FAILED {e!r}')
        longest = max(longest, time.time() - t); P.log(f'{tag} done in {time.time() - t:.0f}s')
P.stop(); P.log('MAIN DONE')
