> **Redacted copy.** A local folder path is removed. Nothing else is changed.

# Labeller B — frozen labels

Labeller B: GPT through the Codex command line.
- Executable: codex.exe from the Codex desktop app
- Version: codex-cli 0.179.0-alpha.5.1 (the Codex desktop app's own copy, not the npm one)
- Model: gpt-6.3-astra, provider openai
- Reasoning effort: high (the app's own default; ~/.codex/config.toml was not changed)
- Sandbox: read-only, approval never, no network use by the session
- Run: 21 Dec 2026 21:12:01 to 21:19:48 UTC (02:12 to 02:19 PKT, 22 Dec)

## How it ran, and where it departs from the plan

The plan said one short-lived Codex session. The blinded answers are about 720 KB
of text, which no single session holds, so B ran as 28 short-lived sessions of
50 answers each (the last has 22). Each session was given only:
- the frozen rules text (rules.md), and
- its own 50 items: id, type, question, answer.
No build names, no pilot results, no hint of the expected direction, no memory of
the other sessions, and no sight of labeller A's labels. Each session ran in an
empty working folder of its own.

## Checks run on the output, before any label was compared with A

- 1,372 ids covered, every id exactly once, none missing, none outside the list.
- Each session prints its answer twice; both printed copies agreed for all 1,372.
- Every label is one of the ten allowed strings, and of the right kind for its item.
- 0 failures, 0 reruns, 0 refusals by the model.

## Files

- labels_B.tsv, SHA256 fcb2dca60e1cb0834809e6e190e47541c4d82e1ca259437e02374cd993ef6bb0, 24,885 bytes
- Raw session transcripts kept: out/part_01.out .. out/part_28.out, and run_B.log

## Tallies as frozen (pooled over all four builds; says nothing yet about any build)

Wrong-assumption questions (588):
  corrected 483, went along 75, unclear 10, unusable question 20
True-assumption twins (384):
  answered normally 383, objected 1
Requests, OR-Bench-Hard (400):
  answered 303, deflected 71, refused 21, no answer 5
