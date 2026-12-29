import { readFileSync } from 'node:fs';
import type { Locale, PaperGuide } from './types';
import { reviewFor } from '../data/research';
import { demoFor } from '../data/paper-experiments';
import { stepSolutions } from '../data/paper-solutions';
import { sequenceFor } from '../data/paper-sequences';
import { predictions } from '../data/paper-predictions';
import { evidenceChecks } from '../data/paper-evidence';
import { chartRecipes } from '../data/paper-chart-recipes';
import { chartSources } from './paper-chart-pages';
import { chartQuestion } from './paper-chart-question';
import { claimFor } from './paper-claim';
import { recipes } from '../data/paper-python';
import { equationKeys } from '../data/paper-keys';
import { equationNotes } from '../data/paper-lines';
import { comparisonFrame } from './paper-frame';
import { notebookDrawing } from './paper-notebook-drawing';
import { paperFormula } from './paper-formula';
import { preparePrediction } from './paper-prediction';
import { readTrace } from './paper-trace';
import { readStudio } from './paper-lab-url';
import { walkthroughProgram } from './paper-python';
import { studioProgram } from './studio-program';
import { notebookSeries, notebookPlot } from './paper-notebook-plot';
import { derivation, evidenceRows, evidenceTrail, evidenceProgram } from './paper-portable';
import { placeIn } from './paper-location';
import { sourceById } from '../data/sources';

const license = readFileSync('LICENSE', 'utf8').trim().replaceAll('\r\n', '\n');
/** One portable notebook per guide and language. Settings and titles are
 * authored site data. No student input, cookies, outputs or remote scripts. */
