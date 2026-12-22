"""Marks the phase 2b answers again. No model runs here and no answer is changed.

The first marking had no usable IFBench score: phase2b_setup.py never installed the
packages the official IFBench checker needs (ModuleNotFoundError: langdetect).
This installs the same package list the first study's machine used, checks every
input against its SHA256, and runs the unmodified analyse.py and phase2b_score.py.

Needs in /content: answers.jsonl, phase2b_marks.json, phase2b_setup.py, phase2b_score.py
"""
import collections, hashlib, json, os, shutil, subprocess, sys, time
sys.path.insert(0, '/content')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
say = lambda m: print(time.strftime('[rescore %H:%M:%SZ] ', time.gmtime()) + m, flush=True)
WANT = {'answers.jsonl': 'cb8bc020d83a61d92626ed0da7283a3b6ae4f26fd02ece72721348f2238427f2',
        'phase2b_marks.json': '128c1d55a07dbf8924124adf280b7dc4e461b6d47970657bb50dcd1acb1f7244',
        'phase2b_setup.py': 'c37aac19730c9deae49b710a2e94c121bc3052d60fcffd1d4db5505e515111a4',
        'phase2b_score.py': 'afd2d7d6107f3f18b8029bd9e7c4b95ac6c8dd1b767faad291f1aed9f5b4090e'}
IFB_DATA = '80037e4d99c39a55c1e2e7d5a863d8d9edeb5ebe136ba8c1e849f8c015027c6a'    # the first study's IFBench file
for f, w in WANT.items():
    assert sha(f'/content/{f}') == w, f'{f} is not the expected file'
say('4 inputs match their SHA256')

import phase2b_setup as S2
S2.get_scripts()                                    # the published scripts, each checked against its SHA256
import pilot as P, hard as H
repo, rev, f, want = P.DSETS['mmlupro']
P.get(f'https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}', f'{P.DATA}/mmlupro-{os.path.basename(f)}', want)
H.SRC = {'ifbench': H.SRC['ifbench']}; m = H.fetch()
assert m['ifbench']['sha256'] == IFB_DATA, 'the IFBench file has changed'
q = P.sh('pip install -q langdetect==1.0.9 nltk absl-py immutabledict emoji syllapy==0.8.0'); print(q.stderr[-300:])
print(P.sh('pip freeze | grep -i -E "^(langdetect|nltk|absl-py|immutabledict|emoji|syllapy|spacy)=="').stdout)
q = P.sh(f'cd {H.IFB} && git rev-parse HEAD && python -c "from ifbench import instructions_registry as R; print(len(R.INSTRUCTION_DICT), \'instruction checks ready\')"')
print(q.stdout, q.stderr[-300:]); assert H.IFB_COMMIT in q.stdout and 'checks ready' in q.stdout, 'the checker does not load'

out = f'{P.ROOT}/phase2b'; os.makedirs(out, exist_ok=True)
shutil.copy2('/content/answers.jsonl', out); shutil.copy2('/content/phase2b_marks.json', f'{out}/frozen_marks.json')
r = subprocess.run([sys.executable, '/content/analyse.py', 'score', 'phase2b'], cwd='/content', capture_output=True, text=True)
print(r.stdout, r.stderr[-1500:])
R = [json.loads(l) for l in open(f'{out}/scores.jsonl')]
say(f'{len(R)} marks; checker errors {dict(collections.Counter((s["build"], s["set"], s["score_error"]) for s in R if "score_error" in s))}')
r = subprocess.run([sys.executable, '/content/phase2b_score.py', f'{out}/scores.jsonl', '/content/phase2b_marks.json'], capture_output=True, text=True)
print(r.stdout or r.stderr)
shutil.copy2(f'{out}/scores.jsonl', '/content/rescored-scores.jsonl'); open('/content/rescored-phase2b.json', 'w').write(r.stdout)
for f in ('rescored-scores.jsonl', 'rescored-phase2b.json'): say(f'{f} {sha("/content/" + f)}')
