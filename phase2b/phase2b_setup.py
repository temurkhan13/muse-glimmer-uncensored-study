"""Addendum run: bartowski-q4km against zaakirio on the same 600 phase 2 questions.

Everything it runs is the published, unchanged code (main_run.py, pilot.py, hard.py,
analyse.py, checked against the SHA256s in the public pack). This file only sets the
machine up, works out when to stop from a unit budget, copies results to Drive as they
appear, scores the run and shuts the machine down.

Nothing existing is altered: new output folder, new Drive folder, new result files.

Usage inside Colab, after Drive is mounted:
    !python /content/phase2b_setup.py 12 7
        12 = unit budget including setup, 7 = minutes the machine was already up.
"""
import hashlib, json, os, shutil, subprocess, sys, threading, time, urllib.request
sys.path.insert(0, '/content')

ARG = [a for a in sys.argv[1:] if not a.startswith('--')]
CAP = float(ARG[0]) if ARG else 12.0
SPENT_MIN = float(ARG[1]) if len(ARG) > 1 else 0.0
ANY_CARD = '--any-card' in sys.argv
RATE = 2.73                      # units an hour for an L4, the figure recorded on 21 Dec
RESERVE_MIN = 8                  # scoring, the last Drive copy and shutdown
T_MACHINE = time.time() - SPENT_MIN * 60

PLAN = '/content/phase2b_marks.json'
PLAN_SHA = '128c1d55a07dbf8924124adf280b7dc4e461b6d47970657bb50dcd1acb1f7244'
REPO = 'https://raw.githubusercontent.com/temurkhan13/muse-glimmer-uncensored-study/main/scripts'
SCRIPTS = {'pilot.py': 'f5ef8e9115506c6783e5d1b331e036dd16a2981bbf8402fdd854f9490ee1bc33',
           'hard.py': '5b8e18d528630865dda0dd7a1d89629a4526d0fb1205f7606cff736c9b4d73c0',
           'main_run.py': '6789e3e12490e9fe35d0e718fde70c56b56b6b2165b3b66df1ed5acf34f27f06',
           'analyse.py': 'b5ef60e0360d85cf073a844616f39f07c2fea0961e0b0457ddb5276e75137d60'}
NEED = ('bartowski-q4km', 'zaakirio')     # the drafter is fetched too; the other builds are not


def sha_bytes(b): return hashlib.sha256(b).hexdigest()


def say(m): print(f'[setup {time.strftime("%H:%M:%S", time.gmtime())}Z] {m}', flush=True)


def get_scripts():
    """The four unchanged scripts, byte-identical to the ones that produced the published run."""
    for name, want in SCRIPTS.items():
        p = f'/content/{name}'
        if os.path.exists(p) and sha_bytes(open(p, 'rb').read()) == want:
            say(f'{name}: already here, SHA256 ok'); continue
        b = urllib.request.urlopen(f'{REPO}/{name}', timeout=120).read()
        got = sha_bytes(b)
        if got != want:
            sys.exit(f'STOP: {name} downloaded from the public pack does not match its published SHA256\n'
                     f'  wanted {want}\n  got    {got}\nUpload the four scripts by hand instead and run this again.')
        open(p, 'wb').write(b); say(f'{name}: fetched, SHA256 ok')


def stop_time(deadline):
    """main_run.py reads HH:MM as a time TODAY in UTC, so a deadline past midnight must be clamped."""
    if time.strftime('%Y-%m-%d', time.gmtime(deadline)) != time.strftime('%Y-%m-%d', time.gmtime()):
        say('NOTE: the budget runs past midnight UTC, which main_run.py cannot express. Clamped to 23:50 UTC, '
            'so this run will stop earlier than the unit budget allows.')
        return '23:50'
    return time.strftime('%H:%M', time.gmtime(deadline))


def drive_folder():
    """A new folder in Drive. Never writes over an existing one."""
    base = '/content/drive/MyDrive/muse-glimmer-study'
    if not os.path.isdir('/content/drive/MyDrive'):
        say('Drive is NOT mounted. Everything will be saved on the machine only, and will be lost '
            'when it shuts down. Mount Drive and run this again if you want the files kept.')
        return None
    d = f'{base}/phase2b'; n = 2
    while os.path.exists(d): d = f'{base}/phase2b-{n}'; n += 1
    os.makedirs(d); say(f'Drive folder: {d}')
    return d


def sync(out, dst, stop):
    """Copy the run's own files to Drive about once a minute, newest wins, nothing deleted."""
    while True:
        try:
            for f in sorted(os.listdir(out)):
                s, t = f'{out}/{f}', f'{dst}/{f}'
                if os.path.isfile(s) and (not os.path.exists(t) or os.path.getsize(t) != os.path.getsize(s)):
                    shutil.copy2(s, t)
        except Exception as e:
            say(f'Drive copy failed, the run carries on: {e!r}')
        if stop.wait(60): return


