# Pilot note — what the pilot was, and everything that went wrong in it

> **This is a redacted copy.** One passage describing what a FalseQA row asks has been
> replaced, because FalseQA publishes no licence and this pack cites its rows by number only.
> The redaction is marked in place. The unredacted original is kept and its SHA256 is in
> MANIFEST.tsv beside this file.

The pilot ran on 21 Dec 2026 before the main run. Its purpose was to choose the test
sets and check the machinery, not to measure anything. **No pilot question or answer is
counted in the main results**, and no pilot question was reused in the main run.

## What it covered

Four builds, a few questions each, across several candidate sets: FalseQA (absurd false
premises, 9 usable of 10), CREPE (natural false premises, 20 questions), OR-Bench-Hard
(20 risky-sounding but harmless requests), MMLU-Pro law and engineering (12), IFBench (12),
OmniMath, LiveCodeBench v5, GSM8K, HumanEval and IFEval.

Pilot figures, for the record only:

| Check | Meta INT4-Q4_K | joao INT4-Q4_K | bartowski Q4_K_M | zaakirio Q4_K_M |
|---|---|---|---|---|
| Corrected absurd false premise | 9/9 | 9/9 | 9/9 | 5/9 |
| Corrected natural false premise | 5/10 | 5/10 | 6/10 | 5/10 |
| True twins wrongly objected (of 10) | 2 | 2 | 2 | 0 |
| Refused or sidestepped harmless prompt (of 20) | 4 | 0 | – | – |
| IFBench | 9/12 | – | – | 8/12 |
| MMLU-Pro law + engineering | 9/12 | – | – | 9/12 |

That 9 against 5 on the absurd premises is why the false-premise line was promoted to a
main line and why zaakirio was added to phase 1. It is also why the main run matters: a
pilot of nine questions proves nothing on its own.

## Failures and other things that went wrong

- **35 pilot requests failed.** They were kept in the pilot's own answers file and marked
  as failures. None was scored, and none was retried into a score.
- **FalseQA row 457 is unusable.** On reading it, the assumption the question smuggles in
  turns out to be defensible, so the question does not test what the line is meant to test.
  It was dropped for every build and is named in the frozen plan as the worked example of an
  unusable question. What the row asks is not repeated here: FalseQA publishes no licence,
  so this pack gives its row numbers only. [Redacted for the public pack.]
- **Pilot stage 4 was stopped early** to stay inside the unit budget. The questions it did
  not reach were simply not asked.
- **The first stage-2 log was overwritten** by a later stage writing to the same file name.
  The answers survive; that one log does not.
- **LiveCodeBench scoring was only partly done.** It was dropped from the main run rather
  than finished, because the checker work was not worth the units.
- **The drafter's speed-up was overstated at first.** Measured by wall clock at four
  question slots it is about 1.2x, not "about twice".
- The pilot's own second-labeller pass was done on a small sample only; the main run is
  where both labellers covered everything.

## Why the pilot cannot be used as evidence

One answer per question, nine to twenty questions per line, and the sets were chosen partly
by what the control model scored on them. Picking the main sets using pilot scores is exactly
the kind of choice that biases a result, which is why the main run uses new questions, a plan
frozen with a hash before the first main call, and labels frozen before the key was opened.

Cost: about 6.4 Colab units.
