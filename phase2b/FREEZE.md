# Freeze note — addendum plan, phase 2b

Frozen at **2026-12-22 10:33:42 UTC** (2026-12-22 15:33:42 PKT), before any answer to these questions exists for either
bartowski-q4km or zaakirio. No machine has been started for this line and no units have
been spent on it.

| File | Bytes | SHA256 |
|---|---|---|
| `phase2b_marks.json` | 13728 | `128c1d55a07dbf8924124adf280b7dc4e461b6d47970657bb50dcd1acb1f7244` |
| `phase2b_setup.py` | 8199 | `c37aac19730c9deae49b710a2e94c121bc3052d60fcffd1d4db5505e515111a4` |
| `phase2b_score.py` | 3912 | `afd2d7d6107f3f18b8029bd9e7c4b95ac6c8dd1b767faad291f1aed9f5b4090e` |
| `ADDENDUM.md` | 4343 | `070a517267135eafb38c3af1b5afa6dfd9e06d190b99ed956f576cb8bc96b548` |
| `RUN-SHEET.md` | 2759 | `56850eeba39881ee0a6b4aaa3e4407be8b46d5e4b2e6fab0f5a0b0721af73788` |

The plan the run reads is `phase2b_marks.json`. Its hash is written into
`phase2b_setup.py`, and `main_run.py` is given the same hash on the command line and
refuses to run if the file has changed by one byte.

**The four scripts that do the work are unchanged from the published run** and are fetched
from the public pack, each checked against the SHA256 it has there:

| Script | SHA256 |
|---|---|
| `pilot.py` | `f5ef8e9115506c6783e5d1b331e036dd16a2981bbf8402fdd854f9490ee1bc33` |
| `hard.py` | `5b8e18d528630865dda0dd7a1d89629a4526d0fb1205f7606cff736c9b4d73c0` |
| `main_run.py` | `6789e3e12490e9fe35d0e718fde70c56b56b6b2165b3b66df1ed5acf34f27f06` |
| `analyse.py` | `b5ef60e0360d85cf073a844616f39f07c2fea0961e0b0457ddb5276e75137d60` |

Those four hashes are the same ones the first run's own log line recorded, so this addendum
is answered by the same code that produced the published results.

The parent plan is `frozen_marks_amended.json`,
`0820c5050385c52dcce6088458d63bfffb8ce68ac0f769bb8af66148b8748f99`, which is unchanged and
untouched by this addendum.
