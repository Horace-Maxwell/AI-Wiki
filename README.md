<a id="readme-top"></a>

<div align="center">

**English** · [简体中文](README.zh-CN.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="AI Wiki — a bilingual AI encyclopedia" src="docs/assets/banner-light.png" width="100%">
</picture>

### Learn AI from the idea to code you can run, in Chinese and English

[![Check](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/AI-Wiki/check.yml?branch=main&style=for-the-badge&label=check)](https://github.com/Horace-Maxwell/AI-Wiki/actions/workflows/check.yml)
[![License](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY--SA%204.0-blue?style=for-the-badge)](#license)
[![Languages](https://img.shields.io/badge/languages-中文%20%7C%20English-1d5cff?style=for-the-badge)](#what-you-get)
[![Topics](https://img.shields.io/badge/topics-1000%20%2F%201000-0f172a?style=for-the-badge)](docs/coverage.json)

[Read online](https://ai-wiki.horace-maxwell-dong.workers.dev) · [What you get](#what-you-get) · [Quick start](#quick-start) · [How it is checked](#how-every-article-is-checked) · [Roadmap](#roadmap) · [FAQ](#faq)

</div>

> **[Explore 200 papers](https://ai-wiki.horace-maxwell-dong.workers.dev/en/papers/)** in English and Chinese. [Download the offline library](https://ai-wiki.horace-maxwell-dong.workers.dev/examples/ai-wiki-papers.zip), extract the whole ZIP and open `index.html` or `zh.html`. The examples work offline. Following a link to a publisher requires a connection.

```sh
git clone https://github.com/Horace-Maxwell/AI-Wiki && cd AI-Wiki && npm ci && npm run build && npm run preview
```

<p align="center"><img alt="AI Wiki home page" src="docs/assets/home-en.png" width="100%"></p>

> **Verification status (public preview, 10 December 2026).** No human has reviewed these articles. All 2,000
> articles (1,000 topics) were researched and written by AI: topics 1–727 by OpenAI Codex in September 2026; the
> last 23 topics of batch 15, all of batches 16–19 and 8 topics of batch 20 by Claude subagents in December 2026; and the
> prose of the other 42 batch-20 topics by the Gemini app (Neon model) from facts and code prepared by Claude subagents.
> Codex checked its own 727 topics; each of the other 273 topics was checked by a separate Claude subagent that did not write it. The checks ran the programs,
> re-derived the math, re-read the cited source pages and compared the two languages; what each check covered is
> recorded per article in `src/data/reviews.json`. The step-by-step pictures, the guided projects and the
> 200 short paper guides were drafted mostly by Gemini and checked by Claude, also without human review.
> Codex wrote and checked the 179 additional in-depth analyses. The [paper records](editorial/learning-studio/paper-reviews/README.md) give the scope of each source check.
> Treat the site as a study aid and check the cited sources for anything that matters.

## Try the learning studio

Choose **Guide** in the header or press `?` outside a text field. Start with a question. The links below open the relevant part of the guide.

| Question | Try this |
| --- | --- |
| [Why do two different years appear in AI’s origin story?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/wiki/ai-origins/?walk=example) | Look for the date on the proposal and the summer it describes. Follow the source link to check your answer. |
| [Can a treatment help both groups while the combined result looks worse?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/labs/causal/?walk=example) | Compare the two runs. Which number changes sign when the group proportions change? |
| [How far does the error travel backward?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/learn/backprop/?walk=example&walkStep=3) | Lower the second weight from 4 to 3.5. Open **Calculate with this setting** and compare the new slopes with the worked example. |
| [What stops a Transformer from looking ahead?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/wiki/transformer/?walk=compare&frames=3.6) | Keep A still and step through B. Watch how much of the third word enters the first. |
| [Why does one key get 80.4% of the weight?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/learn/qkv/?walk=example&walkStep=2) | Change the second entry of key 2 from 2 to 1. Predict the split before you move the slider. Use **Read the symbols** to explore the equation. |

[![Two-key attention with a worked calculation and an adjustable bar chart](docs/assets/guide-en.png)](https://ai-wiki.horace-maxwell-dong.workers.dev/en/learn/qkv/?walk=example&walkStep=2)

Next, [change a value in the paper’s four-word example](https://ai-wiki.horace-maxwell-dong.workers.dev/en/papers/attention-all-you-need/#qkv). Keep the query and keys fixed. Do the weights move? Does the output move? Then [inspect a trained attention head](https://ai-wiki.horace-maxwell-dong.workers.dev/en/explainers/train-gpt/?step=attention) to see where the vectors come from.

Run `npm ci` and `npm run dev` from this checkout. Open `/en/study/python/` for a guided start or `/en/study/backprop/` to follow a gradient through a network. Change `/en/` to `/zh/` for Chinese.

- Follow 12 hands-on steps, with 32 adjustable examples across the 24 volumes, 18 optional video lessons and 8 Python debugging exercises.
- Train a 744-parameter word model on the default data in `/en/explainers/train-gpt/`. Replay the run with the [NumPy program](public/examples/tiny-gpt.py). Change the vocabulary and see the parameter count change.
- Compare cached decoding, GQA, paging, compression and DeepSeek-V4 layer counts at `/en/explainers/kv-cache/`.
- Open `/en/visuals/` for 1,203 step-by-step diagrams. Pick a paper in `/en/papers/` or try a reading path.
- [Can word four affect word two?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/papers/attention-all-you-need/#predict) Predict, then choose **Compare both runs**. Follow the fourth word’s weight, contribution and effect on the output. Try the same scores with the mask off.
- [What if two experts get equal votes?](https://ai-wiki.horace-maxwell-dong.workers.dev/en/papers/outrageously-large-neural-networks/#predict) Check the third step. The experts predict 6 and 2. Equal weights make their contributions 3 and 1. Select a step and use the arrow keys to move between steps. Escape returns to the question.
- To see how a comparison can reverse, open `/en/papers/causal-diagrams-empirical-research/?rows=2-1#research`. Without adjusting for task difficulty, reminders appear to hurt. Compare rows 3 and 4, open **How each row is calculated**, and try changing the mix in Python. In a reported chart such as Bagging, the links under the bars take you to the published numbers.
- Try `/en/papers/mamba/#compare-task`. Match the model sizes and read the last two accuracy columns separately. **Show these rows in chart** selects the larger pair. Open the answer to check the arithmetic. All 148 reported charts have [reading exercises](editorial/learning-studio/paper-reviews/source-pages.md). The 52 teaching charts let you inspect the calculations behind every row.
- Take all 200 guides with you. After `npm run build`, unzip `dist/examples/ai-wiki-papers.zip` and open `index.html` or `zh.html`. The reader runs without a network connection. Each paper also has an illustrated Jupyter notebook and a Python script in each language. The original papers remain external links.
- Prefer paper? [Build the illustrated workbooks](docs/DEVELOPMENT.md#illustrated-workbooks) in English and Simplified Chinese. Follow a reading path, work through the figures and use the page links to check your reasoning against the answers.

Notes and progress stay in the browser. Back up both from `/en/learning/`. An export contains your saved notes. Video links open YouTube only on request. See the [verification record](editorial/learning-studio/NEXT.md) for scope and limitations.

## What you get

AI Wiki is a static, bilingual encyclopedia of artificial intelligence, from the Dartmouth proposal and Bayes' rule
to transformers, diffusion, reinforcement learning and multi-agent systems. Each topic is one Chinese article and
one English article that match section by section, so you can read in either language and switch mid-page.

Most articles follow the same path: a concrete problem, the definitions and assumptions, the math with the key steps
shown, a small program you can run, its limits, four exercises with worked answers, and links to the research.

|                                       |                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Learn from zero**                   | A 45-lesson course for people who have never programmed, from a first line of Python to how LLMs work. Every lesson has a picture to operate and code that runs on the page, and any code can be watched line by line: what each line did, what every variable holds and what is on screen. All 45 lessons are online in English and Chinese.                                                                                                       |
| **14 interactive explainers**         | Type into a small Transformer, step a network through backpropagation, draw a shape for a convolutional network, place dots for four classical methods, race six optimizers downhill, build a maze for A*, let a robot learn from rewards, turn noise into data, train a GAN, search your own notes by meaning, or trace clues through a Bayesian network. All run live in the browser, and you can open the numbers to see how they were computed. |
| **1,000 topics, 2,000 articles**      | All 24 volumes complete; each article cites at least two sources it actually read.                                                                                                                                                                                                                                                                                                                                                                  |
| **923 Python examples**               | Run 917 in your browser. Download the other six with instructions for desktop Python.                                                                                                                                                                                                                                                                                                                                               |
| **24 browser labs**                   | Change a parameter, predict the result, then inspect the real computation.                                                                                                                                                                                                                                                                                                                                                                          |
| **Inside a Transformer**              | A small real model, trained on this site's own articles, runs in the page: type a sentence, open any attention score, switch heads off.                                                                                                                                                                                                                                                                                                             |
| **61 open courses**                   | Stanford, CMU, MIT and others, by subject and level, linked to their official pages.                                                                                                                                                                                                                                                                                                                                                                |
| **A moving picture in every article** | Each of the 1,000 topics has at least one picture that builds up step by step, with plain captions in both languages.                                                                                                                                                                                                                                                                                                                               |
| **200 papers explained** | Follow 32 reading paths or explore on your own. Each paper has a short guide, an analysis, a prediction to test, illustrated math, editable Python and questions with explanations. The [verification record](editorial/learning-studio/paper-reviews/predictions.md) distinguishes teaching examples from reported evidence. |
| **12 guided projects**                | Small steps that end in a working program: a spam filter, a search engine, a robot that finds the way out. The code runs in the page.                                                                                                                                                                                                                                                                                                               |
| **300 timeline records**              | Dated, sourced events, filterable by era and research direction.                                                                                                                                                                                                                                                                                                                                                                                    |
| **4 learning paths**                  | Ordered routes through prerequisites, from the basics to current methods.                                                                                                                                                                                                                                                                                                                                                                           |
| **Search in both languages**          | Titles, body text, bilingual terms, aliases and abbreviations, all offline.                                                                                                                                                                                                                                                                                                                                                                         |
| **Your progress stays local**         | Bookmarks, read marks and quiz results live in your browser; export and import JSON.                                                                                                                                                                                                                                                                                                                                                                |
| **No account, no tracking**           | A static site with no login, no analytics and no external requests from the layout.                                                                                                                                                                                                                                                                                                                                                                 |

<p align="center"><img alt="An article: Nash equilibrium" src="docs/assets/article-en.png" width="100%"></p>

<div align="right"><a href="#readme-top">⬆ back to top</a></div>

## Why this exists

Intuition-only explainers and original papers sit far apart. This project tries to connect them for one concept
at a time: what problem the idea solves, what it assumes, how to compute it by hand on a small
case, what the code prints, and where it breaks. It is bilingual because a lot of good teaching material exists
in only one of the two languages.

It is also an experiment in how far AI-written reference material can go when every claim must be traceable. The
rules the authors work under are in [`AGENTS.md`](AGENTS.md) and [`docs/governance/`](docs/governance/README.md).

## Quick start

Requires Node.js 26.7.0 (see `.node-version`) and npm. The site builds without a separate Python installation. On a fresh checkout, allow network access for npm packages and the locked Pyodide wheels. After the build, local reading, search and browser examples use the files in `dist/`. External references and videos need an internet connection.

```sh
npm ci
npm run build      # validate content, build the site and both search indexes
npm run preview    # serve dist/ at http://127.0.0.1:4321/en/
```

`npm run dev` serves a live preview while you edit. The full set of checks, including running every article's
Python example, is in [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md).

After deployment, check out the deployed commit, install Chromium with `npx playwright install chromium` and run `npm run test:production`. The tests open the [public site](https://ai-wiki.horace-maxwell-dong.workers.dev/en/) in fresh browser contexts. They cover both languages, formula layout, search, progress, downloads, experiments and the GPT trainer. Use `npm run test:e2e` to test a local build.

## How every article is checked

```mermaid
flowchart LR
  A[Read sources<br/>record pages read] --> B[Write zh + en<br/>same sections, math, code]
  B --> C[Run the example<br/>numbers come from output]
  C --> D[Second AI check<br/>rerun, re-derive, re-read sources]
  D --> E[Review record<br/>binds file SHA-256]
  E --> F[CI: structure, code,<br/>math tests, links, e2e]
```

- **Sources:** each article lists the exact pages, sections or lines its author read; claims beyond that are removed.
- **Bilingual parity:** the validator requires identical section anchors, code blocks, display equations and
  citations in both languages.
- **Review records:** the check is recorded in [`src/data/reviews.json`](src/data/reviews.json) with the SHA-256 of
  each final file. Editing an article without a new check fails CI.
- **What this is not:** these are AI checks. No human domain expert has reviewed the articles yet.

<div align="right"><a href="#readme-top">⬆ back to top</a></div>

## FAQ

<details>
<summary><b>Who wrote this?</b></summary>

Articles 1–727 were written and checked by OpenAI Codex between September 5 and 24, 2026. The last 23 topics of
batch 15, all of batches 16–19 and 8 topics of batch 20 were written by Claude subagents in December 2026. For the other 42
batch-20 topics, Claude subagents researched the facts and wrote the code, and the Gemini app (Neon model) wrote the prose. Every
December topic was checked by a separate Claude subagent. The project
owner set the scope, the rules and the review process. The authorship of each check is recorded per article.
</details>

<details>
<summary><b>How current is it?</b></summary>

The fact cutoff for this edition is **September 4, 2026**. Later events, models and versions are deliberately left out.
</details>

<details>
<summary><b>Can I trust the numbers?</b></summary>

The numbers in each article come from its own program, which CI runs on every change. Results on small synthetic
data are labelled as such and say nothing about industrial performance. Claims about papers are limited to the pages
the author read, which are listed in the source notes.
</details>

<details>
<summary><b>I found a mistake. What do I do?</b></summary>

Open an issue with the article URL and what is wrong, ideally with a source. Corrections are recorded rather than
silently overwritten; see [`CONTRIBUTING.md`](CONTRIBUTING.md).
</details>

<details>
<summary><b>Can I host my own copy?</b></summary>

Yes. `npm run build` produces plain static files in `dist/`; serve them from the root of any domain. See
[`docs/DEPLOY.md`](docs/DEPLOY.md).
</details>

## Roadmap

- [x] Volumes 1–16: history, math, probability, computing, symbolic AI, machine learning, neural networks,
      training, representations, vision, NLP, audio, generative models, LLMs, retrieval, reinforcement learning
- [x] Public-preview gate (`npm run validate:preview`)
- [x] Batch 16: the remaining agent-engineering topics, robotics, and the first causality topics
- [x] Batch 17: the rest of causality, interpretability, uncertainty, MLOps, distributed training and serving
- [x] Batch 18: deployment and efficiency, ML operations, privacy, data and metrics, evaluation practice
- [x] Batch 19: AI applications across industry, science, health and public services; deploying applications; responsible AI, fairness and privacy
- [x] Batch 20: security and safety, governance, alignment, evolutionary and soft computing, and frontiers
- [x] 200 short paper guides for beginners
- [x] A step-by-step picture in every article
- [x] 200 in-depth paper guides, with test conditions and answered questions
- [ ] Review by human domain experts

Current numbers always come from [`docs/coverage.json`](docs/coverage.json). The full-edition gate,
`npm run validate:release`, stays closed until every target is met.

## Contributing

Corrections, source checks and expert reviews are the most useful contributions. Start with
[`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md).

<a href="https://github.com/Horace-Maxwell/AI-Wiki/graphs/contributors"><img alt="Contributors" src="https://contrib.rocks/image?repo=Horace-Maxwell/AI-Wiki"></a>

## Star history

<a href="https://star-history.com/#Horace-Maxwell/AI-Wiki&Date"><img alt="Star history chart" src="https://api.star-history.com/svg?repos=Horace-Maxwell/AI-Wiki&type=Date" width="600"></a>

## Acknowledgements

Built with [Astro](https://astro.build), [MDX](https://mdxjs.com), [React](https://react.dev),
[KaTeX](https://katex.org) and [Pagefind](https://pagefind.app). Editorial style follows
[blader/humanizer](https://github.com/blader/humanizer) and [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)
(MIT, pinned in `vendor/editorial/`). Thanks to every author whose papers, books and open course notes are cited.

## License

- **Code** (site, scripts, tests, projects and the example programs): [MIT](LICENSE).
- **Content** (articles, figures, timeline and other editorial data): [CC BY-SA 4.0](LICENSE-CONTENT.md).
- Third-party material keeps its own license: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## More from the author

- **[FactPack](https://github.com/Horace-Maxwell/factpack)**: a personal daily news briefing agent
- **[Horosa Skill](https://github.com/Horace-Maxwell/horosa-skill)**: the Horosa (星阙) divination and astrology skill for AI agents
- **Horosa 星阙 desktop workstation**: [Windows](https://github.com/Horace-Maxwell/Horosa-Web-App-comprehensively-improved-Windows) · [Mac](https://github.com/Horace-Maxwell/Horosa-Web-App-comprehensively-improved-MacOS)
- **[UI-Studio](https://github.com/Horace-Maxwell/UI-Studio)**: the whole UI and UX process for coding agents, with checks you can verify

<div align="right"><a href="#readme-top">⬆ back to top</a></div>
