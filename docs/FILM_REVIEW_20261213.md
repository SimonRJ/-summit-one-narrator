# Summit One film checks

## What the learner can watch

The [lesson library](../lesson-introduction-videos.html) and the [welcome film](../welcome.html) use the checked public editions. The [challenge notebook](../index.html?view=challenges) unlocks each original explanation after an attempt. Its signed video links are private. Historical solutions remain outside student access.

## Playback of the 246 films awaiting editorial review

The [public viewing list](../review/public-film-checks-20261213.csv) has one row for each of the 215 public films, including its player link, duration, SHA-256, stream measurements and chapter tests. The 31 protected originals are summarised below. All times in the list are seconds.

| Group | Movies played to the end | Decoded frames | Chapter buttons | Phone jumps |
|---|---:|---:|---:|---:|
| Lesson introductions | 186 | 815,472 | 1,487 | 2,974 |
| Companion films | 28 | 92,138 | 210 | 420 |
| Welcome | 1 | 7,816 | 18 | 36 |
| Protected originals | 31 | 41,109 | No chapter menu | — |
| Total | 246 | 956,535 | 1,715 | 3,430 |

The movies run for 8 hours, 51 minutes and 24 seconds in total. [Full decoding](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49112071887) checked motion, dark frames, silence and sound levels. The largest difference between the audio and video stream boundaries was 0.0333 seconds. A dark background on the welcome title card triggered the brightness check. The title is visible. Deliberate thinking time is included in the pause readings.

[Normal-speed playback](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49114946809) used independent browser players. Each had to reach the end at 1× without seeking, with an active audio signal, advancing pictures and the correct elapsed time. The initial run reported nine dropped browser frames across four introductions. A separate timestamp check found every frame present at the correct time in all four files. On replay, three ran without drops. S078 showed two drops on one replay and four on another, with all 4,512 encoded frames present. The [chapter check](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49121660888) loaded the Pages controls and tested each jump in portrait and landscape with the matched media bytes. These were simulated phone layouts. The [current public catalogue](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49128860806) and [lesson routes in both browser engines](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49128861015) passed after the release.

## Corrections checked after delivery

| Film | Change | Evidence |
|---|---|---|
| [S291](../watch-lesson-intro.html?slot=291) | Added a pause between vertex A and the sentence starting with nine. | [All 4,262 frames retained](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49122087150) and [new playback and chapter tests](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49128860994) |
| [S310](../watch-lesson-intro.html?slot=310) | Separated beat thirty from the count of four marks so it no longer sounds like thirty-four. | [All 4,272 frames retained](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49115827998) and [new playback](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49116478004) |
| Three protected originals | Separated a list from the preceding number in one recording and reduced peak levels in two more. All three retained the previous pictures and timing. | [Remaster checks](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49120204333) and [readback and unmuted replay](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49120834547) |

The [signed learner test](https://github.com/SimonRJ/-summit-one-narrator/actions/runs/49122267921) played all 42 original films with sound. The signed copies of the 31 newer originals matched their export hashes. A second account without an attempt could not access the solution. The test checked recorded responses, playback evidence and replay, then removed both temporary accounts.

## Editorial status

Screening combined the playback records with source comparisons, independent speech recognition, scene previews and listening to passages where numbers or operations could be unclear. The review register still requires a continuous editorial viewing of each film, comparing the explanation with its changing diagram and captions. Parallel automated playback does not meet that requirement. The 246 entries retain their previous editorial status. Physical iPhone and iPad checks remain separate.

See the [challenge release record](CHALLENGE_RELEASE_20261213.md) for historical production and the protected source restrictions.
