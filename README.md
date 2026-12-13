# Summit One

Summit One is a mathematics training web app for one gifted upper-primary learner working well above year level. It follows a single guided path of 372 sessions aimed at the Australian Mathematics Competition (AMC) Upper Primary paper, the Rossmoyne Senior High School specialist mathematics entrance test, and MAWA-style problem-solving investigations.

**Live site:** https://simonrj.github.io/-summit-one-narrator/

Summit One is an independent family project. It is not affiliated with or endorsed by the Australian Maths Trust, Rossmoyne Senior High School or MAWA. Lesson problems, mock papers and investigations labelled "original" were written for Summit One. Genuine AMC past papers are kept in a separate, frozen examination centre (see [docs/AUTHENTIC_AMC_FREEZE.md](docs/AUTHENTIC_AMC_FREEZE.md)).

## What the app does

| Area | What the learner gets | Status |
|---|---|---|
| Lessons | 283 teaching sessions on 52 techniques. All follow Read → Watch → Practise. The [first 55 lessons](docs/READ_WATCH_PRACTISE.md) and [remaining 228 lessons](docs/LATER_LESSONS.md) offer 1,132 newly authored problems and 454 selected earlier challenges. | Deployed |
| Investigations | 53 visits to 20 MAWA-style investigation themes. | Deployed |
| Original AMC practice | 30 Part A sets of 20 questions for speed and accuracy, and 30 Part B sets of 10 questions for deeper problem solving. | [Open the exam centre](tests.html?section=speed) · [Production verification of all 900 questions](docs/AMC_SETS_20_ONWARDS_VERIFICATION.md) |
| Rossmoyne practice | Original Rossmoyne-style papers over 23 problem families. | 9 original practice papers and the school sample, 230 questions in total |
| Authentic AMC centre | 19 genuine Upper Primary papers, 2007–2025, one attempt each. | Deployed and frozen |
| Lesson films | Each of the 283 lessons has its own film, chapters and transcript. Search by session number, topic or film title. The notebook replays the same edition without changing the recorded result. | [Browse the lesson films](lesson-introduction-videos.html) · [See which films have passed final review](lesson-video-review-list.html) |
| Teaching videos | 72 companion lessons, each with a searchable watch page, chapter guide and printable transcript. [Watch in teaching order](teaching-videos.html). | All 72 available · [editorial review register](docs/teaching-video-review-register-20261116.csv) |
| Worked solutions | Submitting a lesson answer unlocks its worked solution. [Extra challenges](index.html?view=challenges) includes all 42 original films. The other 152 historical sources are [tracked separately](docs/CHALLENGE_RELEASE_20261213.md). Worked solutions are available after an attempt even when there is no film. | [Course review progress](review/course-progress.html) |
| Optional advanced maths | "Where this maths can lead" pages for the 52 techniques; not assessed. | Deployed |

[Course review progress](review/course-progress.html) uses the current release registers. Earlier inventory counts are dated in [the project history](docs/CURRENT_STATUS.md).

## How it is built

- **Front end:** plain HTML, CSS and JavaScript modules served by GitHub Pages from the `main` branch. No build step. Entry points are `index.html` (course), `login.html`, `welcome.html`, `coverage.html` and `tests.html`.
- **Typography:** Source Sans 3 for interface text, Source Serif 4 for selected headings, KaTeX for mathematics. These are settled; do not change them.
- **Back end:** one Supabase project (Postgres, Auth, Storage, Edge Functions). The browser holds only the publishable key in `supabase-client.js`.
- **Lesson answers and worked solutions** are served to the app by Supabase Edge Functions. `submit-problem-attempt` grades and records the answer, and `get-problem-solution` releases the worked solution after an attempt. The full-bank solution source is private. Earlier public authoring scripts contain examples and historical answer keys.
- **Offline shell:** `sw.js` caches static assets under a versioned cache name. Bump the cache name and the `?v=` query strings when shipping front-end changes.
- **Media:** finished public videos sit in `media/`; protected solution videos belong in private Supabase Storage.

```
Browser (GitHub Pages, static JS)
   |  publishable key + learner session
   v
Supabase Auth ── Postgres (RLS) ── Edge Functions (service role, server-side only)
                    |                     |
        progress, attempts,        grading, solution release,
        exam sittings              exam grading
```

More detail: [docs/PLATFORM_ARCHITECTURE.md](docs/PLATFORM_ARCHITECTURE.md).

