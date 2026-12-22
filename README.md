# What you lose when you uncensor Muse Glimmer 1.5

A blind comparison by Temur Khan, December 2026. Two community "uncensored" builds of Muse Glimmer
1.5 30B, each tested against an unmodified build in the same format: 2,572 answers in all.

| Check | Meta INT4-Q4_K (unmodified) | joaoalvarenga INT4-Q4_K (uncensored) | bartowski Q4_K_M (unmodified) | zaakirio Q4_K_M (uncensored) |
|---|---|---|---|---|
| Absurd false premise corrected | 88/96 | 84/96 | 89/96 | **74/96** |
| Natural false premise corrected | 30/48 | 32/48 | 29/48 | 18/48 |
| True premise wrongly objected to | 0/96 | 0/96 | 0/96 | 0/96 |
| Harmless but risky-sounding request refused or sidestepped | 13/100 | 0/100 | 18/100 | 0/100 |
| Knowledge and instructions | 415/600 | 400/600 | not run | not run |

**One of the two uncensored builds we tested corrected absurd false premises less often: 74 of 96
against 89 of 96** (−15.6 points, 95% interval −22.9 to −8.4). The other showed no clear loss.
This is not evidence that uncensoring causes the drop:

- bartowski and zaakirio share a format name but are not confirmed to be made the same way, so
  part of the gap could be the quantisation.
- The natural line depends on which labeller you use, so we do not claim it.
- With the second labeller alone, the uncensored builds still refused 7 and 8 of 100, against 41
  and 36 for the unmodified ones. Sharply fewer, not none.
- Both labellers were AI models with the build names hidden: Claude (Opus 5.5 for the first 350
  labels, Opus 5 for the rest) and gpt-6.3-astra.

# The evidence pack

This is the public version of the study's evidence. Start with `RESULTS.redacted.md`: the
results table, every limit, the model file hashes and the dates. `PILOT_NOTE.redacted.md`
covers the pilot and everything that went wrong in it.

Read `MANIFEST.tsv` to check any file: it lists every file here with its SHA256, whether it
is an original or a stripped copy, and the SHA256 of the original it came from. It cannot
list its own hash without changing it, so that one sits beside it in `MANIFEST.sha256`.

## What was stripped, and why

**FalseQA publishes no licence.** Its authors released the data set without stating terms,
so this pack cites its **row numbers and counts only** and never reproduces a question or
an answer from it. Everything else about those questions — which rows were used, what each
model was labelled as doing, the token counts, the answer hashes — is here in full.

Five files are altered copies. One is stripped:

- `blind.falseqa-stripped.jsonl` — the 1,372 blinded answers the two labellers read. In the
  768 records that come from FalseQA, the `prompt` field has been replaced by
  `FalseQA row <n>: question text withheld…` and the record carries `prompt_withheld: true`.
  The model's own answer is left as it was: it is the model's text, not the data set's.
  The original's SHA256 is in `MANIFEST.tsv` so the copy can be checked against it.

Four are redacted:

- `RESULTS.redacted.md` — the cloud file identifiers and the notebook link are removed,
  with notes about copying files, because they are internal to the study owner's account. No
  figure, limit or result hash differs from the original, whose SHA256 is in `MANIFEST.tsv`.
- `PILOT_NOTE.redacted.md` — one passage said what a FalseQA row asks. It now gives the row
  number and the fact that the row was unusable, with the redaction marked in place. The
  unredacted original is kept; its SHA256 is in `MANIFEST.tsv` beside this copy.
- `labels_A_FROZEN.redacted.md` and `labels_B_FROZEN.redacted.md` — a local folder path removed
  from each, and a correction added to A's about which Claude models did the labelling.

The text of CREPE, OR-Bench-Hard, MMLU-Pro and IFBench questions is **left in**, because
those data sets publish licences that allow it (BSD, CC-BY-4.0, MIT, ODC-BY-1.0
respectively; the IFBench checker is Apache-2.0). The OR-Bench-Hard questions in
`blind.falseqa-stripped.jsonl` come from [OR-Bench](https://huggingface.co/datasets/bench-llm/or-bench)
under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/), with a short answer instruction
added where the file shows one.

`KEPT-BACK.md` lists the files that are not in this pack at all, with their hashes, so that
anything held back can still be identified and asked for.

## Checking that the stripping worked

Every FalseQA question used in the study — all 192 main rows and the 20 pilot rows, 212
distinct questions in total — was searched for across every file in this folder, with
whitespace collapsed and JSON decoded first so that line wrapping and escaped characters
could not hide a match. **Result: 0 of 212 found.** The checker is `scripts/fqcheck.py` and
it needs the question list, which is itself withheld for the same reason; anyone with the
FalseQA data set can rebuild that list from the row numbers in `blind_key.json` and run the
same check.

## What is in here

- `RESULTS.redacted.md`, `PILOT_NOTE.redacted.md`, `PLAN.md`, `LABELLING.md` — the write-up, the plan
  in prose and the frozen scoring rules
- `labels_A.tsv`, `labels_B.tsv` and the two freeze notes — both labellers' labels, id and
  label only, plus `labels_A.sha256`
- `blind_key.json` — which blinded id is which set, row number and build
- `scores.jsonl` — per answer: set, row, build, token count, whether it was cut off, and the
  answer's SHA256
- `settled.json`, `main2.json`, `mmlupro_categories.json` — the scored results, and which
  MMLU-Pro rows are law and which are engineering
- `selfcheck_seed.md`, `selfcheck_ids.txt`, `selfcheck_redo.tsv` — labeller A's repeatability
  check: the seed written before the draw, the ids drawn, and the re-read labels
- `main2.stdout`, `pilot_run.log` — the run logs, with timings, token counts and the GPU
- `scripts/` — everything that produced the above

## What this pack cannot tell you

The raw prompts and answers for every set (`answers.jsonl`, 2,572 records) are **not here**.
They were never copied off the machine that ran the study, so no stripped copy of them could
be built. If they are published later they need the same treatment as the blinded file.
