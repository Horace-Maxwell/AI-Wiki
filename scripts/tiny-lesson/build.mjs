/** Build a portable companion from the same notebook and model as the trainer. */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import ts from 'typescript';
import { trainingNotebook } from '../../src/lib/training-notebook.ts';
import katex from 'katex';
const read = (f) => readFileSync(f, 'utf8');
const K = 'node_modules/katex/';
const face = read(K + 'dist/katex.min.css').replace(
  /url\(fonts\/([^)]*?\.woff2)\)[^;}]+/g,
  (_, n) =>
    'url(data:font/woff2;base64,' +
    readFileSync(K + 'dist/fonts/' + n).toString('base64') +
    ') format("woff2")',
);
if (face.includes('url(fonts')) throw Error('unbundled font');
const esc = (s) => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const attr = (s) => esc(s).replaceAll('"', '&quot;');
const folder = '.cache/static-deliveries/tiny-gpt';
mkdirSync(folder, { recursive: true });
const books = Object.fromEntries(
  ['en', 'zh'].map((locale) => [
    locale,
    trainingNotebook(read('public/examples/tiny-gpt.py'), locale),
  ]),
);
for (const [lang, book] of Object.entries(books))
  writeFileSync(folder + '/tiny-gpt-' + lang + '.ipynb', JSON.stringify(book, null, 1) + '\n');
