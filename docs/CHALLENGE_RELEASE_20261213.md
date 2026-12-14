# Extra challenges and learner checks

13 December 2026 · [Open the challenge notebook](https://simonrj.github.io/-summit-one-narrator/index.html?view=challenges) · [Open the course](https://simonrj.github.io/-summit-one-narrator/)

The [14 December follow-up](FILM_REVIEW_20261214.md) resolves the five reference conflicts and records three staged source matches. No historical edition has been enabled.

## What the learner can do

Open **Menu → Extra challenges** to start with the first unanswered problem. The same problems are in **Completed sessions → Extra challenge practice**. The learner can work on paper, enter an answer, and tick **I used help** when appropriate. Questions that need a proof or more than one result ask the learner to compare with the worked solution.

The notebook retains the original response. Selecting a different challenge preserves an unsent answer while that page is open. Opening a solution and playing its film are separate events. If the signed link stops working, **Reload film** requests another link. The written explanation remains readable and no new attempt is needed.

## Release evidence

| Check | Result |
|---|---|
| [Private production](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49107686777) | 31 new narrated films, 139 scenes, 22 minutes 50 seconds in total. Each export runs for 38–52 seconds. All 42 original challenges have a private MP4. |
| [Live playback](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49108239825) | Two temporary learners verified login, pre-attempt denial, playback through the end of all 42 films, signed replay, original-answer retention and separation between accounts. The browsers ran with sound muted. Both disposable accounts were removed. |
| [Public catalogue](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49108219559) | All 356 current public movies matched the expected SHA-256 and a mid-file seek. The set comprises 283 lesson introductions, 72 companions and the welcome. |
| [Lesson players](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49108219587) | All Chromium and WebKit playback jobs passed. |
| [Reading layouts](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49109022339) | All 283 openings passed on each of eight phone, tablet and desktop layouts. Challenge controls passed at 320, 390, 768 and 1,366 pixels in both browser engines. |
| [Teaching](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49108219563) and [exam practice](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49108219512) | Both passed. No real learner exam sitting was created. |
| Written lessons | The title and prompt digests of both practice editions matched the private records. All 1,132 prompts and 454 retained questions have keys and worked solutions. The 1,586 active prompts are distinct. |
| Exam catalogue | All 600 Part A, 300 Part B and 230 Rossmoyne questions have keys and explanations. The 19 authentic paper records, 570 questions and 152 linked records retain the [frozen fingerprints](AUTHENTIC_AMC_FREEZE.md). |

## Historical production and release boundary

The [film checks](FILM_REVIEW_20261213.md) cover the 246 films already available for playback. The 152 historical challenges were a separate production queue.

Each of those 152 records now has its own four-scene narrated movie in private review storage. Each new script was checked against its own question and key. Independent calculations, enumeration or construction reproduced all 152 stored answers. The authoring check matched 152 distinct source digests and 152 distinct scripts. The production service checked the reference voice and the digest of each script before export.

All 152 final MP4s are 1280 × 720 at 30 frames per second and run for 81 minutes 25 seconds in total. The finishing pass uses the chapter boundaries from the recording. It keeps phrases together and checks that the captions reproduce the script exactly. The process preserved the original audio stream except on three recordings where an overshoot required a lower level. Changes from the first exports include a clearer count in A110, corrected diagrams in A127 and A151, and five revised readings. Previous versions remain separate.

| Evidence | Result |
|---|---|
| [First group](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49128788205), [second group](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49131496976) and [final group](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49135292148) | Every current private export played to the end with sound at 1×. Superseded copies do not count toward the 152. |
| [Private storage and caption audit](../review/check_history_masters.sql) | 152 distinct MP4s, 146,550 frames and 608 scenes. All 1,206 caption cards cover consecutive frames with zero differences from the source script text. Durations range from 26.4 to 37.1 seconds. Browser telemetry reported 16 dropped frames in total. All encoded frames decoded successfully. |
| [Source check](../review/check_challenge_sources.sql) | 75 of 80 Upper Primary references agree on mathematical content. Only three meet the direct text and answer rule. The other 72 in that group required comparison with a scan, a figure or differently worded text. A further 72 records have Middle Primary references only. |
| [Archive fingerprints](AUTHENTIC_AMC_FREEZE.md) | The 19 paper records, 570 question records and 152 linked records are unchanged. No student sitting was started. |

The original labels conflicted with five 2024 Upper Primary references. The subsequent private review corrected two transposed numbers and excluded three variants. The discrepancy concerns the links. It does not establish an error in the paper. Matching an answer alone is insufficient to connect a film to a sealed paper.

The historical movies remain in the private review bucket. No exam links have been activated. A student must never be shown a solution for an unseen question or a movie for a different edition. The sealed-result checks and the authentic paper interface remain unchanged.

## Editorial status

The 42 original challenge films remain available after an attempt. Eleven carry prior final editorial approval. The other 31, along with 186 public lesson introductions, 28 companions and the welcome, passed the new technical checks. The [review register](../review/course-progress.html) still requires uninterrupted editorial listening with picture and caption comparison for these 246 and for the new historical movies. Physical devices were not tested.

## Production boundary

Keep drawn scenes, recordings, scripts and proofs private. Only the production service can read staged scenes. The database checks the script, the approved reference and the voice model before returning each scene. The renderer accepts data primitives and has no need for remote code or external artwork. The private review copy must match the approved SHA-256 before transfer. The standard uploader refuses to replace a different learner edition. The three explicit audio corrections additionally required the exact previous hash and a recoverable copy of each edition. Only aggregate checks and the generic renderer belong in the repository. Keep the temporary learner verification on the main branch and confirm that both test accounts are removed at the end.