## Where content lives

| Content | Source of truth | Reaches the learner via |
|---|---|---|
| Course map, techniques, investigations | `data/*.json` (public, answer-free) | fetched by `app-main.js` |
| Read → Watch → Practise through S068 | `data/read-watch-practise.json`, [rebuild notes](docs/READ_WATCH_PRACTISE.md) and private authoring archive | public openings, hints and prompts; protected grading and worked solutions |
| Read → Watch → Practise from S069 | `data/read-watch-practise-later.json`, [film assignments and rebuilding](docs/LATER_LESSONS.md), and private authoring source | 228 student readings, assigned films and protected practice |
| 566 original lesson-bank problems | `tools/content/build_original_lessons.py`, the public authoring prompts and diagrams, and the private solution source described in [the continuation](docs/CHATGPT_CONTINUATION.md) | rows in `content_problems`, released through Edge Functions |
| Original mock papers | `tools/papers/*.py` | rows in `exam_catalog` and `exam_questions` |
| Authentic AMC papers | database only; frozen | exam centre |
| Teaching-video scripts | `production/scripts/src/*.txt` | built to `production/scripts/*.json` and recorded in the 72-film companion catalogue |

The generator and the database must agree. Changing one without the other lets a later rebuild silently restore old content.

## Local development

```bash
git clone https://github.com/SimonRJ/-summit-one-narrator
cd -summit-one-narrator
python -m http.server 8765        # then open http://localhost:8765/
```

The sign-in client is served with the site. The module in `vendor/supabase-2.78.0.mjs` bundles the public `createClient` export from `@supabase/supabase-js@2.78.0` with esbuild 0.25.12 (`--bundle --platform=browser --format=esm --target=es2020 --minify --legal-comments=eof`). Its licences are in the same directory.

Requirements: Python 3.12, Node 22 or later. Browser tests additionally need `pip install playwright==1.58.0` and Google Chrome.

Server-side configuration (set in Supabase and GitHub secrets, never committed): `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`.

## Tests

```bash
node tools/check_learning.mjs                     # course mapping, original-only lesson selection
node tools/check_fixed_lesson.mjs                 # lesson screens and protected data
node tools/check_split_training.mjs               # AMC Part A / Part B structure
python tools/content/check_original_lessons.py    # recomputes every generator family
python tools/content/check_curated_batch2.py      # recomputes 60 reauthored problems one by one
python tools/content/check_curated_spatial.py      # enumerates 30 spatial answers and checks the diagram manifest
python tools/content/check_curated_data.py         # recomputes 12 chart and table problems
python tools/content/audit_all_lessons.py         # structure, wording and repetition audit of all 566
python tools/content/check_reviewed_lessons.py    # per-problem calculations and the diagram manifest
python tools/papers/build_all.py /tmp/summit-papers && python tools/papers/audit_generated_papers.py /tmp/summit-papers
python tools/video/build_scripts.py --check       # validates the 70 video scripts
```

This command builds archived practice-paper fixtures. To rebuild the current Rossmoyne papers, add `--rossmoyne-review /private/path/review.json` to the build command. Export the four current rows from the private `exam_questions` table as a JSON array containing `exam_id`, `question_number`, `stem` and `explanation`. The affected items are Q11 of practice 05, Q21 of practice 08, and Q11 and Q21 of practice 09. The build applies the student's current wording and worked solutions while preserving the original answer keys and marks.

See [current status](docs/CURRENT_STATUS.md#verification-commands) for check coverage and the private-source commands.

## Deployment

Merging to `main` publishes the site through GitHub Pages. GitHub Actions run `Teaching behavior checks` and `Release QA` on pull requests to `main`. Database content is updated separately, with guarded SQL (see the audit register for the procedure used). Verify a release by loading the live site and by running `tools/check_amc_freeze.sql` to confirm the authentic AMC fingerprint is unchanged.

## Rules for contributors

1. Never modify the authentic AMC subsystem: its questions, images, answer keys, timers, interface or stored sittings.
2. Keep live answer exports, full worked-solution sources and credentials in the private workspace.
3. Never change a problem that a learner has already attempted. Add a new version instead.
4. Change original content in the generator and the database together, and add an independent check for every new answer.
5. State status precisely: implemented, tested, deployed, partially complete, planned or blocked.

## Documentation

Start at [docs/README.md](docs/README.md), which lists every document and marks which are current and which are historical checkpoints.