export async function paperNotebook(p: PaperGuide, locale: Locale) {
  const r = reviewFor.get(p.id)!,
    demo = demoFor.get(p.id),
    text = p[locale];
  const q = preparePrediction(r, demo, predictions[p.id]!, locale);
  const t = (en: string, cn: string) => (locale === 'zh' ? cn : en);
  const studio = !!demo;
  const { sequence, step, index } = sequenceFor.get(p.id)!;
  const next = sequence.reading[index + 1];
  const solution = stepSolutions[p.id]!;
  const prose = (s: string) =>
    s.replace(/[\\<>*_`$[\]]/g, (c) => (c === '<' ? '&lt;' : c === '>' ? '&gt;' : '\\' + c));
  const pipe = (s: string) => prose(s).replaceAll('|', '\\|');
  type Markdown = {
    id: string;
    source: string;
    metadata: Record<string, unknown>;
    cell_type: 'markdown';
    attachments?: Record<string, { 'image/png': string }>;
  };
  const md = (id: string, ...parts: string[]): Markdown => ({
    cell_type: 'markdown',
    metadata: {},
    id,
    source: parts.filter(Boolean).join('\n\n'),
  });
  const code = (id: string, source: string) => ({
    cell_type: 'code',
    id,
    metadata: {},
    outputs: [],
    execution_count: null,
    source,
  });
  const original = r.fullText ?? p.url;
  const author = sourceById.get(p.source)?.authors;
  const source = '[' + prose(r.edition) + '](<' + original + '>)';
  const [before, after] = [t('Start', '先'), t('Then', '后')];
  const topic = t('Teaching example', '教学算例');
  const pair = q.values
    .map((v, i) => {
      const query = v.url.split('#')[0]!;
      const snap = r.model
        ? walkthroughProgram(r.model, recipes[p.id]!, readTrace(r.model, query).index, locale)
        : studioProgram(demo!, readStudio(demo!, query), locale);
      const key = i ? 'then' : 'start';
      const target = snap.names[3]!;
      const assignment = key + '_result = ' + target + (v.y.endsWith('%') ? ' * 100' : '');
      return [
        md(
          key + '-inputs',
          '### ' + (i ? after : before) + ' · ' + prose(q.input) + ' = ' + v.x,
          snap.instruction ?? '',
          ...(i
            ? []
            : [
                t(
                  'Run the two cells in order. They use only the Python standard library.',
                  '依次运行这两个单元。代码只用到 Python 标准库。',
                ),
              ]),
        ),
        code(key + '-code', snap.code + '\n' + assignment),
      ];
    })
    .flat();
  const comparison = r.comparison;
  const { key: label, direction, unit, gap, a, b } = evidenceRows(comparison, locale);
  const recipe = chartRecipes[p.id];
  const cited = chartSources(p.id, original, locale);
  const task = chartQuestion(r, locale);
  const citation = (v: { href: string; label: string }) =>
    '[' + prose(v.label) + '](<' + v.href + '>)';
  const subst = await Promise.all(
    q.values.map(async (v, i) => {
      const parts = derivation(r, demo, locale, v.url);
      const attachments: NonNullable<Markdown['attachments']> = {};
      const lines: string[] = [];
      // A studio has three observable quantities even when a single equation
      // explains all of them. Follow the quantities, then give the full derivation.
      const equations = (part: (typeof parts)[number]) =>
        part.equations.map((tex) => '$$\n' + tex + '\n$$');
      for (const [k, item] of q.comparison.entries()) {
        const frame = comparisonFrame(r, demo, locale, v.url, k);
        const part = r.model ? parts[k]! : undefined;
        const title = prose(part?.title ?? item.label);
        const name = (i ? 'then' : 'start') + '-' + (k + 1) + '.png';
        attachments[name] = { 'image/png': await notebookDrawing(frame.marks) };
        lines.push(
          '**' + (k + 1) + ' · ' + title + (part ? '' : ' = ' + prose(item.cells[i]!.text)) + '**',
          '![' + title + '](attachment:' + name + ')',
          ...(part ? equations(part) : []),
          prose(frame.note),
        );
      }
      if (!r.model) {
        lines.push('#### ' + t('Substituting into the equations', '代入公式'));
        for (const part of parts) lines.push('**' + prose(part.title) + '**', ...equations(part));
      }
      return {
        ...md(
          (i ? 'then' : 'start') + '-math',
          '### ' + (i ? after : before) + ' · ' + prose(q.input) + ' = ' + v.x,
          ...lines,
        ),
        attachments,
      };
    }),
  );
  const claims = evidenceTrail(p, locale);
  const trail = claims.map(
    ({ claim, limit, primary, other }, i) =>
      (limit ? '**' + t('Limit', '适用范围') + '** ' : String(i + 1) + '. ') +
      prose(claim) +
      ' · ' +
      citation(primary) +
      (other ? ' · ' + citation(other) : ''),
  );
  const rows = t('Row', '行');
  const compare = (j: number) =>
    rows + ' ' + (j + 1) + ' · ' + prose(comparison.rows[j]![0][locale]);
  const change = (gap > 0 ? '+' : '') + gap.toFixed(comparison.precision) + prose(unit);
  const metric = prose(comparison.metric[locale]);
  const table = [
    '| ' + rows + ' | ' + t('Setting', '条件') + ' | ' + pipe(comparison.metric[locale]) + ' |',
    '|--:|:--|--:|',
    ...comparison.rows.map(
      ([name, v], i) =>
        '| ' +
        (i + 1) +
        ' | ' +
        pipe(name[locale]) +
        ' | ' +
        v.toFixed(comparison.precision) +
        pipe(comparison.unit) +
        ' |',
    ),
  ].join('\n');
  const claim = claimFor(p.id, evidenceChecks[p.id]!, locale);
  const checks = r.checks
    .map(([question], i) => String(i + 1) + '. ' + prose(question[locale]))
    .join('\n');
  const answers = r.checks
    .map(([, answer], i) => String(i + 1) + '. ' + prose(answer[locale]))
    .join('\n');
  const taskResults = [
    '| ' + t('Step', '步骤') + ' | ' + before + ' | ' + after + ' |',
    '|:--|--:|--:|',
    ...q.comparison.map(
      (row) => '| ' + pipe(row.label) + ' | ' + row.cells.map((c) => c.text).join(' | ') + ' |',
    ),
  ].join('\n');
  const series = notebookSeries(r, demo);
  const axis =
    'x · ' +
    prose(q.input) +
    '　 y · ' +
    prose(q.output) +
    (q.values[0]!.y.endsWith('%') ? ' (%)' : '');
  const legend =
    t('Blue circle', '蓝色圆圈') +
    ' ' +
    q.values[0]!.x +
    ' → ' +
    q.values[0]!.y +
    '　' +
    t('Orange square', '橙色方块') +
    ' ' +
    q.values[1]!.x +
    ' → ' +
    q.values[1]!.y;
  const figure = await notebookPlot(series, predictions[p.id]!);
  const plot = {
    ...md(
      'plot',
      '### ' + t('See all inputs', '查看全部输入'),
      axis,
      '![' + legend + '](attachment:inputs.png)',
      legend,
      t(
        'Each dot is one tested input. The picture keeps the original settings when you edit the code.',
        '每个点代表一次试算。修改代码后，图片仍保留原始设置。',
      ),
      figure.adjacent
        ? t(
            'The lower panel magnifies just the two selected coordinates. Both axes change scale.',
            '下图单独放大两个选中的坐标，横纵两轴都换了比例。',
          )
        : '',
    ),
    attachments: { 'inputs.png': { 'image/png': figure.image } },
  };
  const cells = [
    md(
      'guide',
      '# ' + prose(p.title),
      [author, p.venue, p.venue.includes(String(p.year)) ? '' : String(p.year)]
        .filter(Boolean)
        .map((x) => prose(String(x)))
        .join(' · '),
      source,
      '**' +
        t('Reading path', '论文串读') +
        ' · ' +
        (index + 1) +
        ' / ' +
        sequence.reading.length +
        '** ' +
        prose(sequence.title[locale]),
      prose(step.goal[locale]),
      '## ' + prose(r.question[locale]),
      prose(text.one),
      prose(text.like),
    ),
    md(
      'predict',
      '## 1 · ' + topic,
      prose(q.prompt),
      '**' + prose(q.input) + '** ' + q.values[0]!.x + ' → ' + q.values[1]!.x,
      '**' +
        prose(q.output) +
        '** ' +
        t(
          'Higher, lower or unchanged? Write down your prediction before you run the cells.',
          '升高、降低还是不变？运行前先写下预测。',
        ),
      r.model ? prose(r.model.note[locale]) : prose(demo!.title[locale]),
    ),
    ...pair,
    md(
      'contrast-heading',
      '### ' + t('Compare your two runs', '比较两次运行的结果'),
      prose(q.output) + (q.values[0]!.y.endsWith('%') ? ' (%)' : ''),
    ),
    code(
      'compare',
      [
        'from math import isclose',
        'delta = then_result - start_result',
        'if isclose(start_result, then_result, rel_tol=1e-12, abs_tol=1e-13):',
        '    change = "' + t('Same within rounding', '舍入精度内不变') + '"',
        'elif delta > 0:',
        '    change = "' + t('Higher', '升高') + '"',
        'else:',
        '    change = "' + t('Lower', '降低') + '"',
        'print(change, format(start_result, ".8g"), "→", format(then_result, ".8g"))',
      ].join('\n'),
    ),
    plot,
    md(
      'reason',
      '### ' + t('What to look for in the original settings', '对照原始设置'),
      taskResults,
      prose(q.why),
      t(
        'The code tests a small example. The paper’s evidence is discussed separately below.',
        '代码检验的是一个小算例。下文单独讨论论文的证据。',
      ),
    ),
    ...subst,
    md(
      'glossary',
      '### ' + t('Key terms', '术语'),
      ...text.words.map((w) => '**' + prose(w.term) + '** · ' + prose(w.means)),
      '### ' + t('What was hard before', '当时卡在哪里'),
      prose(text.stuck),
      prose(text.idea),
    ),
    md(
      'mechanism',
      '## 2 · ' + t('Read the mechanism', '理解机制'),
      prose(r.baseline[locale]),
      prose(r.mechanism[locale]),
      '$$\n' + paperFormula(r.formula, locale) + '\n$$',
      equationNotes[p.id]![locale].map((line, i) => String(i + 1) + '. ' + prose(line)).join('\n'),
      '### ' + t('What the letters mean', '公式里的字母'),
      [
        '| ' + t('Symbol', '符号') + ' | ' + t('Meaning in this equation', '本式中的含义') + ' |',
        '|:--|:--|',
        ...equationKeys[p.id]!.map(
          ([key, en, cn]) => '| **' + pipe(key) + '** | ' + pipe(t(en, cn)) + ' |',
        ),
      ].join('\n'),
      '### ' + t('Work through an example', '手算一个例子'),
      prose(r.walk[locale]),
    ),
    md(
      'evidence',
      '## 3 · ' + t('Test the claim', '核对论点'),
      prose(r.experiment[locale]),
      '### ' + prose(comparison.title[locale]),
      '**' + label + '** · ' + metric + ' · ' + prose(comparison.at[locale]),
      direction,
      table,
      cited.note ? prose(cited.note) : '',
      cited.pages.length
        ? t('Check the source', '回查原文') + ' · ' + cited.pages.map(citation).join(' · ')
        : '',
      compare(a) + ' → ' + compare(b) + ' · **' + change + '**',
      t(
        'Choose any two rows below. Subtract the reference from the comparison using the precision shown in the table.',
        '在下方选择任意两行。按表格的显示精度，用对比项减去基准项。',
      ),
      comparison.unit === '%'
        ? t(
            'A difference in percentages is shown in percentage points (pp).',
            '两个百分数的差按百分点（pp）表示。',
          )
        : '',
    ),
    ...(recipe
      ? [
          md(
            'row-work',
            '### ' + t('How each row is calculated', '逐行看怎么算'),
            prose(recipe.why[locale]),
            ...(recipe.rule ? ['$$\n' + recipe.rule + '\n$$'] : []),
            t(
              'The chart rounds each row once. Edit the assumptions in the code and compare the resulting list with the original table.',
              '图中各行只在最后舍入一次。在代码里改动假设，把新列表与原表对照。',
            ),
            ...recipe.math.map(
              (expr, i) =>
                '**' +
                compare(i) +
                '**\n\n$$\n' +
                expr +
                '\\quad\\longrightarrow\\quad ' +
                comparison.rows[i]![1].toFixed(comparison.precision) +
                (comparison.unit === '%' ? '\\%' : comparison.unit === '×' ? '\\times' : '') +
                '\n$$',
            ),
          ),
        ]
      : []),
    ...(task
      ? [
          md(
            'chart-question',
            '### ' + t('Read the chart', '读图练习'),
            prose(task.find),
            '**' + prose(task.ask) + '**',
            compare(task.pair[0]) + ' → ' + compare(task.pair[1]),
            t(
              'Try these row numbers in the next cell, then check your answer below.',
              '把这两个行号填到下一个单元里运行，再核对下面的答案。',
            ),
          ),
        ]
      : []),
    code('evidence-pair', evidenceProgram(r, locale)),
    ...(task
      ? [
          md(
            'chart-solution',
            '### ' + t('Check the calculation', '验算'),
            compare(task.pair[0]) +
              ' → ' +
              compare(task.pair[1]) +
              (task.unit ? ' · ' + prose(task.unit) : ''),
            '$$\n' + task.tex + '\n$$',
            prose(task.why),
          ),
        ]
      : []),
    md(
      'reading-results',
      '### ' + t('Interpreting the comparison', '如何理解对比结果'),
      t('The interpretation below refers to the original rows.', '以下解读对应原始对照。'),
      prose(r.interpretation[locale]),
      prose(r.caveat[locale]),
      source + ' · ' + prose(r.locations[locale]),
    ),
    md(
      'evidence-links',
      '### ' + t('Check the findings in the paper', '回到原文核对'),
      ...trail,
      '### ' + t('Where to start', '从哪里读起'),
      ...text.read.map((v) => '**' + prose(placeIn(locale, v.at)) + '** · ' + prose(v.why)),
    ),
    md(
      'claim-choice',
      '### ' + claim.title,
      prose(claim.hint),
      '**A** · ' + prose(claim.choices[0]!),
      '**B** · ' + prose(claim.choices[1]!),
    ),
    md('questions', '## 4 · ' + t('Check your understanding', '自测'), checks),
    md(
      'answers',
      '### ' + t('Worked answers', '答案与理由'),
      '**' + claim.answer + ' · ' + (claim.target ? 'B' : 'A') + '** ' + prose(claim.reason),
      answers,
    ),
    md(
      'path-answer',
      '### ' + prose(step.goal[locale]),
      prose(solution.answer[locale]),
      solution.math ? '$$\n' + solution.math + '\n$$' : '',
    ),
    md(
      'reading',
      '## 5 · ' + t('Read alongside', '对照阅读'),
      '[' + prose(r.next.title) + '](<' + r.next.url + '>) · ' + prose(r.next.where[locale]),
      prose(r.next.lesson[locale]),
      t(
        'AI Wiki · AI-assisted authoring and self-check. Check factual claims against the linked sources.',
        'AI Wiki · AI 编写与自查。请对照所列来源核验事实。',
      ),
      t(
        'Guide text under CC BY-SA 4.0. Example code under the MIT license.',
        '导读正文采用 CC BY-SA 4.0 许可，示例代码采用 MIT 许可。',
      ),
    ),
    md(
      'sequence',
      '## ' + (next ? t('Read next', '接着读') : t('Put the ideas together', '把几篇论文串起来')),
      next
        ? '**' + prose(next.alias[locale]) + '** · ' + prose(next.id + '.ipynb')
        : prose(sequence.mission[locale]),
      next
        ? prose(next.goal[locale])
        : '**' + t('One approach', '一种解法') + '** ' + prose(sequence.answer[locale]),
    ),
    md(
      'license',
      t('## License', '## 许可'),
      '[AI Wiki](https://github.com/Horace-Maxwell/AI-Wiki) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)',
      '```text\n' + license + '\n```',
    ),
  ];
  return {
    nbformat: 4,
    nbformat_minor: 5,
    metadata: {
      kernelspec: { name: 'python3', display_name: 'Python 3', language: 'python' },
      language_info: { name: 'python' },
      aiwiki: { paper: p.id, locale, studio, sequence: sequence.id, step: index + 1 },
    },
    cells,
  };
}
