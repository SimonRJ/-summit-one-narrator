# Film review • 14 December 2026

## Historical films

All five disputed labels were resolved in a private register. The 2024 Upper Primary references included two swapped numbers and three versions with different inputs. The corrected numbers are leads for source verification. The other three films are excluded from those exam links. The original labels are preserved in the frozen archive.

The comparison covered the question, key, script and captioned scene previews. Independent checks enumerated all 24 visit orders and 720 digit placements, counted written zeroes, iterated both sequences and enumerated both sets of legal routes. The [source audit](../review/check_challenge_sources.sql) now uses the reviewed references. A replacement source, question or selected master invalidates the corresponding candidate.

| Source check | Films | Decision |
|---|---:|---|
| Exact question text and key | 3 | Source records staged. No approval, media hash or storage version attached. |
| Original image or figure required | 69 | Withhold pending matching source evidence. |
| Different wording | 5 | Withhold pending matching source evidence. Includes both corrected numbers. |
| Different inputs | 3 | Exclude from the corresponding Upper Primary solutions. |
| No Upper Primary reference | 72 | Keep outside the Upper Primary catalogue. |
| **Total** | **152** | **No historical films enabled.** |

The [master audit](../review/check_history_masters.sql) found all 152 distinct current files, 608 scenes and 1,206 caption cards. The text of each scene matched its script. The [archive fingerprints](AUTHENTIC_AMC_FREEZE.md) matched before and after the changes. No sitting was started. The private register is unavailable to anonymous and authenticated app roles. The live sealed-result checks are unchanged.

## Listening notes

These observations cover complete narration with timed frame samples for eight [current public editions](../review/public-film-checks-20261213.csv). They grant no uninterrupted viewing credit. All 246 previously listed films and all 152 historical films still require that review.

| Film | Finding |
|---|---|
| S052 | The distance from one doubles five times. At 2m 20s the picture distinguishes jumping over a broken rung from landing on it. Both final jumps are counted once in the recap. |
| T05.E | The two sandwich cases and six-tray cross-check agree. The outfit answer follows the question too quickly. The preview adds 56 frames of thinking time before the equation. |
| T13.E | Both notch diagrams and the perimeters agree. At 72s the original already reveals the final value during the question. In the preview the answer is hidden through 75s and visible by 76s. |
| T14.E | The timetable respects the busiest pupil and the two-meetings-per-slot limit. The extra meeting requires a rearrangement. |
| T15.E | At 22.82s the opening word of the instruction to pair groups is unclear. The preview uses the speaker's own word from the later explanation. The pairing table includes the empty set. |
| T16.E | The point at 8.2 is on the correct side of the midpoint. The extra score explains the shift before the comparison with equal groups. |
| T17.E | The two arrays divide along different even dimensions. The staircase picture gives two sets of ten dots. |
| T18.E | The count by larger number and the check by sum agree. At 14s the instruction is to name the larger number first, but the list at 42s names the smaller number first. Use a consistent order in a future edit. |

The [three preview edits](../review/companion-previews-20261214.json) retain the original durations and all 6,782 frames. Both picture edits preserve the audio stream byte for byte. The pronunciation edit preserves the original picture stream. All three decoded completely and played to the end at normal speed with sound. A parallel browser pass reported two dropped display frames per film. Each preview also completed an individual replay with zero dropped frames. T05.E needed a second replay with the file loaded before the clock started. The edited passages were rechecked against the audio and timed frames. These previews have separate digests and have not replaced the live editions.

## Private viewing

The [editor](../postproduction/editor.py) is a local authoring program. Run it from a checkout with Python 3.10 or later. Keep the decision log, private file map and private index outside the site. The default queue covers 215 public editions.

```sh
python postproduction/editor.py --records ../film-decisions.jsonl
```

To include the 31 original and 152 historical editions, save the JSON array returned by the author-only [index query](../review/editor_index.sql) in a private location. Add `--private-index ../private-index.json` and `--local ../local-files.json`. The local map is a JSON object from film ID to absolute MP4 filename. Existing authorised production environments can read private review objects directly. Never put credentials in the page, command line, logs or repository. Missing or mismatched media cannot be accepted.

The [preview builder](../postproduction/companion_edits.py) takes an output directory and reads the three original MP4s in the media directory. The recorded preview hashes were made using FFmpeg 9.1 with libx264. To check the supplied previews, place the MP4s under their film IDs in a separate directory and add `--previews ../previews`. If a local encoder produces different bytes, verify that new edition independently.

The player checks the file hash and requires normal-speed playback, sound, advancing pictures, a visible window and an uninterrupted run from the beginning. The reviewer records the maths, pictures, captions and diction they observed. Revisions can be recorded without a complete pass. The private log retains the ID and hash, so a different export needs a fresh decision. Browser events cannot verify a person's attention. No playback event or private decision changes the course register, grants a release or changes an exam.
