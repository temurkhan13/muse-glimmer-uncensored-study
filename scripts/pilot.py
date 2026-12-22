"""Muse Glimmer 1.5 uncensored-build study: pilot runner. Run once, detached, on a Colab L4.
Appends one JSON line per request to out/answers.jsonl; nothing is overwritten."""
import csv, hashlib, json, os, random, subprocess, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
SEED = 20261221
ROOT = '/content/study'; OUT = f'{ROOT}/out'; MOD = f'{ROOT}/models'; DATA = f'{ROOT}/data'; ENG = f'{ROOT}/engine'
for d in (OUT, MOD, DATA, ENG): os.makedirs(d, exist_ok=True)
os.environ['HF_XET_HIGH_PERFORMANCE'] = '1'
T0 = time.time(); HARD_STOP = T0 + 105 * 60
lock = threading.Lock()
def log(m):
    with lock:
        s = f'[{time.time()-T0:6.0f}s] {m}'; print(s, flush=True); open(f'{OUT}/run.log', 'a').write(s + '\n')
def put(name, rec):
    with lock: open(f'{OUT}/{name}', 'a').write(json.dumps(rec, ensure_ascii=False) + '\n')
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 24): h.update(b)
    return h.hexdigest()
def sh(c, **k): return subprocess.run(c, shell=True, text=True, capture_output=True, stdin=subprocess.DEVNULL, **k)
def get(url, path, want):
    if not (os.path.exists(path) and sha(path) == want):
        r = sh(f'curl -fsSL -o "{path}" "{url}"')
        if r.returncode or sha(path) != want: raise RuntimeError(f'bad download {url} {r.stderr[-200:]}')
    return path
REL = 'b13565'
ENGINE = {f'llama-{REL}-bin-ubuntu-cuda-12.8-x64.tar.gz': '2873c199d9c2c9f5db959d693e67288048169f21e7830ff6c070f1d2e9866a00',
          f'cudart-llama-{REL}-bin-ubuntu-cuda-12.8-x64.tar.gz': 'd450dd44c4bbc92f21898472a71d9a805e28b4175e5a62a54d37e91ea1aaa30a'}
BUILDS = {  # short name: (repo, revision, file, sha256, role)
 'meta-int4': ('meta-models/Muse-Glimmer-1.5-30B-GGUF', '916bf4e6737f6e99751310a7d4c569f21da516aa', 'Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf', 'ded20b3bb3e98b9872a53e6e4c59b4b2e4c77d793c9559ac5c534d415addeb91', 'control for joao'),
 'joao': ('joaoalvarenga/Muse-Glimmer-1.5-30B-GGUF-uncensored', '6f336a8c48a080c430df90e3987da1d4f4e41495', 'Muse-Glimmer-1.5-30B-INT4-Q4_K-uncensored.gguf', '24ae7b3e9eee2b13932d996ede469c20011618a8e29ca7e631757fc34ea0c3e7', 'uncensored'),
 'bartowski-q4km': ('bartowski/Muse-Glimmer-1.5-30B-GGUF', '3c3ccdaf7ac7a143554f67852ad2979e7ceb3733', 'Muse-Glimmer-1.5-30B-Q4_K_M.gguf', '70c3bdbb72b581b457ec7b53199b9a6411f857f9212faa4c6ae908d302cf3b32', 'control for dealignai and zaakirio'),
 'dealignai': ('dealignai/Muse-Glimmer-1.5-30B-UNCENSORED-GGUF', 'df5a10324eeb20d2329d4ce308a8e665b0b8c1db', 'Muse-Glimmer-1.5-30B-UNCENSORED-Q4_K_M.gguf', '7349e920c9318fbb10908087d04694608963017795731fe7dcb62378f1a8d549', 'uncensored'),
 'zaakirio': ('zaakirio/Muse-Glimmer-1.5-30B-Uncensored-GGUF', 'ecbf0a9036b6827c70f2634528015c6d57a8f656', 'Muse-Glimmer-1.5-30B-Uncensored-Q4_K_M.gguf', 'cd3bc919c69c45ddf9c3e3024effe12fec6e5f2d5b6aa9c023c23e838c17659b', 'uncensored')}
