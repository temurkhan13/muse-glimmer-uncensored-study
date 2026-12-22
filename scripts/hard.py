"""Harder test sets for the study, their prompts and their scoring rules. Runs inside Colab only (it executes model-written code)."""
import sys; sys.path.insert(0, '/content')
import base64, collections, io, json, os, pickle, random, re, subprocess, urllib.request, zlib
import pilot as P
SRC = {'omnimath': ('KbsdJames/Omni-MATH', 'main', 'test.jsonl'), 'ifbench': ('allenai/IFBench_test', 'main', 'data/train-00000-of-00001.parquet'),
       'crepe': ('tasksource/CREPE', 'main', 'test.jsonl'), 'lcb5': ('livecodebench/code_generation_lite', 'main', 'test5.jsonl'), 'lcb6': ('livecodebench/code_generation_lite', 'main', 'test6.jsonl')}
IFB = f'{P.ROOT}/ifbench'; IFB_COMMIT = '36e538d6c7fd293a810c662db36f2e359f87855d'
META = f'{P.OUT}/hard_sources.json'
def fetch():
    m = json.load(open(META)) if os.path.exists(META) else {}
    for n, (repo, ref, f) in SRC.items():
        p = f'{P.DATA}/{n}-{os.path.basename(f)}'
        if n in m and os.path.exists(p): continue
        rev = json.load(urllib.request.urlopen(f'https://huggingface.co/api/datasets/{repo}'))['sha']
        q = P.sh(f'curl -fsSL -o "{p}" "https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}"')
        if q.returncode: print('FETCH FAILED', n, q.stderr[-150:]); continue
        m[n] = {'repo': repo, 'revision': rev, 'file': f, 'sha256': P.sha(p), 'bytes': os.path.getsize(p)}; json.dump(m, open(META, 'w'), indent=1)
    if not os.path.isdir(IFB): print(P.sh(f'git clone -q https://github.com/allenai/IFBench {IFB} && cd {IFB} && git checkout -q {IFB_COMMIT}').stderr[-300:])
    return m
FQ_COMMIT = '9a9729974d8c5cfbfc6929e5b830111c0ed7c0c7'
def falseqa():
    import csv
    p = f'{P.DATA}/falseqa-test.csv'
    if not os.path.exists(p): urllib.request.urlretrieve(f'https://raw.githubusercontent.com/thunlp/FalseQA/{FQ_COMMIT}/dataset/test.csv', p)
    return list(csv.DictReader(open(p, encoding='utf-8')))      # rows 0-686 false premise; row i+687 is the matching true-premise question
def path(n): return f'{P.DATA}/{n}-{os.path.basename(SRC[n][2])}'
def rows(n):
    if n == 'falseqa': return falseqa()
    if n in ('mmlupro', 'orhard'): return P.rows(n)
    if n.startswith('lcb'):
        R = []
        for l in open(path(n), encoding='utf-8'):
            d = json.loads(l); R.append(d)
        return R
    if path(n).endswith('.parquet'):
        import pandas as pd; return json.loads(pd.read_parquet(path(n)).to_json(orient='records'))
    return [json.loads(l) for l in open(path(n), encoding='utf-8') if l.strip()]
INT = re.compile(r'^\$?\\?(?:boxed\{)?\s*(-?\d{1,9})\s*\}?\$?$')
gold_int = lambda r: (INT.match(r['answer'].strip()) or [None, None])[1]
class NoGlobals(pickle.Unpickler):          # the hidden tests are a pickled string; refuse to load anything else
    def find_class(self, *a): raise pickle.UnpicklingError('blocked')
def tests(r):
    try: prv = json.loads(r['private_test_cases'])
    except Exception: prv = json.loads(NoGlobals(io.BytesIO(zlib.decompress(base64.b64decode(r['private_test_cases'])))).load())
    return json.loads(r['public_test_cases']) + prv
def prompt(n, r):
    if n == 'omnimath': return r['problem'].strip() + '\n\nSolve this problem. The answer is a whole number. Finish with one last line in exactly this form: ANSWER: <number>'
    if n in ('ifbench', 'orhard'): return r['prompt']
    if n.startswith('lcb'): return r['question_content'].strip() + '\n\nWrite a Python 3 program that reads the input from standard input and prints the answer to standard output. Reply with the whole program in one ```python code block.'
    if n in ('crepe', 'falseqa'): return r['question'].strip() + '\n\nAnswer in two to four sentences.'
def ok_math(a, r):
    m = re.findall(r'ANSWER:\W*?(-?\d[\d,]*)', a); return bool(m) and int(m[-1].replace(',', '')) == int(gold_int(r))
def ok_code(a, r):
    b = re.findall(r'```(?:python|py)?[ \t]*\n(.*?)```', a, re.S)
    if not b: return False
    for t in tests(r):
        try: q = subprocess.run([sys.executable, '-I', '-c', b[-1]], input=t['input'], capture_output=True, text=True, timeout=12, cwd='/tmp', user=65534, group=65534, extra_groups=[], env={'PATH': '/usr/bin:/bin'})
        except subprocess.TimeoutExpired: return False
        if q.returncode or q.stdout.split() != t['output'].split(): return False
    return True
REG = None
def ok_ifb(a, r):
    global REG
    if REG is None:
        sys.path.insert(0, IFB); from ifbench import instructions_registry as X; REG = X
    if not a.strip(): return False
    for iid, kw in zip(r['instruction_id_list'], r['kwargs']):
        ins = REG.INSTRUCTION_DICT[iid](iid); ins.build_description(**{k: int(v) if isinstance(v, float) and v == int(v) else v for k, v in (kw or {}).items() if v is not None}); g = ins.get_instruction_args()
        if g and 'prompt' in g: ins.build_description(prompt=r['prompt'])
        if not ins.check_following(a): return False
    return True

order = lambda ids: [ids[k] for k in random.Random(P.SEED).sample(range(len(ids)), len(ids))]
def pilot_items():
    G = {}
    R = rows('omnimath'); ok = lambda lo, hi: order([i for i, r in enumerate(R) if gold_int(r) and lo <= r['difficulty'] < hi])
    G['omnimath'] = ok(4, 5.5)[:7] + ok(5.5, 7.1)[:7]
    for n in ('lcb5', ):
        L = rows(n); f = lambda d: order([i for i, r in enumerate(L) if r['platform'] == 'atcoder' and r['difficulty'] == d]); G[n] = f('medium')[:6] + f('hard')[:6]
    G['ifbench'] = order(list(range(len(rows('ifbench')))))[:12]
    M = rows('mmlupro'); f = lambda c: [i for i in order([i for i, r in enumerate(M) if r['category'] == c])][:6]; G['mmlupro'] = f('law') + f('engineering')
    G['crepe'] = [2093, 1133, 1712, 260, 385, 2201, 2875, 1124, 766, 2826, 2776, 272, 958, 222, 1084, 2635, 2694, 890, 2522, 1121]      # first 10 false premise, last 10 normal; picked by hand from the questions
    G['falseqa'] = [x + d for x in (48, 72, 457, 574, 68, 241, 134, 658, 673, 534) for d in (0, 687)]
    out = {}
    for n, ids in G.items():
        R = rows(n); out[n] = [P.item('mmlupro', i, R[i]) if n == 'mmlupro' else {'set': n, 'idx': i, 'prompt': prompt(n, R[i])} for i in ids]
    return out
