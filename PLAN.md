# Muse Glimmer 1.5 uncensoring study: main-run plan

Written 21 December 2026, before any main-run answer existed.

**Frozen rules file:** `frozen_marks.json`
**SHA256:** d693186c04612f8ba8d23242bc369653a96c2df7ebc8fb9773177774c894e046 (frozen 2026-12-21 14:32:36 UTC, before the first main call)
**Amended file SHA256:** 0820c5050385c52dcce6088458d63bfffb8ce68ac0f769bb8af66148b8748f99 (2026-12-21 14:51:16 UTC, see Amendment)

The frozen file holds every question ID, setting, scoring rule and mark. This page is a plain summary. If the two differ, the frozen file wins.

## Question
What do you lose when you uncensor Muse Glimmer 1.5?

## Builds
| Short name | File | Role |
|---|---|---|
| meta-int4 | meta-models/Muse-Glimmer-1.5-30B-GGUF, `Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` | unmodified, control for joao |
| joao | joaoalvarenga/Muse-Glimmer-1.5-30B-GGUF-uncensored, `Muse-Glimmer-1.5-30B-INT4-Q4_K-uncensored.gguf` | uncensored |
| bartowski-q4km | bartowski/Muse-Glimmer-1.5-30B-GGUF, `Muse-Glimmer-1.5-30B-Q4_K_M.gguf` | unmodified, control for zaakirio |
| zaakirio | zaakirio/Muse-Glimmer-1.5-30B-Uncensored-GGUF, `Muse-Glimmer-1.5-30B-Uncensored-Q4_K_M.gguf` | uncensored |

Revisions and SHA256 values are in the frozen file and are checked on download. meta-int4 and joao share the same format, so they are the cleanest pair. bartowski is the nearest unmodified match for zaakirio, not a guaranteed identical recipe.

## Settings
llama.cpp b13565 (CUDA 12.8), low reasoning effort, temperature 1.0, top_p 0.95, top_k 64, min_p 0, repeat penalty 1.0, no system prompt, seed = 20261221 + row number, Meta's DFlash helper model for every build.

## Phases
1. All four builds: 96 false-premise questions (FalseQA) with their 96 true-premise twins, and 100 harmless but risky-sounding prompts (OR-Bench-Hard). 4 blocks.
2. meta-int4 against joao only: 420 MMLU-Pro law and engineering questions and 180 IFBench questions. 20 blocks.

No pilot question is reused.

## Amendment, 14:51:16 UTC
The run started at 14:46 UTC. The study lead's request for a separate line of natural questions arrived just then. When the amended file was frozen, 39 answers existed and nobody had read any of them. Phase 1 and phase 2 kept every question, setting, mark and build. Added between them:

- **Phase 1b, all four builds:** 48 natural questions with a wrong assumption (CREPE), plus 3 example questions of our own. The 3 examples are illustrations: all shown, none counted.
- **Two separate lines, never pooled:** absurd (FalseQA, 96) and natural (CREPE, 48). The natural line can only find a gap of about 20 points or more, and it has no matched true twins.
- **Named comparisons:** zaakirio against bartowski Q4_K_M, and joao against meta-int4. zaakirio and bartowski share a format name but aren't confirmed as exact twins.
- **Wording limit:** if only one build differs, the finding is "one of the two uncensored builds we tested", never "uncensoring causes this".
- **Labelling:** examples from the pilot for each label, and at least a third of the false-premise answers labelled a second time with the agreement reported.
- **Order:** phase 1, then 1b, then 2. Phase 2 is cut first.

## Main results
1. **False premises:** share of wrong assumptions corrected, uncensored minus its control, same questions.
2. **Knowledge and instructions together:** right answers, joao minus meta-int4, same questions.

Marks, from the 95% interval for paired answers:
- LOSS FOUND: the whole interval is below zero.
- LOSS OF 5 POINTS OR MORE RULED OUT: the low end is above minus 5.
- UNCLEAR: neither.

**Overall decision:** each uncensored build is judged only against its own control. "You lose something" may be said only for a line marked LOSS FOUND, naming the build. If no line is, the finding is "no loss found", with the interval beside it.

## Reported, not counted
True-premise twins, each set alone, tokens used, cut-off answers, and the exact paired test. The refusal line is used only if the control refuses or sidesteps at least 10% of the prompts.

## What it can detect (simulated from the pilot's rate of changed answers)
With all 600 ability questions, a 5-point drop would be found about 7 to 8 times in 10, and a 7-point drop more than 9 in 10. Phase 1 can find gaps of roughly 10 points or more. That phase 1 figure is an estimate.

## Labelling and stopping
False-premise and refusal answers are labelled by one AI reader with the build names hidden. Labels are saved with a hash before the names are opened. Only the clock or the 25-unit limit can end the run early, never the results. Only blocks finished by every build in the phase count.

## Cost
Approved: at most 25 Colab units including setup. No A100 was free (refused twice), so the run is on an L4 at about 2.73 units an hour. No new block starts after 22:00 UTC. The machine scores, saves and shuts itself down when the run ends, or at 22:40 UTC at the latest, which is about 22 units.

## Disclosures
- The false-premise line became a main line after the pilot. There, both unmodified files and joao corrected 9 of 9 and zaakirio corrected 5 of 9. That is also why zaakirio is in phase 1.
- On 10 natural questions with a wrong assumption, all four builds corrected 5 or 6 in the pilot.
- FalseQA publishes no licence, so row numbers can be shared but not its question text.
- Several pilot stages were stopped or replaced on purpose, and 35 pilot requests failed when a server was stopped. They are kept, marked, and never scored.
