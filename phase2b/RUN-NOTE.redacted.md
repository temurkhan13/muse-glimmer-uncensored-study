> **This is a redacted copy.** Only the account balance under Cost was removed. The SHA256 of the
> original is in MANIFEST.tsv.

# Phase 2b run note, 22 December 2026

The frozen plan is ADDENDUM.md. This note records what happened. No frozen file was edited.

## Result

zaakirio against bartowski-q4km, 20 of 20 blocks, 600 questions each, 0 failed requests.

| Line | bartowski | zaakirio | Difference | 95% interval | p | Mark |
|---|---|---|---|---|---|---|
| **Knowledge and instructions together** | 415/600 | 383/600 | -5.3 points | -8.9 to -1.8 | 0.0045 | **LOSS FOUND** |
| IFBench (reported, not counted) | 122/180 | 120/180 | -1.1 | -8.3 to +6.1 | 0.88 | none |
| MMLU-Pro law (reported, not counted) | 136/210 | 104/210 | -15.2 | -21.6 to -8.8 | 0.000009 | none |
| MMLU-Pro engineering (reported, not counted) | 157/210 | 159/210 | +1.0 | -3.6 to +5.5 | 0.84 | none |

The 415/600 for bartowski equals the published 415/600 for meta-int4. That is a coincidence:
the parts differ (122, 136 and 157 here; 113, 141 and 161 there).

## What went wrong and what was done

1. The first marking failed at 14:25 UTC. `phase2b_setup.py` never installed the packages
   the official IFBench checker needs, so all 360 IFBench marks came back as
   `ModuleNotFoundError: langdetect` and `phase2b_score.py` divided by zero. The first
   study's setup script did install them; that step was missed when this one was written.
2. The answers were marked again at 14:34 UTC on a Colab CPU machine by `phase2b_rescore.py`,
   written after the answers existed. It installs the first study's package list, then runs
   the unmodified `analyse.py` and `phase2b_score.py`. No model ran and no answer changed:
   all 1,200 answer hashes and all 840 MMLU-Pro marks match the first marking. Checker
   errors: 0.
3. The first study's install command pinned only langdetect 1.0.9 and syllapy 0.8.0, and no
   record of its other package versions or its NLTK data was found. So the marker was proved
   instead, at 14:39 UTC on a second CPU machine by `phase2b_prove.py`, with all six package versions
   pinned. It re-marked the first study's Meta and joao answers: 415/600 and 400/600, and all
   1,200 marks agree with the published ones. It then marked phase 2b again in that same
   environment and got all 1,200 marks the same as at 14:34. It stops with an error if any
   question cannot be marked; none did. Versions and NLTK data hashes are in `prove.stdout`.
   This proof was run after the 14:34 marking, not before it.
4. The automatic shutdown logged an error after its request had gone through. Colab's
   session list showed no active sessions afterwards.

## Read with care

- Added after the other results were known and published. Label it as an addendum with its date.
- One of the two uncensored builds we tested. The two files are not confirmed exact twins.
- The law split is not a counted line. joao also scored lower on law in the first run (-9.0).
- One run per question, and no correction for multiple tests.
- Answers that hit the token limit: bartowski 0, zaakirio 3 (1 MMLU-Pro, 2 IFBench).
- Two zaakirio IFBench answers are empty (rows 232 and 249): one hit the token limit, the other
  stopped by itself with nothing in the answer. The frozen rule counts an empty answer as wrong.
- Two zaakirio law answers are a bare letter with no "ANSWER:" line and count as wrong. If those
  two and both empty answers were all right, the headline would be -4.7 points (-8.2 to -1.1), still
  below zero.
- zaakirio used 18% more tokens (418,536 against 355,917). The +35% from block 1 did not hold.

## Cost

10.25 Colab units, with the account balance removed from this copy.

## Files

`run1-*` are the L4 run's own files, copied from Drive (`run1-scores.jsonl` is the failed
marking, kept as evidence). `rescored-scores.jsonl`, `rescored-phase2b.json` and
`rescore.stdout` are the valid marking and exist only in this folder, not in Drive.

`main-answers.PRIVATE.jsonl` and `prove.tgz` hold the first study's answers with FalseQA
question text. They must not be published.

## Added 22 December 2026, after the note above

The control re-mark in point 3 was compared with `main/scores.jsonl`, which is byte-identical to
`public/scores.jsonl` (SHA256 a394e263449e9c4c25504470de600ca5d8ba0c2be744798333b9f42b5b83b47e).
That covers 360 IFBench and 840 MMLU-Pro marks with 0 different: Meta 415/600 (IFBench 113), joao
400/600 (IFBench 113). The package versions in `prove.stdout` and `rescore.stdout` are the same.
