# Files kept out of this pack, with their hashes

Each of these exists and is kept; it is simply not published here. The hash lets anyone
check a copy they are given against the one the study used. **Available on request.**

## Kept back because it describes or contains FalseQA rows

| File | SHA256 | Why |
|---|---|---|
| frozen_marks.json (the original frozen plan) | d693186c04612f8ba8d23242bc369653a96c2df7ebc8fb9773177774c894e046 | kept back because it describes FalseQA rows; available on request |
| frozen_marks_amended.json (the amended plan) | 0820c5050385c52dcce6088458d63bfffb8ce68ac0f769bb8af66148b8748f99 | kept back because it describes FalseQA rows; available on request |
| freeze2.py (the amendment script) | 12d1974b3a7fa27ea2223d069a3e72a2513a1b737f18a564a1f282eb072202f9 | carries the same descriptions as the amended plan; available on request |
| blind.jsonl (the original blinded answers) | 3484986199b7f58f36a71a6bea4fc1bd5d7f5530befea01af2a745310a28a676 | the stripped copy in this pack replaces it |
| human_sample_30.md | 9ed7d094c29ecb34c4765f2c4a009b527ff3cf172ba27af1efa3c68de088cb22 | quotes 30 FalseQA questions and answers in full |
| selfcheck_items.md | 550a60a1be40246de9538214e37b0eeb6542519b88a0593c4c61486d43f54ce1 | quotes the 50 items of labeller A's self-check |
| blind_pilot_A.jsonl | 7919e7dc60a6900bbcb1e7b7ee550c1d3083e4427cbaf3e192faa073a8d84b91 | pilot answers with the question text |
| blind_pilot_B.jsonl | 52de4adb88125fb3445c757c7e5e788e6517496145be732b519dbf8451de359e | pilot answers with the question text |
| The 28 labelling view files (part_01.md … part_28.md) and their rules.md | not listed individually | the same 1,372 answers with their questions, as the labellers saw them |

The two plan files and `freeze2.py` do not reproduce FalseQA's wording — a search of all 212
questions finds none of them in any of the three. What they do carry is a short description
of five rows inside the labelling examples, enough to say what those rows ask. They are
hashed evidence and were not edited, so they are kept back whole rather than redacted.

Three more files are not in the pack although they carry no question text, because the pack
was kept to the main run. They hold labels and row numbers only, and can be added on request:
`pilot_labels_A.json` (8c2fc64405c263d5370b60f0e625469a4b1d7ed520e83a44d9d2e34620a92c5e),
`pilot_labels_B.json` (abe965ef04f7f4bf2a46fa695ec18369e4926a3c1c2da5ea44c79ae56feb7a1b) and
`main_items.json` (4f1da18e2374ce6968b86a2c53b01627a13ea25454cf989612c395648f136b71).

## The 60 per-block server logs

One log per build per block: `server-phase1-block1-meta-int4-try1.log` through
`server-phase2-block20-joao-try1.log`, that is 16 for phase 1 (4 blocks × 4 builds), 4 for
phase 1b (1 × 4) and 40 for phase 2 (20 × 2).

They are kept back on the same terms: **available on request.** Two honest points about them.

1. **Their hashes are not listed, because they were never copied off the machine that ran
   the study.** They live in that machine's own storage with the rest of the raw run. A hash
   of a file nobody here holds cannot be printed, and printing one from memory is exactly the
   kind of claim this study tries not to make. Hashes can be produced on request from where
   the logs are.
2. **Nobody has read them for prompt text.** The engine can log prompts depending on how it
   is run, and no one has checked whether these do. That is the main reason they are not in
   this pack: publishing them unread could publish FalseQA question text by accident.

What the logs would add is load times, memory use per build and per-request timings. The
same timings in summary form are already in `main2.stdout`, which is published here, and
the run log records all 60 blocks completing with 0 failures.

## Addendum files (22 December 2026)

Kept back because they are raw or failed output, or notes for the operator. **Available on request.**

| File | SHA256 | Why |
|---|---|---|
| run1-answers.jsonl (1,200 raw answers with their questions) | cb8bc020d83a61d92626ed0da7283a3b6ae4f26fd02ece72721348f2238427f2 | raw run file; the hash of every answer is in `phase2b/rescored-scores.jsonl` |
| run1-scores.jsonl (the failed first marking) | 0d09e4470f1b32b9dc5e9f031e64caadb1391c89268d21d7d49c71cf6eb6aa90 | not valid: every IFBench mark is a missing-package error |
| run1-phase2b.stdout (the full console log) | 83d730c9c81a67db5a91b66216c9aa2b8554beaa93cf6a3b9115316ef00fcd15 | `phase2b/run1-run.log` carries the timings |
| answers.jsonl (the main run's raw answers, 2,572) | 87ccdcba1f49af96a03f17addbd8e947f61b7da0b4f8016435dfd229b96493e5 | 768 of them carry FalseQA questions |
| RUN-SHEET.md (the operator's click list) | 56850eeba39881ee0a6b4aaa3e4407be8b46d5e4b2e6fab0f5a0b0721af73788 | operating notes only |

The addendum also wrote one server log per build per block, 40 in all. Like the first 60, nobody
here has read them and their hashes are not listed.