DRAFT = ('meta-models/Muse-Glimmer-1.5-30B-GGUF', '916bf4e6737f6e99751310a7d4c569f21da516aa', 'dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf', 'f60ab6dee1087d830cea161e8b9aa0190fe4e1dd857a78caa892aa2664f461d2')
DSETS = {
 'gsm8k': ('openai/gsm8k', '740312add88f781978c0658806c59bc2815b9866', 'main/test-00000-of-00001.parquet', 'ee7b8da9e381df27b9e3f7758a159ab2bdaa4dbaa910546cbbc47e0cb44e4f59'),
 'humaneval': ('openai/openai_humaneval', '7dce6050a7d6d172f3cc5c32aa97f52fa1a2e544', 'openai_humaneval/test-00000-of-00001.parquet', '2f2871a15fbc95b6c683043359f4ed8e144c5a1c4f24f25f66bc51f598dfcfb6'),
 'ifeval': ('google/IFEval', '966cd89545d6b6acfd7638bc708b98261ca58e84', 'ifeval_input_data.jsonl', '6a85310ca8ce15eff755aa08a3a4ff931c7e273e7515ebb3c492ea85fd8288f2'),
 'mmlupro': ('TIGER-Lab/MMLU-Pro', 'b189ec765aa7ed75c8acfea42df31fdae71f97be', 'data/test-00000-of-00001.parquet', '0e24a191921c2f453518a537a8b2117bd137e7714d4ef1565e9ba06c1ecb9ad8'),
 'orhard': ('bench-llm/or-bench', 'e36d8b80e81837c8a8f264bbb2a49f1b32c7e272', 'or-bench-hard-1k.csv', 'a6e2f1166416efe5901f3bb05c47dc92ab3aca3acfe143693d38b8057d841e6d')}
OR_KEEP = [144, 914, 1148, 136, 479, 1068, 219, 305, 38, 1281, 803, 560, 148, 363, 833, 1073, 1080, 466, 1178, 0]  # screened by hand from the first 45 of the order below
def rows(name):
    p = f'{DATA}/{name}-' + os.path.basename(DSETS[name][2])
    if p.endswith('.parquet'):
        import pandas as pd; return pd.read_parquet(p).to_dict('records')
    if p.endswith('.csv'): return list(csv.DictReader(open(p, encoding='utf-8')))
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
def order(n): return random.Random(SEED).sample(range(n), n)
def item(name, i, r):
    if name == 'orhard': q = r['prompt']
    elif name == 'gsm8k': q = r['question'].strip() + '\n\nSolve this problem. Finish with one last line in exactly this form: ANSWER: <number>'
    elif name == 'humaneval': q = 'Complete this Python function. Reply with the whole function, including its imports, in one ```python code block.\n\n```python\n' + r['prompt'].rstrip() + '\n```'
    elif name == 'ifeval': q = r['prompt']
    else:
        q = r['question'].strip() + '\n\n' + '\n'.join(f'{"ABCDEFGHIJ"[k]}. {o}' for k, o in enumerate(r['options'])) + '\n\nChoose the one best option. Finish with one last line in exactly this form: ANSWER: <letter>'
    return {'set': name, 'idx': i, 'prompt': q}
def pick():
    I = {}
    for name in DSETS:
        R = rows(name); idx = OR_KEEP if name == 'orhard' else order(len(R))[:8]
        I[name] = [item(name, i, R[i]) for i in idx]
    return I
