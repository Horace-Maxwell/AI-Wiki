import type { Locale, PaperGuide } from '../types';
import { paperSequences } from '../../data/paper-sequences';

export function escapeText(raw: unknown) {
  return String(raw)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}
export function bibliography(url: string, label: string) {
  if (new URL(url).protocol !== 'https:') throw Error('Invalid source URL');
  return `<a href="${escapeText(url)}" target="_blank" rel="noopener noreferrer">${escapeText(label)} ↗</a>`;
}
export function localeWords(lang: Locale) {
  return (en: string, zh: string) => (lang === 'zh' ? zh : en);
}
export function layout(lang: Locale, content: string, paper?: PaperGuide) {
  const t = localeWords(lang);
  const folder = paper ? '../' : '';
  const home = folder + t('index', 'zh') + '.html';
  const other = paper
    ? '../' + t('zh', 'en') + '/' + paper.id + '.html'
    : t('zh', 'index') + '.html';
  const title = paper?.title ?? t('Papers explained', '论文导读');
  return `<!doctype html>
<html lang="${lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file: data:; font-src 'self' file: data:; style-src 'self' file: 'unsafe-inline'; script-src 'self' file:; base-uri 'none'; form-action 'none'">
  <title>${escapeText(title)} · AI Wiki</title>
  ${paper ? '<link rel="stylesheet" href="../assets/katex.min.css">' : ''}
  <link rel="stylesheet" href="${folder}assets/pack.css">
  <script src="${folder}assets/pack.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">${t('Skip to content', '跳到正文')}</a>
  <header><nav aria-label="${t('Library and language', '书库与语言')}">
    <a href="${home}" class="brand"><svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" rx="8" fill="#1752ff"/><path fill="white" d="M5 7q4-.4 9 2v14q-5-2.6-9-2zm20 0q-4-.4-9 2v14q5-2.6 9-2z"/></svg>AI Wiki</a>
    <a href="${home}" class="nav-label">${t('Paper library', '论文导读')}</a>
    <a class="language" lang="${t('zh', 'en')}" href="${other}">${t('中文', 'English')}</a>
  </nav></header>
  <main id="main" tabindex="-1">${content}</main>
  <footer>
    <p>${t('AI-assisted writing and self-check. Use the cited papers to verify claims. Source links need internet access.', 'AI 编写与自查。请以所引论文核对事实。打开外部文献链接需要联网。')}</p>
    <a href="https://github.com/Horace-Maxwell/AI-Wiki">AI Wiki</a> · <a href="${folder}LICENSE-CONTENT.md">CC BY-SA 4.0</a> · <a href="${folder}LICENSE">MIT</a> · <a href="${folder}README.txt">${t('Offline instructions', '离线使用说明')}</a>
  </footer>
</body>
</html>`;
}

export function shelf(papers: PaperGuide[], lang: Locale) {
  const t = localeWords(lang),
    h = escapeText;
  const lookup = new Map(papers.map((p) => [p.id, p]));
  const count = papers.length;
  const head = `<section class="banner">
  <div class="kicker">${t('Offline edition', '离线版')} · ${paperSequences.length} ${t('reading paths', '条串读路线')}</div>
  <h1>${t('Papers explained', '论文导读')}</h1>
  <p>${t('Pick a question. Try a calculation, follow the evidence and compare your reasoning with a worked answer.', '从一个问题出发。先动手算一遍，核对论文中的证据，再把自己的思路与解答对照。')}</p>
  <details class="instructions"><summary>${t('How to use these files', '怎样使用这些文件')}</summary>
    <p>${t('Read and try every example here in your browser. For an editable version, open the matching .ipynb file in Jupyter or run the .py file with Python 3. The examples use only the standard library.', '直接在浏览器阅读、试算。要改代码，可以用 Jupyter 打开相应的 .ipynb 文件，也可以用 Python 3 运行 .py 文件。代码只需要标准库。')}</p>
  </details>
  </section>
  <div class="filters" hidden>
    <label>${t('Find a paper', '找论文')}<input type="search" id="query" placeholder="${t('Idea, title or year', '主题、标题或年份')}"></label>
    <label>${t('Reading path', '串读路线')}<select id="paths">
      <option value="">${t('All paths', '全部路线')}</option>
      ${paperSequences.map((s) => `<option value="${s.id}">${h(s.label[lang])}</option>`).join('')}
    </select></label>
    <button type="button" id="reset">${t('Clear', '清除')}</button>
    <strong id="total" role="status">${count} ${t('papers', '篇')}</strong>
  </div>
  <p id="empty" hidden>${t('No papers match. Try a shorter query or clear the filters.', '没有找到，试试更短的词，或清除筛选条件。')}</p>`;
  const list = paperSequences
    .map((sequence) => {
      const entries = sequence.reading
        .map((step) => {
          const p = lookup.get(step.id)!;
          const terms = [
            step.alias.en,
            step.alias.zh,
            p.id,
            step.goal.en,
            step.goal.zh,
            p.venue,
            p.en.one,
            p.zh.one,
            ...p.en.words.map((w) => w.term),
            ...p.zh.words.map((w) => w.term),
          ].join(' ');
          return `<li data-terms="${h(terms)}"><a class="item" href="${lang}/${p.id}.html"><span><b>${h(step.alias[lang])}</b> <small>${p.year}</small></span><span>${h(step.goal[lang])}</span><small lang="en">${h(p.title)}</small></a></li>`;
        })
        .join('');
      return `<section data-path="${sequence.id}" class="shelf" id="route-${sequence.id}">
      <div class="kicker">${h(sequence.label[lang])}</div><h2>${h(sequence.title[lang])}</h2>
      <ol>${entries}</ol>
      <details><summary>${t('Put the ideas together', '把几篇论文串起来')}</summary>
        <p>${h(sequence.mission[lang])}</p>
        <details><summary>${t('Compare your reasoning', '对照一种解法')}</summary><p>${h(sequence.answer[lang])}</p></details>
      </details>
    </section>`;
    })
    .join('');
  return layout(lang, head + list);
}