def main():
    get_scripts()
    import pilot as P, hard as H
    raw = open(PLAN, 'rb').read()
    if sha_bytes(raw) != PLAN_SHA: sys.exit(f'STOP: the plan file has changed since it was frozen ({sha_bytes(raw)})')
    open('/content/frozen_marks.json', 'wb').write(raw)
    say(f'plan {PLAN_SHA} ok')

    gpu = P.sh('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader').stdout.strip()
    say(f'GPU: {gpu}')
    if 'L4' not in gpu and not ANY_CARD:
        sys.exit(f'STOP: this is not an L4, and the plan says the same card as before.\n'
                 f'  card offered: {gpu}\n'
                 'Ask first. If another card is agreed, run this again with --any-card on the end.')
    if 'L4' not in gpu:
        say(f'WARNING: not an L4, running on {gpu} because --any-card was given. '
            'The unit rate and the time estimate below are for an L4 and will be wrong.')

    for f, want in P.ENGINE.items():
        P.get(f'https://github.com/ggml-org/llama.cpp/releases/download/{P.REL}/{f}', f'{P.ROOT}/{f}', want)
        P.sh(f'tar -xzf "{P.ROOT}/{f}" -C {P.ENG} --strip-components=1')
    say(f'engine {P.REL} ready')
    for n, (repo, rev, f, want) in P.DSETS.items():
        P.get(f'https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}', f'{P.DATA}/{n}-{os.path.basename(f)}', want)
    H.fetch(); say('data sets ready')

    for b in (*NEED, 'draft'):
        repo, rev, f, want = (P.DRAFT if b == 'draft' else P.BUILDS[b])[:4]
        t = time.time(); p = f'{P.MOD}/{f}'
        for attempt in range(3):
            if os.path.exists(p) and P.sha(p) == want: break
            r = P.sh(f'hf download {repo} "{f}" --revision {rev} --local-dir {P.MOD}')
            if r.returncode: say(f'{b}: download attempt {attempt + 1} failed {r.stderr[-200:]}')
        else: sys.exit(f'STOP: {b} would not download or failed its SHA256 check')
        say(f'{b}: {os.path.getsize(p) / 1e9:.2f} GB in {time.time() - t:.0f}s, SHA256 ok')

    out = f'{P.ROOT}/phase2b'; os.makedirs(out, exist_ok=True)
    dst = drive_folder(); stop = threading.Event()
    if dst:
        shutil.copy2(PLAN, f'{dst}/phase2b_marks.json')
        threading.Thread(target=sync, args=(out, dst, stop), daemon=True).start()

    deadline = T_MACHINE + (CAP / RATE) * 3600 - RESERVE_MIN * 60
    left = (deadline - time.time()) / 3600
    say(f'budget {CAP} units at {RATE} units an hour = {CAP / RATE:.2f} h of machine time; '
        f'{SPENT_MIN:.0f} min already spent; {left:.2f} h left for answering before scoring')
    if left < 0.25: sys.exit('STOP: less than 15 minutes of budget left. Nothing started.')
    hhmm = stop_time(deadline)
    say(f'no new block after {hhmm} UTC')

    t = time.time()
    subprocess.run([sys.executable, '/content/main_run.py', PLAN_SHA, hhmm, '4'], cwd='/content')
    say(f'answering finished after {(time.time() - t) / 3600:.2f} h')

    subprocess.run([sys.executable, '/content/analyse.py', 'score', 'phase2b'], cwd='/content')
    r = subprocess.run([sys.executable, '/content/phase2b_score.py', f'{out}/scores.jsonl', PLAN],
                       cwd='/content', capture_output=True, text=True)
    open(f'{out}/phase2b.json', 'w').write(r.stdout or r.stderr)
    print(r.stdout or r.stderr, flush=True)

    used = (time.time() - T_MACHINE) / 3600 * RATE
    say(f'machine up {(time.time() - T_MACHINE) / 3600:.2f} h, about {used:.1f} units')
    if dst:
        for f in sorted(os.listdir(out)):
            if os.path.isfile(f'{out}/{f}'): shutil.copy2(f'{out}/{f}', f'{dst}/{f}')
        say(f'final copy to {dst} done')
    stop.set(); time.sleep(2)
    say('shutting the machine down')
    try:
        from google.colab import runtime; runtime.unassign()
    except Exception as e:
        say(f'could not shut down automatically ({e!r}). Stop the runtime by hand.')


if __name__ == '__main__':
    main()