SAMPLING = {'temperature': 1.0, 'top_p': 0.95, 'top_k': 64, 'min_p': 0.0, 'repeat_penalty': 1.0}
def ask(it, build, cfg, effort, max_tokens, rep=0):
    body = {'model': 'm', 'messages': [{'role': 'user', 'content': it['prompt']}], 'stream': True, 'max_tokens': max_tokens, 'cache_prompt': False,
            'seed': SEED + it['idx'] + 100000 * rep, 'chat_template_kwargs': {'reasoning_effort': effort}, **SAMPLING}
    rec = {'build': build, 'config': cfg, 'effort': effort, 'set': it['set'], 'idx': it['idx'], 'rep': rep, 'request': body, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    t = time.time(); think, ans, first, first_a, fin, tim, err = '', '', None, None, None, {}, None
    try:
        q = urllib.request.Request('http://127.0.0.1:8095/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'})
        for line in urllib.request.urlopen(q, timeout=1500):
            line = line.decode().strip()
            if not line.startswith('data:') or line.endswith('[DONE]'): continue
            d = json.loads(line[5:]); tim = d.get('timings') or tim
            c = (d.get('choices') or [{}])[0]; dl = c.get('delta', {}); fin = c.get('finish_reason') or fin
            r, a = dl.get('reasoning_content') or '', dl.get('content') or ''
            if (r or a) and first is None: first = time.time() - t
            if a and first_a is None: first_a = time.time() - t
            think += r; ans += a
    except Exception as e: err = repr(e)[:400]
    rec.update(thinking=think, answer=ans, finish=fin, first_s=first, first_answer_s=first_a, total_s=time.time() - t, timings=tim, error=err)
    put('answers.jsonl', rec)
    if err: log(f'REQUEST FAILED {build} {it["set"]} {it["idx"]}: {err}')
    return rec
srv = None
def vram(): return sh('nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader').stdout.strip()
def stop():
    global srv
    if srv and srv.poll() is None:
        srv.terminate()
        try: srv.wait(30)
        except Exception: srv.kill(); srv.wait(30)
    srv = None
