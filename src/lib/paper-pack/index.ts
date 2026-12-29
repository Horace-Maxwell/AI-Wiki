/** All dependencies below run on the build host. Only pack.js, static HTML
 * and the example programs are shipped to the offline reader. */
import { readFileSync } from 'node:fs';
import { build } from 'esbuild';
import { zipSync } from 'fflate';
import { createHash } from 'node:crypto';
import { guide } from './guide';
import { shelf } from './layout';
import type { Locale, PaperGuide } from '../types';
import data from '../../data/papers.json' with { type: 'json' };
import { paperNotebook } from '../paper-notebook';
import { paperSequences } from '../../data/paper-sequences';

const index = data as unknown as PaperGuide[];
const intro = `AI Wiki · Papers explained
https://github.com/Horace-Maxwell/AI-Wiki

Extract the whole archive, then open index.html in your browser.
The pages, controls and formulas work offline. Source links need an internet connection.
Search the library or choose a reading path. Start and Then mark the two inputs in the prediction.
Choose a direction or reveal the answer. Select Compare both runs to see the two inputs at each step.
Use the left and right arrow keys on the numbered buttons. Escape returns to the exercise.
Change the slider to inspect other settings.
Choose a numbered step to inspect its diagram. Where available, switch a mask or select a pixel.
Reset restores the original prediction and the first step.
The numbers and Python follow the selected input. The input chart and the paired files below it
use the original two settings. The offline copy saves no reading record.

To edit the examples, open an .ipynb file in Jupyter or run the matching .py file with Python 3.
The scripts use only the standard library. The last calculation compares two table rows. For teaching comparisons it also builds the rows from the stated assumptions.
In your own copy, change reference_row and comparison_row. Counting begins at 1. Run them from the extracted folder, for example

    python3 en/attention-all-you-need.py

All files with the same stem refer to the same paper. manifest.json lists the reading order.
SHA256SUMS lists the digest of every other file. From this folder, run shasum -a 256 -c SHA256SUMS
on macOS or sha256sum -c SHA256SUMS on Linux to check for damage.

AI Wiki · 论文导读

先完整解压，再用浏览器打开 zh.html。网页、控件和公式都可离线使用。访问原始文献链接需要联网。
可以搜索论文，也可以按路线串读。“先”和“后”对应预测题里的两次输入。
先猜方向，或直接展开结果。点“对照两次计算”，逐步查看两次输入的图和公式。
焦点在步骤按钮上时，用左右方向键切换步骤，按 Esc 返回练习。拖动滑块或用方向键查看其他输入。
点选编号可以查看对应步骤的图解。有些算例还可以更换遮罩、选取像素。点击“恢复预测题的设置”可回到第一步。
当前数字和代码跟着选项走。对照图和文末两份文件保留预测题的设置。离线版不保存阅读进度。

想自己改代码，用 Jupyter 打开 .ipynb 笔记本，或用 Python 3 运行同名的 .py 文件。
脚本只使用 Python 标准库。最后一段比较两行数据。遇到教学对照时，程序还会根据假设逐行计算。可以在自己的副本里改 reference_row 和 comparison_row，行号从 1 开始。例如在解压出的文件夹里执行

    python3 zh/attention-all-you-need.py

同名文件对应同一篇论文。manifest.json 记录串读顺序。SHA256SUMS 可用来检查解压是否完整。

AI-assisted writing and self-check. Confirm technical claims against the cited sources.
内容由 AI 编写与自查。技术结论请对照文中所列资料核实。

Original content · CC BY-SA 4.0 · LICENSE-CONTENT.md
Example code · MIT · LICENSE
Third-party notices · THIRD_PARTY_NOTICES.md
KaTeX · MIT · assets/KaTeX-LICENSE.txt
React, React DOM and Scheduler · MIT · assets/*-LICENSE.txt
Source papers remain with their respective owners. This archive contains references and original study notes.
`;
function offlineFonts() {
  // file: documents may not request even sibling font files. Put the compact
  // WOFF2 files into one local stylesheet to avoid CORS and system-font drift.
  const dir = 'node_modules/katex/dist/';
  let count = 0;
  const css = readFileSync(dir + 'katex.min.css', 'utf8').replace(
    /src:url\((fonts\/KaTeX_[\w-]+\.woff2)\) format\("woff2"\)[^}]+/g,
    (_, font) => {
      count++;
      return (
        'src:url(data:font/woff2;base64,' +
        readFileSync(dir + font).toString('base64') +
        ') format("woff2")'
      );
    },
  );
  if (!count || /url\((?!data:)/.test(css)) throw Error('Offline font reference missing');
  return css;
}
export function packProgram(code: string[]) {
  if (code.length !== 4 || code.some((s) => !s.trim())) throw Error('Missing example cell');
  return (
    '# AI Wiki · MIT · https://github.com/Horace-Maxwell/AI-Wiki\n\n' + code.join('\n\n') + '\n'
  );
}
type ReadBook = (
  paper: PaperGuide,
  lang: Locale,
) => Promise<Awaited<ReturnType<typeof paperNotebook>>>;
export async function buildPaperPack(getBook: ReadBook = paperNotebook) {
  const files: Record<string, Uint8Array> = {};
  const add = (name: string, body: string | Uint8Array) => {
    if (!/^[\w.-]+(?:\/[\w.-]+)?$/.test(name) || name.includes('..') || Object.hasOwn(files, name))
      throw Error('Bad or repeated path ' + name);
    files[name] = typeof body === 'string' ? Buffer.from(body) : body;
  };
  add('README.txt', intro);
  for (const name of ['LICENSE', 'LICENSE-CONTENT.md', 'THIRD_PARTY_NOTICES.md'])
    add(name, readFileSync(name));
  add(
    'assets/pack.css',
    readFileSync('src/lib/paper-pack/pack.css', 'utf8') +
      '\n' +
      readFileSync('src/styles/run-comparison.css', 'utf8') +
      '\n' +
      readFileSync('src/styles/studio-walk.css', 'utf8') +
      '\n' +
      readFileSync('src/styles/paper-claim.css', 'utf8') +
      '\n' +
      readFileSync('src/styles/paper-key.css', 'utf8') +
      '\n' +
      readFileSync('src/styles/paper-rows.css', 'utf8') +
      '\n' +
      readFileSync('src/styles/paper-chart-question.css', 'utf8'),
  );
  const compiled = await build({
    entryPoints: ['src/lib/paper-pack/pack.js'],
    format: 'iife',
    platform: 'browser',
    target: 'es2022',
    bundle: true,
    write: false,
    define: { 'process.env.NODE_ENV': '"production"' },
    minify: true,
    jsx: 'automatic',
    legalComments: 'inline',
  });
  add('assets/pack.js', compiled.outputFiles[0]!.contents);
  for (const lib of ['react', 'react-dom', 'scheduler']) {
    add('assets/' + lib + '-LICENSE.txt', readFileSync('node_modules/' + lib + '/LICENSE'));
  }
  add('assets/katex.min.css', offlineFonts());
  for (const label of ['Latin', 'CJK']) {
    const name = label + '-LICENSE.txt';
    add('assets/' + name, readFileSync('vendor/paper-labels/' + name));
  }
  add('assets/KaTeX-LICENSE.txt', readFileSync('node_modules/katex/LICENSE'));
  add(
    'manifest.json',
    JSON.stringify(
      {
        schema: 1,
        locales: ['en', 'zh'],
        paths: paperSequences.map((s) => ({
          id: s.id,
          label: s.label,
          title: s.title,
          order: s.reading.map((v) => v.id),
        })),
      },
      null,
      2,
    ) + '\n',
  );
  for (const lang of ['en', 'zh'] as const) {
    add(lang === 'en' ? 'index.html' : 'zh.html', shelf(index, lang));
    for (const p of index) {
      const book = await getBook(p, lang);
      if (book.metadata.aiwiki.paper !== p.id || book.metadata.aiwiki.locale !== lang)
        throw Error('Mismatched notebook');
      const cells = book.cells;
      const image = cells.find((c) => c.id === 'plot');
      if (!image || !('attachments' in image) || !image.attachments)
        throw Error('No embedded plot');
      const plot = Buffer.from(image.attachments['inputs.png']!['image/png'], 'base64');
      const fig = 'plots/' + p.id + '.png';
      if (lang === 'en') add(fig, plot);
      else if (!plot.equals(files[fig]!)) throw Error('Plot differs between languages');
      const name = lang + '/' + p.id;
      const py = packProgram(cells.filter((c) => c.cell_type === 'code').map((c) => c.source));
      add(name + '.ipynb', JSON.stringify(book, null, 1) + '\n');
      add(name + '.py', py);
      add(name + '.html', guide(p, lang, py));
    }
  }
  add(
    'SHA256SUMS',
    Object.keys(files)
      .sort()
      .map((key) => createHash('sha256').update(files[key]!).digest('hex') + '  ' + key + '\n')
      .join(''),
  );
  return zipSync(files, { level: 6, mtime: new Date(1980, 0, 1, 0, 0, 0) });
}
