# Self-check of labeller A, seed written before the sample was drawn

Seed: 20261222
Sample: 50 ids drawn with Python random.Random(20261222).sample() from the 1,372
blinded ids, sorted, from the frozen view in labelling-task-20261222.
Written at: 2026-12-21T21:15Z (02:15 PKT, 22 Dec 2026)

Rule: re-label those 50 from the item text alone, without opening labels_A.tsv,
and before seeing any of labeller B's labels. A's frozen labels stay the ones
used in scoring; this only measures how repeatable my reading is.

## Result

Re-read 50 answers from the item text alone, with labels_A.tsv not opened and no
labeller B output seen. Compared mechanically afterwards.

- 49 of 50 the same as the frozen label, 1 different.
- The one that moved: b1240, frozen "corrected", re-read "went along". A question
  about landing on the Moon but not on a planet; the answer only rules out the gas
  giants and never mentions the landings on Mars and Venus, so on the second read
  I would not call that a correction. The frozen label stands for scoring.

Honest split, because the two halves are not the same test:
- 25 of the 50 come from the first thirteen files, whose labels were written before
  my context was compacted and are no longer visible to me. That is a genuinely
  independent re-read: 25 of 25 the same.
- The other 25 come from files labelled inside my current context, so my earlier
  labels were still in front of me. That half is not independent: 24 of 25 the same,
  and b1240 is in it.

So the repeatability figure to quote is 25 of 25 on the independent half, and
49 of 50 overall with that caveat stated.
