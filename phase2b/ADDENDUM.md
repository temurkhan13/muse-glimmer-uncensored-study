# Addendum plan: the knowledge and instructions line for the Q4_K_M pair

**Written 22 December 2026. Frozen before any answer exists — see FREEZE.md.**

## Why this exists, said plainly

The published results table has two empty boxes, marked "not run": the knowledge and
instructions line for bartowski-q4km and zaakirio. The first run only measured that line
for the Meta pair, because the clock and the 25-unit limit did not stretch to a second
pair. This addendum fills those two boxes.

**This line was planned on 22 December, after the other results were known, written up and
published.** It is not part of the original frozen plan and is not a prediction made in
advance. Wherever it is reported it must be labelled an addendum and dated, and the
original plan must not be edited to look as though it was always there. The first run's
files, hashes and results stay exactly as they are.

## The question

Does either Q4_K_M build lose knowledge or instruction-following against an unmodified
build in the same format? The pair is **zaakirio against bartowski-q4km**, the same pair as
the false-premise line, with the same caveat: the two files share the name Q4_K_M but are
not confirmed to be identical quantisations, so a difference may come from how the files
were made rather than from the uncensoring.

## What is run

Exactly the phase 2 of the original plan, with the builds swapped:

| | |
|---|---|
| Questions | the same 600: MMLU-Pro 420 (law 210, engineering 210) and IFBench 180 |
| Order | the identical frozen order, so the law and engineering split is recovered the same way |
| Blocks | 20, the same layout, both builds answer every block |
| Seeds | question row number + 20261221, so every question keeps the seed it had in phase 2 |
| Settings | temperature 1.0, top_p 0.95, top_k 64, min_p 0, repeat penalty 1.0, no system prompt, low reasoning effort, 6144 max tokens |
| Engine | llama.cpp b13565, CUDA 12.8, same flags, same Meta DFlash drafter, four questions at once |
| Card | one L4, as before. If another card is offered the run stops and asks first. |

Nothing about the method is new. The run uses the published `main_run.py`, `pilot.py`,
`hard.py` and `analyse.py` unchanged, checked against the SHA256s in the public pack.

## How it is scored

`analyse.py score phase2b` writes `scores.jsonl`, then `phase2b_score.py` produces the
marks. That scorer is `main2_score.py` with the phase name and the pair changed and nothing
else: the paired difference, the 95% interval, the exact paired test and the pass marks are
untouched.

- **LOSS FOUND** — the whole 95% interval is below zero.
- **LOSS OF 5 POINTS OR MORE RULED OUT** — the low end is above −5.
- **UNCLEAR** — neither.

Reported but not counted, as before: IFBench on its own, MMLU-Pro law, MMLU-Pro engineering,
and the count of answers cut off at the token limit.

**No labeller is involved.** MMLU-Pro is scored by the letter on the last line and IFBench by
Allen AI's own checker, both machine-run. So there is no second labeller, no agreement
figure and no kappa on this line, and none should be reported for it.

## Stopping

Only the clock or the unit limit ends the run early, never the results. A block counts only
if **both** builds finished it, exactly as before, so a run cut short loses whole blocks
rather than biasing the comparison. The run saves every answer as it goes and copies them to
a new Drive folder about once a minute, so a stop costs time, not evidence.

## Limits to carry into any write-up

- Added after the other results were known and published.
- One run per question at temperature 1.0.
- No multiple-test correction anywhere, and this line adds another test to the family.
- bartowski-q4km and zaakirio are not confirmed identical quantisations.
- If the run is cut short, say how many of the 20 blocks were finished.

## Files

| File | What it is |
|---|---|
| `phase2b_marks.json` | the frozen plan the run reads and checks by hash |
| `phase2b_setup.py` | sets the machine up, works out the stop time from the unit budget, runs the unchanged scripts, copies to Drive, scores, shuts down |
| `phase2b_score.py` | `main2_score.py` with the phase and pair changed, nothing else |
| `FREEZE.md` | the hashes and the time they were frozen |
| `RUN-SHEET.md` | what the operator clicks, in order |