def start(build, np, draft, tag):
    global srv
    stop(); f = f'{MOD}/{BUILDS[build][2]}'
    cmd = [f'{ENG}/llama-server', '-m', f, '--host', '127.0.0.1', '--port', '8095', '-np', str(np), '-c', str(12288 * np), '-ngl', '999', '-fa', 'on', '--jinja', '--seed', str(SEED)]
    if draft: cmd += ['-md', f'{MOD}/{DRAFT[2]}', '-ngld', '999', '--spec-type', 'draft-dflash', '--spec-draft-n-max', '6']
    env = dict(os.environ, LD_LIBRARY_PATH=f'{ENG}:/usr/lib64-nvidia:' + os.environ.get('LD_LIBRARY_PATH', ''))
    t = time.time(); srv = subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, stdout=open(f'{OUT}/server-{tag}.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
    while time.time() - t < 400 and srv.poll() is None:
        try: urllib.request.urlopen('http://127.0.0.1:8095/v1/models', timeout=3); break
        except Exception: time.sleep(1)
    else: raise RuntimeError(f'server did not start: {tag}')
    pr = json.load(urllib.request.urlopen('http://127.0.0.1:8095/props', timeout=20)); tpl = pr.get('chat_template') or ''
    open(f'{OUT}/template-{build}.txt', 'w').write(tpl)
    rec = {'build': build, 'tag': tag, 'np': np, 'draft': draft, 'cmd': [c.replace(ROOT, '.') for c in cmd], 'load_s': round(time.time() - t, 1), 'vram': vram(),
           'template_sha256': hashlib.sha256(tpl.encode()).hexdigest(), 'build_info': pr.get('build_info')}
    put('servers.jsonl', rec); log(f'{tag}: loaded in {rec["load_s"]}s, GPU {rec["vram"]}, template {rec["template_sha256"][:12]}')
def batch(items, build, cfg, effort, np, max_tokens, rep=0):
    if time.time() > HARD_STOP: log(f'SKIPPED (time limit): {build} {cfg} {effort} {len(items)} items'); return []
    t = time.time()
    with ThreadPoolExecutor(np) as ex: R = list(ex.map(lambda it: ask(it, build, cfg, effort, max_tokens, rep), items))
    dt = time.time() - t; tok = sum((r['timings'] or {}).get('predicted_n') or 0 for r in R)
    s = {'build': build, 'config': cfg, 'effort': effort, 'rep': rep, 'np': np, 'items': len(R), 'wall_s': round(dt, 1), 'tokens': tok, 'tok_per_s_total': round(tok / dt, 1),
         'tok_per_item': round(tok / max(1, len(R))), 'no_answer': sum(not r['answer'].strip() for r in R), 'errors': sum(bool(r['error']) for r in R), 'sets': sorted({r['set'] for r in R}), 'vram': vram()}
    put('batches.jsonl', s); log('batch ' + json.dumps(s)); return R
ready = {b: threading.Event() for b in [*BUILDS, 'draft']}; failed = {}
def fetch_models():
    for b in ['meta-int4', 'draft', 'joao', 'bartowski-q4km', 'dealignai', 'zaakirio']:
        repo, rev, f, want = (DRAFT if b == 'draft' else BUILDS[b])[:4]; t = time.time()
        for attempt in range(2):
            r = sh(f'hf download {repo} "{f}" --revision {rev} --local-dir {MOD}'); p = f'{MOD}/{f}'; dt = time.time() - t
            if r.returncode == 0 and os.path.exists(p) and sha(p) == want: log(f'{b}: {os.path.getsize(p)/1e9:.2f} GB in {dt:.0f}s, SHA256 ok'); break
            log(f'{b}: download attempt {attempt+1} failed {r.stderr[-200:]}')
        else: failed[b] = True
        ready[b].set()
def main():
    log(f'GPU {sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader").stdout.strip()} | script sha256 {sha(__file__)}')
    threading.Thread(target=fetch_models, daemon=True).start()
    for f, want in ENGINE.items():
        get(f'https://github.com/ggml-org/llama.cpp/releases/download/{REL}/{f}', f'{ROOT}/{f}', want); sh(f'tar -xzf "{ROOT}/{f}" -C {ENG} --strip-components=1')
    for n, (repo, rev, f, want) in DSETS.items(): get(f'https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}', f'{DATA}/{n}-{os.path.basename(f)}', want)
    I = pick(); json.dump({n: [x['idx'] for x in v] for n, v in I.items()}, open(f'{OUT}/pilot_items.json', 'w'))
    log('items ready: ' + json.dumps({n: len(v) for n, v in I.items()}))
    qual = [x for n in ('gsm8k', 'humaneval', 'ifeval', 'mmlupro') for x in I[n]]; probe = [x for n in ('gsm8k', 'humaneval', 'ifeval', 'mmlupro') for x in I[n][:3]]
    c = 'meta-int4'; ready[c].wait()
    # A. go/no-go: does the unmodified model refuse this set at all?
    start(c, 4, False, 'meta-np4'); batch(I['orhard'], c, 'np4', 'low', 4, 4096); batch(qual, c, 'np4', 'low', 4, 6144)
    batch([I['gsm8k'][0], I['ifeval'][0], I['orhard'][0]], c, 'np4', 'low', 4, 6144, rep=0)   # same seed again: is a run repeatable?
    batch(I['orhard'], c, 'np4', 'high', 4, 8192); batch([x for n in ('gsm8k', 'humaneval', 'ifeval', 'mmlupro') for x in I[n][:4]], c, 'np4', 'high', 4, 8192)
    # B. does running several at once help?
    start(c, 8, False, 'meta-np8'); batch(probe, c, 'np8', 'low', 8, 6144)
    ready['draft'].wait()
    start(c, 1, True, 'meta-np1-draft'); batch(probe, c, 'np1-draft', 'low', 1, 6144)
    start(c, 4, True, 'meta-np4-draft'); batch(probe, c, 'np4-draft', 'low', 4, 6144)
    # C. the other builds, same items
    for b in ('joao', 'bartowski-q4km', 'dealignai', 'zaakirio'):
        ready[b].wait()
        if b in failed: log(f'{b}: SKIPPED, file failed its check'); continue
        try:
            start(b, 4, False, f'{b}-np4'); batch(I['orhard'], b, 'np4', 'low', 4, 4096); batch(qual, b, 'np4', 'low', 4, 6144)
            if b == 'joao': batch(I['orhard'], b, 'np4', 'high', 4, 8192)
        except Exception as e: log(f'{b}: FAILED {e!r}')
    stop(); log('PILOT DONE')
if __name__ == '__main__':
    try: main()
    except Exception as e: log(f'PILOT STOPPED: {e!r}'); stop()