const out = JSON.parse(
  execFileSync('python3', ['-I', 'scripts/tiny-lesson/outputs.py', folder], {
    encoding: 'utf8',
    timeout: 30000,
  }),
);
const model = ts.transpileModule(read('src/lib/tiny-gpt.ts'), {
  compilerOptions: {
    target: ts.ScriptTarget.ES2022,
    module: ts.ModuleKind.ESNext,
    removeComments: true,
  },
}).outputText;
if (/^import\s/m.test(model)) throw Error('The offline model must not import runtime packages');
const extra = {
  dl: String.raw`\Delta\ell_i=\ln\frac{p_{20}(t_i)}{p_{40}(t_i)}`,
  p: String.raw`p_j=\frac{e^{z_j}}{\sum_i e^{z_i}}`,
  a: String.raw`a_{ij}=\operatorname{softmax}_{j\le i}\!\left(\frac{q_i k_j^\top}{\sqrt 4}\right)`,
  g: String.raw`g\approx\frac{L(w+\epsilon)-L(w-\epsilon)}{2\epsilon}`,
  L: String.raw`L=-\frac{1}{N}\sum_{i=1}^{N}\ln p(t_i)`,
  D: String.raw`d(p,q)=\tfrac12\sum_j |p_j-q_j|`,
  w: String.raw`U_{0,4}`,
};
function build(lang) {
  const zh = lang === 'zh',
    t = (a, b) => (zh ? b : a);
  const raw = read(folder + '/tiny-gpt-' + lang + '.ipynb');
  const cells = JSON.parse(raw).cells;
  const math = (x, d = false) => {
    const rendered = katex.renderToString(x, {
      displayMode: d,
      throwOnError: true,
      strict: 'error',
    });
    return d
      ? `<div class="equ"><div class="scroll" tabindex="0">${rendered}</div><button class="copy tex" data-copy="${attr(x)}" title="${t('Copy LaTeX', '复制 LaTeX')}">TeX</button></div>`
      : rendered;
  };
  function inline(s) {
    return s
      .split(/(\$\$[^$]+\$\$|\$[^$]+\$|`[^`]+`|\*\*[^*]+\*\*|\[[^\]]+\]\(https:[^)]+\))/g)
      .map((v) => {
        if (v.startsWith('$$')) return math(v.slice(2, -2), true);
        if (v.startsWith('$')) return math(v.slice(1, -1));
        if (v.startsWith('**')) return '<b>' + esc(v.slice(2, -2)) + '</b>';
        if (v.startsWith('`')) return '<code>' + esc(v.slice(1, -1)) + '</code>';
        const l = v.match(/^\[(.+)\]\((https:[^)]+)\)$/);
        return l
          ? '<a target="_blank" rel="noopener noreferrer" href="' +
              attr(l[2]) +
              '">' +
              esc(l[1]) +
              ' ↗</a>'
          : esc(v);
      })
      .join('');
  }
  const chapters = cells
    .filter((c) => c.cell_type === 'markdown')
    .map((c) => [c.id, c.source.split('\n')[0].replace(/^#+ (?:\d\. )?/, '')]);
  let seo = 0;
  function chapter(c) {
    if (c.cell_type === 'code') {
      seo++;
      return `<details class="python"><summary>${t('Python cell', 'Python 代码')} ${seo}<span>${t('Show code', '展开代码')}</span></summary><button class="copy snippet" data-copy="${attr(c.source)}">${t('Copy code', '复制代码')}</button><pre tabindex="0">${esc(c.source)}</pre></details><details class="output"><summary>${t('See the starter output', '查看默认运行结果')}</summary><pre tabindex="0">${esc(out[c.id])}</pre></details>`;
    }
    const [first, ...parts] = c.source.split('\n\n');
    const h = first.replace(/^#+ /, '');
    return (
      `<h3 id="${c.id}"><a href="#${c.id}">${esc(h)}</a></h3>` +
      parts
        .map((s) => {
          if (s.startsWith('$$')) return inline(s);
          if (s.startsWith('1. ') || s.startsWith('- ')) {
            const tag = s.startsWith('- ') ? 'ul' : 'ol';
            return (
              '<' +
              tag +
              '>' +
              s
                .split('\n')
                .map((x) => '<li>' + inline(x.replace(/^(?:- |\d+\. )/, '')) + '</li>')
                .join('') +
              '</' +
              tag +
              '>'
            );
          }
          return '<p>' + inline(s) + '</p>';
        })
        .join('')
    );
  }
  const tabs = chapters
    .map(
      ([id, name], i) =>
        `<a href="#${id}"><span>${i === 0 ? '↳' : i < 8 ? String(i).padStart(2, '0') : i === 8 ? '?' : i === 9 ? '∑' : i === 10 ? '✓' : '↗'}</span>${esc(name)}</a>`,
    )
    .join('');
  const tracks = ['red', 'blue']
    .map(
      (k, i) => `<div class="track ${k}">
 <div class="sentence"><span>${k}</span> ball rolls <strong class="choice${i}">…</strong></div>
 <div class="road" aria-hidden="true"><div class="ball" data-ball="${i}"></div><div class="axis"></div></div>
 <div class="sides"><span>← back</span><span>away →</span></div>
 <div class="dist" data-dist="${i}"></div></div>`,
    )
    .join('');
  const download = `<a class="download" href="data:application/x-ipynb+json;base64,${Buffer.from(raw).toString('base64')}" download="tiny-gpt-${lang}.ipynb">↓ &nbsp; ${t('Notebook', '下载笔记本')}</a>`;
  return `<div class="locale" id="${lang}" lang="${zh ? 'zh-Hans' : 'en'}" ${zh ? 'hidden' : ''}>
 <header><div class="wrap"><a href="#top" class="brand"><svg viewBox="0 0 34 34" width="32" height="32" aria-hidden="true"><rect fill="#2549f4" width="34" height="34" rx="10"/><path d="M6 9Q12 9 16 12V26Q12 23 6 23M28 9Q22 9 18 12V26Q22 23 28 23" fill="white"/></svg>AI Wiki</a><span class="section">${t('Language models', '语言模型')}</span><span class="push"></span>${download}<button class="language" lang="${zh ? 'en' : 'zh-Hans'}">${t('中文', 'English')}</button></div></header>
 <main class="wrap">
  <div class="hero"><div class="eyebrow"><i></i>${t('Tiny GPT  /  Interactive lesson', '小型 GPT  /  互动课')}</div>
  <h1>${t('Change one word. <em>What changes next?</em>', '只换一个词，<em>结尾会变吗？</em>')}</h1>
  <p>${t('Both prompts end in <b>rolls</b>. Can the first word tell the model which ending to choose? Try six training sentences and watch each prediction change.', '两句话都停在 <b>rolls</b>。只看六个训练句，模型能学会根据第一个词的颜色来猜结尾吗？')}</p></div>
  <section class="board" aria-label="${t('Train a decoder', '训练解码器')}">
   <div class="stage">
    <div class="title"><h2>${t('Predict the next word', '猜下一个词')}</h2><button class="reset">↺ &nbsp;${t('Reset', '重置')}</button></div>
    <div class="tracks">${tracks}</div>
    <div class="note">${t('The balls track the difference between “away” and “back”. The bars show each word’s share of all ten choices.', '小球的位置反映 away 与 back 的概率差。柱条显示这两个词在全部十个选项中各占多大比例。')}</div>
    <div class="controls"><button class="primary play">▶ &nbsp;${t('Train', '训练')}</button><button class="one">+1</button><div class="rate"><label>${t('Step', '步数')} <b class="step"></b> / 40</label><input aria-label="${t('Training step', '训练步数')}" type="range" min="0" max="40" value="0"></div></div>
    <div class="caption" role="status"></div>
   </div>
   <div class="chart"><div class="title"><h2>${t('Cost per guess', '每次预测的代价')}</h2><button class="best" title="${t('Jump to the lowest validation loss', '跳到验证损失最低的一步')}">${t('Lowest loss', '验证最低点')} ↗</button></div>
   <div class="legend"><span>${t('Training', '训练集')} <b class="train"></b></span><span>${t('Validation', '验证集')} <b class="val"></b></span></div>
   <div class="plot"></div>
   <p class="explain">${t('Each point is the mean cost in nats. A lower score means the model gave the correct words more probability on average.', '纵轴是平均预测代价，单位为纳特。分数越低，模型给正确词的概率几何平均值越高。')}</p>
   <a class="why" href="#mistakes">${t('Why does the dashed line rise?', '虚线为什么会回升？')} ↓</a>
   <details class="data"><summary>${t('See all eight sentences', '查看全部八句话')}</summary><pre></pre></details>
   </div>
  </section>
  <div class="under"><a href="#guide">${t('Read the seven experiments', '阅读七个实验')} ↓</a><span>${t('One layer · Two heads · 744 parameters · Runs on your device', '单层 · 两个注意力头 · 744 个参数 · 本机运行')}</span></div>
  <section class="look" id="inspect"><h2>${t('Follow the numbers', '沿着数字往下算')}</h2>
   <div class="inspectBar"><div class="options" role="group" aria-label="${t('Calculation', '计算过程')}">${[t('Next word', '下一个词'), t('Attention', '注意力'), t('Gradient', '梯度'), t('Loss', '损失')].map((s, i) => `<button data-mode="${i}">${s}</button>`).join('')}</div><div class="steps"><button class="dec" aria-label="${t('Previous step', '上一步')}">−</button><strong>${t('Step', '第')} <span class="step"></span>${t('', ' 步')}</strong><button class="one" aria-label="${t('Next step', '下一步')}">+</button></div></div>
   <article class="inspect"></article>
  </section>
  <section id="mistakes" class="mistakes">
  <div class="eyebrow">${t('Investigation  /  Step 20 → Step 40', '找原因  /  第 20 步 → 第 40 步')}</div>
  <h2>${t('Better endings. Worse average. Why?', '结尾猜得更准，平均损失怎么反而更高？')}</h2>
  <p>${t('The model gets seven of these ten guesses closer to the right answer. Which two words cost it the most? Pick a word to inspect its probability at each step.', '十次预测中有七次进步了。哪两个词让损失增加得最多？点一个词，对照两步的概率。')}</p>
  <div class="casegrid"><div class="claims">
   <div class="key"><span>${t('− Lower cost', '− 代价下降')}</span><span>${t('+ Higher cost', '+ 代价上升')}</span></div>
   <div class="tokens"></div>
   <p>${t('↵ marks the end of a sentence. Each number is the change in cost for predicting just that word.', '↵ 表示句尾。每个数字只计算预测这个词时的代价变化。')}</p>
  </div>
  <div class="whycard"><div class="detail" aria-live="polite"></div>
  <div class="equ"><div class="scroll" tabindex="0">${katex.renderToString(extra.dl, { displayMode: true, strict: 'error' })}</div><button class="copy tex" data-key="dl" title="${t('Copy LaTeX', '复制 LaTeX')}">TeX</button></div>
  </div></div>
  <details class="answer"><summary>${t('Check the explanation', '核对你的推断')}</summary><p>${t('The six training lines only pair <b>bus</b> with blue and <b>car</b> with red. Our two new lines reverse those colours. The cost of guessing those two nouns rises by a combined 2.974 nats. The other eight changes sum to −0.831 nats. Divide the total by ten and the average rises by about 0.214 nats.', '六个训练句里，<b>bus</b> 只配过蓝色，<b>car</b> 只配过红色。验证句把两种颜色对调了。预测这两个名词的代价合计增加约 2.974 纳特，其他八次变化合计约 −0.831 纳特。把总变化除以十，平均代价增加约 0.214 纳特。')}</p><p>${t('This is one example of overfitting. With just two validation sentences, the best step depends heavily on the split. Try changing the split in the notebook.', '这是一次过拟合的例子。验证集只有两句，在哪一步停下很受划分方式影响。在笔记本里换一种划分再试试。')}</p></details>
  </section>
  <section id="guide"><h2>${t('Rebuild it in Python', '用 Python 从头写一遍')}</h2>
  <div class="guide"><nav aria-label="${t('Experiments', '实验目录')}">${tabs}${download}</nav><article class="chapter">${cells.map(chapter).join('')}<details><summary>${t('Math rendering credits', '公式排版许可')}</summary><pre class="license">KaTeX 0.16.47\n${esc(read(K + 'LICENSE'))}</pre></details></article></div></section>
  <footer>AI Wiki &nbsp; / &nbsp; ${t('Tiny GPT', '小型 GPT')}<a href="#top">${t('Back to top', '回到顶部')} ↑</a></footer>
 </main></div>`;
}
const page =
  '<!doctype html><html lang="en" id="top"><head><meta charset="utf-8"><link rel="icon" href="data:,"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Change one word · AI Wiki</title><style>' +
  face +
  '\n' +
  read('scripts/tiny-lesson/page.css') +
  '</style></head><body>' +
  build('en') +
  build('zh')
    .replace(/ id="([^"]+)"/g, (a, id) => (id === 'zh' ? a : ' id="zh-' + id + '"'))
    .replace(/href="#(?!top)/g, 'href="#zh-') +
  '<div role="status" id="toast"></div><script type="module">\n' +
  model +
  '\nconst equations=' +
  JSON.stringify(
    Object.fromEntries(
      Object.entries(extra).map(([k, x]) => [
        k,
        [katex.renderToString(x, { displayMode: k !== 'w', strict: 'error' }), x],
      ]),
    ),
  ) +
  ';\n' +
  read('scripts/tiny-lesson/live.js') +
  '</script></body></html>';
writeFileSync(folder + '/Tiny-GPT.html', page);
console.log(Buffer.byteLength(page), 'bytes');
