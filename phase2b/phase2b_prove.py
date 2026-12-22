"""Proves the marker, then marks phase 2b again in the same environment. No model runs.

Part 1 re-marks the first study's Meta and joao answers with the unmodified analyse.py and
main2_score.py. It must give 415/600 and 400/600 and agree with the published scores.jsonl
question by question, or this stops. Part 2 then marks phase 2b in that same environment and
compares it with the 14:34 UTC marking. Any question the checker cannot mark stops the run.

Needs in /content: prove.tgz unpacked (see WANT).
"""
import hashlib, json, os, shutil, subprocess, sys, time
sys.path.insert(0, '/content')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
say = lambda m: print(time.strftime('[prove %H:%M:%SZ] ', time.gmtime()) + m, flush=True)
WANT = json.load(open('/content/prove_inputs.json'))
for f, w in WANT.items(): assert sha(f'/content/{f}') == w, f'{f} is not the expected file'
say(f'{len(WANT)} inputs match their SHA256')
import phase2b_setup as S2
S2.get_scripts()
import pilot as P, hard as H
repo, rev, f, want = P.DSETS['mmlupro']
P.get(f'https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}', f'{P.DATA}/mmlupro-{os.path.basename(f)}', want)
H.SRC = {'ifbench': H.SRC['ifbench']}; m = H.fetch()
assert m['ifbench']['sha256'] == '80037e4d99c39a55c1e2e7d5a863d8d9edeb5ebe136ba8c1e849f8c015027c6a'
q = P.sh('pip install -q langdetect==1.0.9 syllapy==0.8.0 nltk==3.10.4 absl-py==2.0.0 immutabledict==4.3.1 emoji==2.16.0'); print(q.stderr[-300:])
print(sys.version.split()[0], P.sh('pip freeze | grep -i -E "^(langdetect|nltk|absl-py|immutabledict|emoji|syllapy|spacy)=="').stdout)
assert H.IFB_COMMIT in P.sh(f'cd {H.IFB} && git rev-parse HEAD').stdout


def mark(folder, plan, answers, scorer):
    out = f'{P.ROOT}/{folder}'; os.makedirs(out, exist_ok=True)
    shutil.copy2(f'/content/{answers}', f'{out}/answers.jsonl'); shutil.copy2(f'/content/{plan}', f'{out}/frozen_marks.json')
    r = subprocess.run([sys.executable, '/content/analyse.py', 'score', folder], cwd='/content', capture_output=True, text=True)
    print(r.stdout, r.stderr[-1500:]); assert r.returncode == 0
    S = {(s['set'], s['idx'], s['build']): s for s in map(json.loads, open(f'{out}/scores.jsonl')) if s['set'] in ('mmlupro', 'ifbench')}
    bad = [(k, s.get('score_error')) for k, s in S.items() if s.get('correct') not in (True, False) or 'score_error' in s]
    assert not bad, f'STOP: {len(bad)} questions could not be marked: {bad[:5]}'
    r = subprocess.run([sys.executable, f'/content/{scorer}', f'{out}/scores.jsonl', f'/content/{plan}'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return S, json.loads(r.stdout), r.stdout


def compare(S, old, name):
    O = {(s['set'], s['idx'], s['build']): s for s in map(json.loads, open(f'/content/{old}')) if s['set'] in ('mmlupro', 'ifbench')}
    assert set(S) == set(O) and len(S) == 1200, 'the two markings do not cover the same questions'
    d = [k for k in S if S[k]['correct'] is not O[k]['correct']]; h = [k for k in S if S[k]['answer_sha256'] != O[k]['answer_sha256']]
    say(f'{name}: {len(S)} marks compared, {len(d)} differ, {len(h)} answer hashes differ')
    assert not d and not h, f'STOP: {name} does not reproduce: marks {d[:20]} answers {h[:5]}'


M = 'MAIN 2: knowledge and instructions together'
S, r, _ = mark('proof', 'frozen_marks_amended.json', 'main-answers.jsonl', 'main2_score.py')
say(f'Meta {r[M]["control"]}/600, joao {r[M]["uncensored"]}/600')
compare(S, 'main-scores.jsonl', 'first study')
assert (r[M]['n'], r[M]['control'], r[M]['uncensored']) == (600, 415, 400), 'STOP: totals do not reproduce'
say('MARKER PROVED')
S, r, text = mark('phase2b', 'phase2b_marks.json', 'answers.jsonl', 'phase2b_score.py')
compare(S, 'rescored-scores.jsonl', 'phase 2b against the 14:34 marking')
assert text == open('/content/rescored-phase2b.json').read(), 'STOP: phase 2b result differs'
say(f'bartowski {r[M]["control"]}/600, zaakirio {r[M]["uncensored"]}/600, {r[M]["mark"]}')
print(P.sh(f'cd {H.IFB}/ifbench && find .nltk_data -name "*.zip" | xargs -r sha256sum').stdout)
say('ALL CHECKS PASSED')
