# Learning studio · handoff

## Shared comparisons on phones · 29 December 2026 UTC

See [P20261229-03](../corrections/2026-12-29-paper-visibility/README.md) for the link regression on the first public build and the correction. For each new release, test both `?rows=3-4#research` and bare `#research` at phone width. Only valid pairs should land on the plot. Keep the focus and delayed-diagram check. Test the formula at 390 px and narrow its body without changing the dialog header. See the [deployment checks](../../docs/DEPLOY.md#check-the-published-paper-edition) for the public version.

## Three illustrated steps and paired runs · 29 December 2026 UTC

Start with [the latest checks](paper-reviews/steps.md) and [P20261229-02](../corrections/2026-12-29-paper-frames/README.md). The previous checkout was `d8a256f35`. Locate the exact source revision with `git log -1 --format=%H -- editorial/corrections/2026-12-29-paper-frames/record.json`. The two workbooks share 888 pages per language. The 667-page build below is historical.

Keep the cited editions, earlier records and source excerpts intact. Use the [delivery checks](../../docs/DEPLOY.md#check-the-published-paper-edition) for the published revision. Independent readers should still check the pedagogical models, Chinese wording and the distinction between measured and illustrative results, including the two manually read PDFs. Rebuild books and notebooks together when a drawing changes. Never replace the audit with unexamined hashes.

## Reader and print checks · 29 December 2026 UTC

The optional [illustrated workbooks](../../docs/DEVELOPMENT.md#illustrated-workbooks) share their 32 paths, calculations and citations with the web reader. Use the build and validation steps there if you change the lessons. Preserve prior exports, verify bilingual page order and recheck crowded answer labels, then record new hashes with the actual review. Test opening an equation on a wide screen, narrowing it to 390 px and dismissing it by pointer and keyboard. See the [browser and print results](paper-reviews/accessibility.md#follow-up-checks).

## Source checks and chart exercises · 29 December 2026 UTC

The 148 reported charts now have bilingual questions and row selectors in addition to the 52 derived tables. See [source evidence](paper-reviews/source-pages.md), [the audit](paper-reviews/accessibility.md) and [the correction record](../corrections/2026-12-29-paper-pages/README.md). The new offline ZIP supersedes the earlier portable edition. Use `git log -1 --format=%H -- editorial/corrections/2026-12-29-paper-pages/record.json` to locate the checkpoint following `9658f5748`.

Next review the matched columns and any changes to editions before updating [chart cells](paper-reviews/chart-cells.json). Run `npm run test:paper-practice`, then `python3 scripts/check-paper-cells.py` if the reviewed source cache is present. In particular, keep the six-task accuracy column separate from WinoGrande and keep human and model samples separate in TruthfulQA. Use `node --import tsx scripts/check-paper-language.mjs --reviewed` to compare the [187 annotated pairs](paper-reviews/numeric-pairs.json) when English and Chinese numbers look different. Retain the earlier extractions and reviews. Do not regenerate current paper files from previous job output. An independent human review and public deployment are separate tasks.

## Research pages · 29 December 2026 UTC

All 200 papers have bilingual analyses, illustration controls, prediction pairs, worked path questions, letter keys, evidence judgments and illustrated notebooks. Start with [the verification record](paper-reviews/predictions.md), [per-paper practice data](paper-reviews/practice.json) and the local [verification commands](../../docs/DEVELOPMENT.md). Each reported chart also has a [PDF page record](paper-reviews/chart-pages.json). Teaching comparisons have per-row derivations and editable Python. Recheck both the arithmetic and context when changing rows. Keep the 179 scoped source checks distinct from the first 21. Human review of scientific accuracy and translation remains open. In particular, verify the scope of claims against the exact edition, the denominator in each comparison and the relationship between the toy example and the paper. Keep the private release separate from any public deployment decision.

## Research pages · 27 December 2026 UTC

200 of the 200 papers have paired long guides. All 179 new pairs have been written, illustrated and paired with Python. The 200 guides now have line-by-line mathematics. Run `npm run test:paper-python` and `npm run test:paper-pictures` when a lesson changes. Verified the static build, all 400 localized routes and every dial setting in Chromium or numerical tests. The tested application revision is `2d1e19a03`. Read [the final checks](paper-reviews/extended.md#verification-of-the-static-edition) before changing it. The next editorial step is independent specialist review. The private archive branch is `editorial/papers-complete`. No production deployment was made for this batch. Keep the original 21 experiments, new three-step controls, source locations, comparison assumptions, companion links and both questions in sync. The [record](paper-reviews/extended.md) and [manifest](paper-reviews/manifest.json) distinguish this pass from the earlier short guides. Regenerate the coverage report after validation.


## First input · 27 December 2026 UTC

Test the first choice on a cold page. Try the gradient table, attention calculation and lesson editor while delaying the component script. Scroll to a quiz below the fold, then narrow and widen the page. See [the failure and fix](RESEARCH.md#controls-on-a-slow-device) and [how to repeat the checks](../../docs/DEVELOPMENT.md#slow-connections-and-first-input). Keep the separate content and paper review queues open.

## Show the selected calculation · 27 December 2026 UTC

A guide on a lesson keeps the worked example fixed while the adjacent controls let the reader test a different input. Open the lower calculation and check it at both ends of the control. The English and Chinese READMEs include direct examples and screenshots. See [what the checks cover](RESEARCH.md#the-worked-example-and-the-learners-inputs). When a setting changes, review its equation, trace, chart, readout and screen-reader alternative together. Rerun the numerical, browser and small-screen checks from [the development guide](../../docs/DEVELOPMENT.md#本页导读). The two deliberate Python errors are specified in the checker.

## Formula reading · 27 December 2026 UTC

Start with the [notation record](RESEARCH.md#notation-and-geometry). Next time a display or calculation changes, compare the glyph, definition, caption, unit and two worked cases. Run the [development checks](../../docs/DEVELOPMENT.md#符号与算例), then try the article and the same expression in the guide. On a phone, include the longest local formula and check sideways access. The separate article and paper queues retain their original counts. The checksum ledger records this interface pass. The earlier technical review dates describe the original articles.

## Sitewide reading guides · 27 December 2026 UTC

See [Reading a page in context](RESEARCH.md#reading-a-page-in-context) and [development checks](../../docs/DEVELOPMENT.md). Press `?` on a reading page. Use the Guide on a lesson to vary an input without changing the learner’s exercise, or jump from a technical passage to the equation in the article. The 24 labs are listed under the explainer gallery. Both old directory addresses remain redirects. Read receipts, formal quizzes and completed projects retain their separate meanings.

Start future editorial review with the article prompts for each volume. Test them with a reader who has not seen the material. Check displayed terms, ambiguous English or Chinese, code and the actual source location together. Verify reference links against the specific edition before adding page numbers. The [alternate copies](reading-copies.json) are point-in-time checks. Two locators in the extra AlphaFold copy have no confirmed page. Avoid copying offsets between versions. Retain the 179 outstanding detailed paper studies as a separate queue until independently checked.


## Follow a query · 27 December 2026 UTC

Start with [the calculation and source record](RESEARCH.md#following-a-query-in-both-directions) and [the content report](../../docs/coverage.json). Run the checks in [Development](../../docs/DEVELOPMENT.md#从图到数值). Keep the author-written guide, the teaching curve and the research comparison distinct. To add a curve, define its scalar response, two reachable inputs, a falsifiable question in both languages and a numerical oracle. Verify the units and note whether the chart shows a slope, a count or a probability.

Next editorial work includes independent review of the new worked examples, assistive-technology checks, and 179 further source-checked extended guides if the full-edition target is retained. The 200 short guides and their bilingual source links already exist. Older release notes below refer to their respective commits.

## Reader verification · 2026-12-27 UTC

The [reader record](RESEARCH.md#reading-controls-and-accessible-calculations) covers the accessibility follow-up. The earlier [browser-delivery manifest](browser-delivery.sha256) belongs to commit `ac8168d99`. Use [the newer manifest](reader-access.sha256) for the eight changed implementation and test files. The production configuration now includes six additional checks. Run these on the local build first. Match the public commit and deployment before treating any online result as evidence for this revision. Screen-reader navigation, touch devices and the incomplete automated checks still need independent review.

## Release verification · 2026-12-26 UTC

Start with [the regression record](RESEARCH.md#browser-execution-and-math-accessibility) and [the checks](../../docs/DEVELOPMENT.md). The production run for `449151769` succeeded on Cloudflare. GitHub's site and Prolog checks passed. The browser matrix timed out and macOS could not acquire a hosted runner after a retry. The repair must be matched to its own commit, build and test logs. Do not count an old green check against a later tree.

After publishing a revision, compare the full hash on main to the Workers build. Run `npm run test:production` with the matching checkout. Confirm that /en/wiki/dataframes/ and /zh/wiki/dataframes/ load five same-origin wheels from a clean profile. Test both notebook downloads, the keyboard path in the equation index and practice playback after scrolling on a short screen. A nonzero test result needs investigation even if the home page is up.

When the interpreter changes, recheck the six desktop listings, starting with the integer conversions. SentencePiece training needs an isolated process for a fresh portability probe. A prior attempt to start a native thread aborted the WebAssembly process. Keep the desktop handoff until a real run succeeds in the target browser.

## Trace ten guesses from the browser to NumPy · 2026-12-26 UTC

Open /en/explainers/train-gpt/?step=train#jupyter or the corresponding Chinese route. Rebuild the portable lesson with npm run build:tiny-lesson. Personal notebooks contain local sentences. Keep the 178 existing lesson drafts separate. The 179 remaining full paper reviews are still outstanding. A newer private push still requires explicit confirmation of the archive destination.


## Follow a formula through the knowledge map · 2026-12-26 UTC

Test /en/graph/?topic=transformer and /zh/graph/?topic=softmax. The earlier production snapshot passed 619 browser tests. Recheck the current build, especially bilingual math anchors and topic search.


## Read, share or copy a numbered equation · 2026-12-26 UTC

Try /en/wiki/softmax/#equation-3 or /zh/wiki/transformer/#equation-1. The compiled article links and the paired TeX comparison require the next built-site run. Map previews should use those same lines.


## Start a course with a worked example · 2026-12-26 UTC

Try /en/courses/#course-stanford-cs336 or /zh/courses/?subject=robotics. Both directories are tested. Continue the formula controls into the article reader.


## Find the event and read its evidence · 2026-12-26 UTC

300 records per language. Three new regression tests and three existing history groups passed. Continue through the university course links.


## Substitute the selected measurement · 2026-12-26 UTC

Try /en/labs/attention/?b=1&pick=0#experiment-math, change the key, then switch languages. All 24 labs have an equation inspector. npm run test:worked-math -- labs.


## Open a gallery frame and check the sum · 2026-12-26 UTC

For /en/explainers/?demo=backpropagation&frame=4 expand How do these numbers work? and move to the last step. Raw TeX changes with the highlighted result. Run npm run test:worked-math -- gallery.


## Trace one place in a paper experiment · 2026-12-26 UTC

At /en/papers/flashattention/#try select the last tile. The result for positions 1 through 8 agrees with a dense read. Choose a masked word at /zh/papers/attention-all-you-need/#try then switch mode. Test all 21 with npm run test:worked-math -- papers. The previous static build at 4817ffa76 passed 450 tests, studio checks, build, index and 2,650-page link scan.


## Check a project result by hand · 2026-12-26 UTC

All twelve projects now expose worked equations. Try /en/projects/model-service/ with the last sample or /zh/projects/reproduction/ with the second slider. npm run test:worked-math -- projects now includes the project and keeps the separate retrieval explainer.


## A point, a logit and a pixel · 2026-12-26 UTC

Open /en/explainers/generate/?model=vae&mix=75&pixel=35#pixels or the same zh route. The position is one-based, row-major. Move the cursor, then compare the stationary mean and KL. Run npm run test:worked-math -- generate.


## Read a search score · 2026-12-26 UTC

The score of a matched word, normalized coordinate or rank is visible and copyable, as are map costs and game-tree calculations. Passed 25 targeted unit tests, nine Chrome interactions and the worked-equation checks on search and retrieval.


## One dot, one move and one pull · 2026-12-26 UTC

The bilingual classifier and RL walkthroughs use live math, including selectable projection points and historical bandit updates. Passed 30 unit tests, 8 local browser cases and 110 layouts of 90 worked pairs. No new publication claims.


## When a prediction changes · 2026-12-26 UTC

Six optimizer updates, four surfaces, the regularized curve, conditional probability, a garden network and the weather example use the current numeric state. Passed 28 unit tests, 10 local browser interactions and 120 sampled layouts. The older full static build remains under test.


## Gates, pixels and the operations between them · 2026-12-26 UTC

Memory and convolution now expose 13 interactive calculation states in both languages, including gate links, current activations, an expandable trace and custom filter arithmetic. Ten targeted unit tests and nine development-browser tests passed. The worked math scan covered 170 equation pairs in 130 layouts. The full run on 995b007b8 is in progress.


## From one orange line to a five-day score · 2026-12-26 UTC

Live, labeled TeX for 32 prompts and four phases of every study step. Trace a selected day on the first diagram and compare against the mean. The strict grid, reader and trace suite passed 12 unit tests, 7 development browser tests, and 894 layout checks on 210 equation pairs. Static baseline 995b007b8 passed 2,650 pages, 8,976 display equations, 90 reader pages, worked-math, and review scans. Its full browser run is still in progress. Rebuild after the next changes.


## Compute the examples on question and path pages · 2026-12-26 UTC

Inline prompts and live equations on the 72 quantitative quizzes and nine quantitative path stops. The projection, gradient and QKV example states use the same variables as their diagrams. 421 unit tests and the 94-page formula and label sweep passed. Next verify the latest static output and complete the explainer equations.


## Retain the first key in a practice example · 2026-12-26 UTC

Removed a focus race and an overwide paper backdrop. Explicitly visited lazy plots in the phone test. Targeted browser checks passed. Run the static suite from the new build once the previous run ends.


## Inspect gradients on both sides of the activation · 2026-12-26 UTC

Added formula sources to all seven stages. The selected output, neuron, bias and weight use the same trace. Eight step sizes compare forward and central differences. Corrected sigmoid tails in the interactive model. The older static run found two more areas to check, paper navigation and practice keyboard focus.


## Change a query and follow one attention row · 2026-12-26 UTC

The seven-line route from the score to the value now uses copyable KaTeX in the full model. Open the query experiment to compare original and edited shares with the same keys. Checked 1,728 coordinates, 60 edits, narrow widths and bilingual state. Next tackle the two gradients on either side of a nonlinearity.


## Read an actual cached key and value · 2026-12-26 UTC

Tested all five views, including a full prefix comparison, a copy-on-write trace and a scalar rounding trace. The first full browser rerun caught an article superscript issue. The targeted preview tests now pass. Next trace the same arithmetic through the full Transformer and backpropagation views.


## Inspect a word’s contribution to the optimizer · 2026-12-26 UTC

Seven trainer steps now use copyable live equations. Select a training pair in Tokens or Loss and inspect that exact term in Backprop. Held-out lines never receive training credit. See RESEARCH.md for 414 unit tests, 27 browser cases and 70 layouts. Next extend notation to caching and the pretrained model.


## Check live equations against final styles · 2026-12-26 UTC

Corrected the ReLU sliders and sigmoid label styles after inspecting the static build. Added a regression check for style collisions and slider bounds. Review details in RESEARCH.md. The full static rerun will include the lab notation changes.


## Run the arithmetic behind a line of code · 2026-12-26 UTC

All 45 lessons have now had a bilingual notation and teaching pass. The new NumPy grid can be opened at /en/learn/numpy/?view=broadcast#arrays. All 125 differences and ten averages agree with the reference for the five-day example. See the research log for evidence. Next run the site-wide QA and extend the same conventions to the standalone model labs.


## Read a Transformer one token at a time · 2026-12-26 UTC

Completed the 12 bilingual language lessons’ mathematical pass. The sentence scorer in lesson 42 uses the saved network to measure every target and gradient. A fresh check recovered a matching article snapshot, rebuilt the tokenizer and measured the exported network on the original 2,560 validation windows. Read MODEL-CHECK.md for the split and limitations. 413 unit tests and 28 browser scenarios passed. Next finish the programming lessons and verify the whole course.


## Compute each derivative and check the training loss · 2026-12-26 UTC

Lessons 27–33 now connect notation to the diagrams and Python in both languages. The interactive training network uses a different loss and data from the Python XOR loop. Both are now explicit, and every reported count was checked. Astro checked 629 files with zero diagnostics. The preview content and prose checks passed. See the research log for the numerical, browser and code checks. Next follow tokens through a Transformer.


## Read a worked equation, then vary the numbers · 2026-12-26 UTC

Added bilingual worked derivations in the introduction and lessons 11–26. Copy the original LaTeX with the TeX control. The first lesson has a finer step and chain-rule comparisons retain the chosen point across languages. See RESEARCH.md for corrections and checks including 34 pages, 170 layouts and 24 browser tests. Next carry these conventions through backpropagation and language modeling.


## Try all twelve projects and trace the Python · 2026-12-26 UTC

Each project now has an interactive example, a bilingual experiment, a step-aware Python workspace, same-tab drafts, separate free response cells and an offline download with an output checker. The reproduction adds a measured Double Q comparison. See project-checks.md for 24 packaged runs, 192 Chrome runs and traces, the numerical and layout checks and the two full replications. No new article counts. Next give lesson equations proper typesetting, starting with the chain rule.


## Work through both checks in every lesson · 2026-12-26 UTC

All 90 course questions and four additional trainer and cache checks have adjustable bilingual examples, ten drawing forms and an ungraded inline mode. Practice can target a single question, lesson or module, due work and first misses. Explanations, input values, keyboard focus and progress remain separate. Revised 17 lesson pairs. Verified 616 files through Astro, 376 unit tests, 270 Python cells, 176 practice programs, the studio calculations, nine Chrome cases, 94 pages at five widths and 1,924 drawing states. The preview gate and prose scan passed. Self-review only. No new publication counts. Next connect the twelve project programs with visual experiments.


## A shared lesson order and a searchable personal study desk · 2026-12-26 UTC

My learning now links failed checks, programs and repairs directly to the activity. The practice queue opens due questions, saved notes stay searchable across language changes, and the last import or removal can be undone unless the record changes. Verified Astro check (607 files), 25 local unit tests, the 13-test path, dashboard and lesson run plus related reader, notebook and import scenarios. Measured 138 expanded and narrow layouts. No new content totals. Next improve individual study questions and project work.


## Read, predict and test at all 12 stops · 2026-12-26 UTC

Kept the four paths, all 49 positions (40 distinct articles), and their fragment links. Each stop now has a reading aim, diagram, three choices, separate feedback for each, a fixed question with a second adjustable case, reading task and related experiment or source. Four project goals. Scores live under optional pathChecks in version 1, separate from reading and course results. Checked 604 files, 19 unit tests, six Chrome tests plus 336 marked-read layouts and 96 chart views. Mobile, keyboard, locale and unavailable storage exercised. Remaining work includes the personal dashboard and projects. No additional articles or independent human review.


## An index with worked examples and a playable reader · 2026-12-26 UTC

Open `/en/catalogue/?volume=llm&peek=transformer&step=3` or search `反向传播` in English. Switch languages or follow the preview into the reader. Nine illustrated shortcuts, volume, kind, level, saved, read, unread and Python filters are live. Exact topic names take precedence in the preview. The original index stays available with scripts disabled. See `atlas.sha256`. Next, guide readers through the four routes.


## A number you can follow through the visual library · 2026-12-26 UTC

Use `/en/visuals/?scene=backpropagation-1&step=3&try=-0.5,3`, then open the article or change language. The attention intervention, first and secondary diagrams, transcript rows, retry and reduced motion have browser coverage. `npm run test:diagrams` checks all saved frames. The two bespoke illustrations also have separate integration tests. The package script and player changes are in `library.sha256`. Next, carry a real preview and saved state into the topic index.


## Twenty-four small experiments with live Python · 2026-12-26 UTC

Try `/en/labs/attention/?a=1&b=1&stage=3&pick=2`, `/zh/labs/causal/?a=0.1&b=4` and `/en/labs/search/`. Each experiment has a numerical animation, a four-stage walkthrough, two trials, reversible comparisons, a prediction, KaTeX and independently editable Python. See `experiments.sha256`. 49 unit tests, 12 browser scenarios, 1,152 layout checks, 579-file Astro diagnostics and 1,858 Python runs passed. Next inspect the library and the shared player on article and paper pages.


## A working link while the model loads · 2026-12-26 UTC

The first 2,650-page pass after the optimizer revision caught two missing static fragments. The formula now exists without the model. Both raw responses, failed-weight rendering and four interactive regression cases passed on preview. Rebuild and rescan before packaging. See `formula-link.sha256`.


## Move six optimizers over a shared loss surface · 2026-12-26 UTC

Try `/en/explainers/optimizers/?land=saddle&start=zero` or switch to the top view and choose a start. Follow one method, replay its update, and compare the regularized fit on data and the hidden function. Eleven unit tests, four browser cases, 96 responsive states and the first type check passed. See `optimizers.sha256`. Next, give each of the 24 smaller experiments a teaching diagram, a prediction and a worked example.


## The clues behind a probability · 2026-12-26 UTC

Try `/en/explainers/chance/?week=split` for a week whose most likely sequence differs from the modal weather on each day. The population has a separate three-stage replay, the network its own single-clue comparison and sampling check. Thirteen tests, four Chrome cases and 96 responsive combinations passed. Astro checked 559 files before final copy and chart scaling. See `chance.sha256`. Next, compare the six optimizers on the same surface.


## Does the passage support the answer? · 2026-12-26 UTC

At `/en/explainers/retrieval/?example=2&method=both`, mute a term, test the ranking and exclude a source. Inspect the exact prompt or use the simulated agent. Twelve unit tests, three Chrome scenarios, 96 width and content combinations and 555-file Astro diagnostics passed. See `retrieval.sha256`. Next, track uncertainty through observations.


## A track through noise, adversarial training and a learned shape map · 2026-12-26 UTC

Try `/en/explainers/generate/?sampler=ddpm&t=1`. Reconstruct the last step or follow a GAN input. In the VAE, interpolate between codes and reveal pixel differences. Fourteen unit tests, three browser scenarios, 96 viewport states and type checks for 551 files passed. See `generation.sha256`. Next, compare word and vector evidence for retrieval.


## Plan and learn on the same slippery floor · 2026-12-26 UTC

Open `/en/explainers/rewards/`, inspect an outcome and replay a sweep. Compare two update rules on a single transition, then run repeated trials and inspect historical arm probabilities. Thirteen unit tests, three browser checks and 96 viewport states passed. Astro checked 547 files. See `rewards.sha256`. Next, trace the diffusion, GAN and VAE examples.


## Read the frontier, then predict the next square · 2026-12-26 UTC

Try `/en/explainers/search/?map=maze&plan=astar&step=30`. Predict, edit the map, switch to mud, or hide the outcome hints and play a game. Review a single UCT simulation. Eleven unit checks, three Chrome scenarios, 96 responsive states and Astro diagnostics on 542 files passed. See `search.sha256`. Next, show how expected returns differ from individual samples.


## Which model missed this dot? · 2026-12-26 UTC

At `/en/explainers/classic/?layout=ring&method=tree` select an error, switch models, and check the new sample. Compare k-means inertia or scrub the PCA reconstruction. Fourteen targeted unit and four browser checks passed, along with 96 responsive states and Astro diagnostics for 537 files. See `classic.sha256`. Continue with frontier order and game play. No new topic count.


## Recurrent networks · 2026-12-26 UTC

The moving timeline, unit breakdown, forward sensitivity, independent derivative estimate and one-step gate overrides now run in English and Chinese. Passed a 533-file Astro check, 288 unit tests and four local Chrome cases. The 72 responsive sweeps cover the three networks. Next, give the four classifiers linked decision regions on identical data. Publication counts stay unchanged.


## Vision workbench · 2026-12-26 UTC

A real trained CNN now has five live stages, 28 inspectable feature and pooling maps, independent occlusion tests and a sliding-window control. The 527-file check, 285 unit tests, four Chrome cases and 120 bilingual responsive states passed. Next, work through the gated sequence models. No new article counts.


## Backpropagation microscope · 2026-12-26 UTC

The full lab now has a seven-frame signal diagram, all 25 parameters, a 60-dot comparison, one-sided and central checks, Python replication and reversible training. Checks passed on 522 files and 281 unit tests. All five studio programs, 24 responsive states and four targeted Chrome cases passed, including a live Python run. The full convolution workspace is next. The private remote still needs explicit destination approval.


## Inside a Transformer · 2026-12-26 UTC

The full head view, positional keyboard navigation, six snapshots, token sampling, the source ledger and the common focus mode are live. The Astro check covered 513 files. All 276 unit tests and the four studio verification scripts passed. The 34 targeted Chrome cases passed across the first and corrected runs, including a 16-case recheck. The final 264 bilingual width checks passed on all eleven older explainer routes. Next, trace the loss through the 25 parameters of the backpropagation lab. The current local tip still needs the explicitly approved private push and a fresh static build.


## Interactive explainer index · 2026-12-26 UTC

All 14 routes have a live preview, runnable Python and short worked commentary. The complete training handoff replays 0–24 cat updates in its own session, isolated from the main experiment. 508 files checked, 273 Vitest cases and 12 focused Chrome tests passed, plus 336 responsive checks. See the studio check for numerical parity. The full explainer workspaces and library still need a review together with the final static build.


## Chat, retrieval and verification · 2026-12-26 UTC

Seven placements in lessons 43–45 now have worked controls. All 270 lesson code cells ran. The Astro check covered 498 files, 264 Vitest cases passed, as did six local Chrome tests of the new features and 168 responsive checks. Rebuild the static site after updating the interactive explorer. These changes cover the course, without changing article publication totals.


## Trace a Transformer to its actual numerical output · 2026-12-26 UTC

[This revision](attention.sha256) includes [the provenance of the lesson corrections and the NumPy fixture](RESEARCH.md). Codex checked 495 files, 257 unit tests, all 270 Python lesson cells and the prose scan. The six focused Chrome scenarios passed, including the exact token handoff and the three-by-four worked view on a 320 px phone. Changed states in six lessons had no reported horizontal overflow in 120 preview samples. The final static suite follows later UI work. Guide and article counts are unchanged.


## From a switch to a training example · 2026-12-26 UTC

Five existing lessons now let readers change the inputs and inspect the calculated result. [Sources](networks.sha256) and [review](RESEARCH.md) are scoped to these changes. Codex checked 489 files, six calculation tests and all five new browser cases. The last replay assertion passed on rerun after comparing rendered text consistently. The original 45 lessons and publication counts are unchanged.


## Visual math and the sales experiment · 2026-12-26 UTC

[These 31 files](geometry.sha256) cover 18 existing activities across the first, math, learning and language-model modules. See [numerical checks](RESEARCH.md) and [the visual review](ART-DIRECTION.md). Codex checked 483 TypeScript and Astro files, 245 unit tests and the prose scanner. All 18 Chrome tests in `lessons.spec.ts` and `lesson-geometry.spec.ts` passed against the live preview, including both mobile course traversals. The final static build and all-site checks follow the lesson refinements. No article, lab or guide count changed.


## Exercise feedback · 2026-12-26 UTC

[Practice coach inputs](coach.sha256) and [D020](../../docs/governance/DECISIONS.md) cover 44 pairs of coding exercises, their starter and example sources, 88 bilingual hints and one transfer question per pair. The first lesson teaches without a code exercise. No editorial total changed. `npm run test:practice` ran all 176 sources with repository Python. Astro checked 473 files. The 13 focused Vitest tests and four checks against the development server passed. They cover changes to answers, separated example and draft, unavailable storage, Chinese NumPy output, reloading the draft and 132 layouts (one language per exercise, alternating between them, three widths). The first layout run exposed a decorative overflow in the guide illustration. Moving its edge inside the panel cleared the same check without changing the allowed width. Final production suite follows the remaining UI work.

## Study, debug and compare · 2026-12-26 UTC

[Source list](walkthroughs.sha256) and [local checks](RESEARCH.md) cover the 12 bilingual study diagrams, optional recording and debugger controls in Python cells, the eight updated Python activities and the shared playback controls. The 90 original course files and 2,000 encyclopedia articles stay intact. No new independent themes or R08 reviews.

Codex checked 466 TypeScript/Astro files, 230 Vitest tests, the prose scanner, the static build, both 751-item resource indexes and 8,654 display equations across 2,650 pages. All 29 scoped Chrome tests passed on the static site. The study suite checked 12 stages × two languages × three widths × four frames. The additional phone audit flagged 3 pixels of decoration on two Chinese activities. Insetting the shelf ends fixed both and a repeat of `npm run test:reader` passed on all 90 live lesson pages. Include this final CSS in the next build and repeat the static audit. Check the writing exercises and the shared controls in the next pass.

## Paper evidence · 2026-12-26 UTC

[Paper review records](paper-reviews/README.md) cover 21 analyses on the existing 200 guide URLs. R08 has 179 analyses outstanding. The [source corrections](paper-reviews/corrections.md) identify two differences between abstracts and result tables. New text and plots are AI self-checked and have no independent review. The other 179 short guides have not been through this deeper process. Prioritize more controlled comparisons across retrieval, optimization, causal inference and coding evaluation as time allows.

The scoped check passed for 455 files, 225 unit tests, 5 browser cases, 2,650 static pages and 8,654 display equations. Both locales of the 21 charts passed width and selector checks at 320, 375, 411, 545, 836, 1090 and 1536. The index and links passed. The final sticky header spacing change is part of the next full browser pass. Guidance and preview passed. As expected, the full release gate still rejects the unfinished edition. Verify the files for this milestone with [evidence.sha256](evidence.sha256) at its commit. The GitHub push still awaits the user’s approval of the exact private destination. No public release.

## Training and inference · 2026-12-26 UTC

Codex reviewed the [teaching changes](ART-DIRECTION.md) and the [inputs](instruments.sha256) at this commit. The interactive model can inspect every optimizer step in a run, including the top four predictions at a new prompt. The default 40-step batch reaches minimum held-out loss at step 20. Recorded weights are for display only. Rewinding recomputes moments from the original schedule. The optional example at step zero is independently computed at build time using the default corpus, seed 17 and learning rate 0.03. It disappears on the first update or when data or rate differ.

The example sentence analysis, masked attention denominator, gradient contributions, sampler, cache lookup and physical page history are original illustrations of the algorithms referenced in [RESEARCH.md](RESEARCH.md). The output-cell calculation sums the final-state component times probability minus target indicator over every prediction, divided by the batch target count. The direct formula and reverse pass match for every output cell across two corpora and three optimization states per corpus, including unequal sentence lengths. The example teaches failure on held-out combinations. Its validation set cannot serve as untouched test data. The cache memory formula omits dispatch and allocator overhead. Page replay caps at 120 operations.

The local check returned zero errors, warnings and hints. Passed 219 Vitest tests, the 727-setting Python check, 105 repair outcomes and NumPy comparison (5,835 values across four runs, maximum absolute difference 1.610e−15). Static build yielded 2,650 HTML pages. Pagefind, both index checks and all internal links and 8,612 display equations passed. Playwright ran the checkpoints, reader, studio, lessons and site suites with 51 passes. A separate 60-state browser scan covered five widths. The preceding reader milestone and these changes have local commits. The earlier studio milestone is the last confirmed remote commit. Do not infer later backup or CI from this note.

## Reader and course map · 2026-12-26 UTC

The [reader manifest](reader.sha256) identifies the 94 inputs to this pass. Verify a milestone against its own commit, identified with `git log -1 --format=%H -- editorial/learning-studio/reader.sha256`. The previous [studio manifest](studio.sha256) belongs to d38f0875d. Neither file is a list of current hashes after subsequent edits.

Codex compared the [concepts](ART-DIRECTION.md), checked both languages of the questions and prediction answers against the lesson code, and kept every existing MDX file. The technical review of an underlying article applies only to that article. The new prompts and graphics have automated checks and AI review. No new independent reviews or research-guide credits. The regenerated course has 45 lesson pairs. Bookmarks stay separate from completion. The new dark panels keep the original data, with a special live masking example for the Transformer.

`npm run check`, 215 Vitest tests, `validate:preview`, guidance tests, prose scan, static build and Pagefind passed. `test:studio-index` and the static checker covered 2,650 pages, 8,612 display equations and 1,203 diagrams. A first pass of the new targeted browser set had 75 passes and two problems. The course preview now loads immediately. The no-script navigation test uses the managed Playwright page instead of a second context. The rebuilt 13-test reader and phone set passed. A full 90-lesson phone scan passed at 320 px in English and 390 px in Chinese. The lesson toolbar icons were restored after its build started, which requires checking against the next complete build. Continue with checkpoint replay, cache sharing and paper evidence, then rerun the shared release checks.

2026-12-26 UTC. Worktree `AI-Wiki`, branch `codex/learning-studio`, based on `8eeec2d4a54983c186af4525920fd67731ec244b`. The starting point was checked against GitHub main and the second checkout. The archive remote contains the private backup. Only private branch backup is in scope. No deployment or change in visibility. Use `git log -1 --format=%H -- editorial/learning-studio/NEXT.md` to identify the revision of this record. The accompanying [SHA-256 manifest](studio.sha256) names the reviewed teaching and software inputs, independent of build timestamps. Check from the repository root with `shasum -a 256 -c editorial/learning-studio/studio.sha256`.

## Implemented

- Reused the 1,000 checked bilingual topics, 300 timeline events, 24 existing labs and 12 projects. The [regenerated report](../../docs/coverage.json) fixes stale per-volume and batch data. Old batch reports stay intact. No new MDX or credited independent topic. Existing article reviews do not extend to these new teaching aids.
- The 12-step practice path connects all 45 lessons, 32 adjustable examples, 8 coding tasks, 12 projects and 18 external video links. All 24 fields have a starter calculation. Each locale has 751 supplemental search entries in this revision. These include the existing 61 courses and 200 short paper guides. The 21 original guided calculations in the paper section do not alone satisfy R08.
- The new homepage, visual library and keyboard player link all 1,203 sequences over 1,000 topics in each language. 920 distinct topics link to Python. Three new full-page explainers cover training, inference and debugging. Both locales use the same computation with translated teaching text. Sources, reading limits and the attention correction are in [RESEARCH.md](RESEARCH.md).
- Version 1 progress files retain old fields. The optional map keys `notes`, `checkpoints` and `repairs` track separate evidence. A note is at most 4,000 UTF-16 units, the serialized notebook at most 640 KiB and the full export at most 1 MiB. The JSON contains readable text. An older client may drop newer fields when exporting again. Training checkpoints and code drafts live only in the current tab. No backend or login.
- Preserved the earlier checkout at `a7ad8f14c` on its existing branch. 178 untracked lesson drafts are untouched. Six conflicting unpublished animation files were separately stashed at `806163a7f39fd27786165da6b50a5b9a55bef6bc` and copied locally with the prior build in the ignored recovery directory. Verified 184 original hashes. Never overlay them on the newer RNN artwork. These local drafts and caches are outside the private Git push.

## Verified on the studio candidate

Codex AI self-check on macOS, Node 26.7.0, CPython 3.12.4, NumPy 1.26.4 and headless Chrome via Playwright. No independent human review.

- `npm run check` checked 400 files without diagnostics, `npm test` passed 208 tests, `npm run test:studio` compared 727 Python slider settings, 105 test-case outcomes and 5,835 NumPy model values across four runs. Maximum model difference was 1.610 × 10⁻¹⁵. The gradient tests separately checked finite differences. The downloadable default model trains for 40 full-batch steps. Train loss falls from 2.400623 to 0.381434. Held-out loss rises from 0.748339 at step 20 to 0.962581 at step 40.
- `npm run validate:preview`, `npm run test:projects`, `npm run lint:prose`, `npm run validate:guidance`, `npm run test:guidance`, draft checkpoint, alias, MDX and Pagefind checks passed. `python3 scripts/check-paper-guides.py editorial/papers/out/*.json` checked the 200 short guides with locally available text and the five existing scan exceptions. It found no structural or locator errors. No claim of full-paper review.
- `npm run build` succeeded. `python3 scripts/check-links.py` verified 2,650 pages and 8,612 display equations. `npm run test:studio-index` checked language parity, destinations and illustration assets. Initial browser checks found a delayed paper diagram and a mistaken link count in the new visual-library test. The first diagram now mounts before scrolling. The test counts articles. The rebuilt static site passed all 50 tests in `studio`, `site`, `lessons`, `explainers` and `search-pagination` at port 4325. Browser coverage included language changes, keyboard navigation, light/dark views, small screens, storage failure, note conflicts, working Python, gradient values, decoder equality, page sharing and formulas. The primary development preview uses port 4323. These local results do not describe GitHub Actions.

## Next

Expand the research layer selectively. Preserve the accessible short version. Each in-depth record needs original evidence, experiment conditions, comparison limits, later work and reasoned answers in both languages. Review the selected version of each paper before counting it. Follow [the companion template](../../docs/governance/templates/companions.md) and keep the full-edition gate separate. Real-world project replications, independent review and deployment remain separate work.
