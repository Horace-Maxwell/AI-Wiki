import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import katex from 'katex';
import type { Review } from '../../data/research/review';
import type { Locale, PaperGuide } from '../types';
import { demoFor } from '../../data/paper-experiments';
import { sequenceFor } from '../../data/paper-sequences';
import { stepSolutions } from '../../data/paper-solutions';
import { reviewFor } from '../../data/research';
import { predictions } from '../../data/paper-predictions';
import { paperLens } from '../../data/paper-visuals';
import { equationNotes } from '../../data/paper-lines';
import { sourceById } from '../../data/sources';
import { PaperKey } from '../../components/studio/PaperKey';
import { equationKeys } from '../../data/paper-keys';
import { PaperClaim } from '../../components/studio/PaperClaim';
import { evidenceChecks } from '../../data/paper-evidence';
import RunComparison, { CompareButton } from '../../components/studio/RunComparison';
import { Picture } from '../../components/studio/PaperVisual';
import { traceMath, traceValue } from '../paper-trace';
import { evidenceRows, evidenceTrail } from '../paper-portable';
import { placeIn } from '../paper-location';
import { paperFormula } from '../paper-formula';
import { paperStart } from '../paper-equations';
import { WorkedStudio } from './StudioSession';
import { paperProgram } from '../paper-python';
import { recipes } from '../../data/paper-python';
import { makePlot } from '../change-plot';
import { pct, plotLabel } from '../plot-label';
import { preparePrediction } from '../paper-prediction';
import { PaperRows } from '../../components/studio/PaperRows';
import { chartWork } from '../paper-chart-work';
import { chartQuestion } from '../paper-chart-question';
import { ChartQuestionPanel } from '../../components/studio/ChartQuestionPanel';
import { chartSources } from '../paper-chart-pages';
import { escapeText as h, localeWords, layout, bibliography } from './layout';

function display(tex: string, lang: Locale) {
  const markup = katex.renderToString(tex, {
    displayMode: true,
    strict: 'error',
    output: 'htmlAndMathml',
    trust: false,
    throwOnError: true,
  });
  return `<div class="math" dir="ltr" tabindex="0" role="group" aria-label="${lang === 'en' ? 'Equation' : '公式'}">${markup}</div>`;
}
type Case = { input: string; out: string; work: string; program?: string };
function stepsFor(p: PaperGuide, lang: Locale) {
  const r = reviewFor.get(p.id)!,
    m = r.model;
  if (m) {
    const lens = paperLens(p.id, lang)!;
    return m.rows.map((row, i) => ({
      input: traceValue(row[0]!),
      out: traceValue(row[3]!),
      program: paperProgram(m, recipes[p.id]!, i, lang),
      work: m.steps
        .map(({ label }, k) => {
          const figure = renderToStaticMarkup(
            createElement(Picture, { lens, row, step: k, locale: lang }),
          );
          return `<section><h3>${k + 1} · ${h(label[lang])}</h3>${figure}${display(traceMath(m, k, i), lang)}</section>`;
        })
        .join(''),
    }));
  }
  const demo = demoFor.get(p.id)!;
  const initial = paperStart(demo);
  // Use the first block for all widths in the tiled attention exercise.
  const focus = demo.kind === 'flash' ? 0 : initial.focus;
  const { metric, points } = makePlot(demo, initial.mode, focus);
  return points.map(({ x, y }) => ({
    input: traceValue(x),
    out: metric.unit === 'probability' ? pct(y) : plotLabel(y),
    work: '',
  }));
}

function lab(p: PaperGuide, lang: Locale, q: ReturnType<typeof preparePrediction>) {
  const t = localeWords(lang);
  const rows: Case[] = stepsFor(p, lang);
  const indices = q.values.map((v) => rows.findIndex((row) => row.input === v.x.replace('−', '-')));
  if (indices.some((i) => i < 0)) throw Error('Missing offline setting for ' + p.id);
  const [a, b] = indices as [number, number];
  const demo = demoFor.get(p.id);
  let studio = '';
  if (demo) {
    const state = paperStart(demo);
    state.value = Number((demo.min + a * demo.step).toFixed(9));
    if (demo.kind === 'flash') state.focus = 0;
    const content = renderToStaticMarkup(createElement(WorkedStudio, { demo, lang, state }));
    studio = `<div data-studio="${h(p.id)}">${content}</div>`;
  }
  const phases = reviewFor.get(p.id)!.model
    ? t('Follow the three steps', '分三步算一遍')
    : t('Follow the numbers', '逐步代入');
  // The selectable cases are actual model rows. The starting case stays readable
  // as HTML when file scripts are disabled. No formulas are evaluated as code.
  const work = rows
    .map(
      (row, i) =>
        `<div data-case="${i}" data-input="${h(row.input)}" data-out="${h(row.out)}"${row.program ? ` data-py="${h(row.program)}"` : ''} ${i === a ? '' : 'hidden'}>${row.work}</div>`,
    )
    .join('');
  const names = [t('Start', '先'), t('Then', '后')];
  return `<section class="lab" id="try" data-slug="${h(p.id)}">
   <div class="kicker">${t('Teaching example', '教学算例')}</div>
   <h2>${h(q.prompt)}</h2>
   <p><strong>${h(q.input)}</strong> &nbsp; ${h(q.values[0]!.x)} → ${h(q.values[1]!.x)}</p>
   <p>${t('Predict the change in', '预测变化方向')} <b>${h(q.output)}</b></p>
   <div class="choices" hidden>${[
     ['up', '↗ ' + t('Higher', '升高')],
     ['same', '= ' + t('Same', '不变')],
     ['down', '↘ ' + t('Lower', '降低')],
   ]
     .map(([k, v]) => `<button type="button" data-guess="${k}" aria-pressed="false">${v}</button>`)
     .join('')}</div>
   <p id="feedback" role="status"></p>
   <details id="result" data-correct="${q.direction}">
    <summary>${t('Reveal the comparison', '展开对照结果')}</summary>
    <table><thead><tr><th scope="col">${t('Step', '步骤')}</th>${q.values.map((v, j) => `<th scope="col">${names[j]} · ${h(v.x)}</th>`).join('')}</tr></thead>
      <tbody>${q.comparison.map((z) => `<tr><th scope="row">${h(z.label)}</th>${z.cells.map((c) => `<td>${h(c.text)}</td>`).join('')}</tr>`).join('')}</tbody>
    </table>
    <p>${h(q.why)}</p>
    ${renderToStaticMarkup(createElement(CompareButton, { locale: lang }))}
   </details>
   ${renderToStaticMarkup(createElement(RunComparison, { locale: lang, review: reviewFor.get(p.id)!, demo, model: q, offline: true }))}
   <h2>${phases}</h2>
   ${reviewFor.get(p.id)!.model ? `<p>${h(reviewFor.get(p.id)!.model!.note[lang])}</p>` : ''}
   ${demo ? `<p>${h(makePlot(demo, 0, demo.kind === 'flash' ? 0 : paperStart(demo).focus).metric.prompt[Number(lang === 'zh')]!)}</p>` : ''}
   <div class="dial" hidden>
     <div id="variants"></div>
     <label for="case">${h(q.input)}</label>
     <div class="case-buttons">
       <button type="button" data-go="${a}">${names[0]}</button>
       <input type="range" id="case" min="0" step="1" max="${rows.length - 1}" value="${a}">
       <button type="button" data-go="${b}">${names[1]}</button>
     </div>
     <button type="button" id="revert">${t('Reset to the prediction', '恢复预测题的设置')}</button>
   </div>
   <p class="result-line" role="status"><span>${h(q.input)} <b id="in">${h(rows[a]!.input)}</b></span><span>${h(q.output)} <b id="out">${h(rows[a]!.out)}</b></span></p>
   <div class="case-list">${work}${studio}</div>
   <details id="current-code" hidden><summary>${t('Python for this setting', '当前设置的 Python 代码')}</summary>
     <p>${t('Run this example locally with Python 3. The code follows the controls above.', '用 Python 3 在本地运行。调整上方参数，代码会同步更新。')}</p>
     <p><a id="save-current" download>${t('Download this example', '下载这个算例')} · .py</a></p>
     <pre dir="ltr" tabindex="0"><code></code></pre>
   </details>
   <details id="curve">
     <summary>${t('All inputs at the original settings', '初始条件下的全部输入')}</summary>
     <img alt="${h(q.input)} · ${h(q.output)}" width="820" src="../plots/${p.id}.png">
     <p>${t('Horizontal', '横轴')} · ${h(q.input)}　${t('Vertical', '纵轴')} · ${h(q.output)}${q.values[0]!.y.endsWith('%') ? ' (%)' : ''}</p>
     <p>${t('Blue circle', '蓝色圆圈')} ${names[0]} · ${h(q.values[0]!.x)} → ${h(q.values[0]!.y)}　${t('Orange square', '橙色方块')} ${names[1]} · ${h(q.values[1]!.x)} → ${h(q.values[1]!.y)}</p>
     <p class="sub">${t('Each point represents a tested input. Where the two settings are close, the lower panel magnifies both axes.', '每个点都是一次试算。两个设置靠得很近时，附图会放大横纵两轴。')}</p>
     <details><summary>${t('Values in the chart', '查看数据表')}</summary><table><thead><tr><th scope="col">${h(q.input)}</th><th scope="col">${h(q.output)}</th></tr></thead>
       <tbody>${rows.map((v) => `<tr><th scope="row">${h(v.input)}</th><td>${h(v.out)}</td></tr>`).join('')}</tbody></table></details>
   </details>
 </section>`;
}

function comparison(proof: Review['comparison'], lang: Locale) {
  const t = localeWords(lang);
  const { key, direction, rows } = evidenceRows(proof, lang);
  const menu = (id: string, title: string) =>
    `<label>${title}<select id="${id}">${rows.map((r) => `<option value="${r.i}">${r.i + 1} · ${h(r.name)}</option>`).join('')}</select></label>`;
  return `<div class="kicker">${h(key)}</div>
 <h3>${h(proof.title[lang])}</h3>
 <p>${h(proof.metric[lang])} · ${direction}</p>
 <figure data-evidence="${h(JSON.stringify(proof))}" hidden>
 <div class="compare-select">
   ${menu('basis', t('Reference', '基准项'))}
   <button type="button" id="exchange" aria-label="${t('Swap rows', '交换两行')}">⇄</button>
   ${menu('versus', t('Compare', '对比项'))}
 </div>
 <div class="bands">${rows
   .map(
     (r) => `<div data-band>
   <div><span>${r.i + 1} · ${h(r.name)} <em></em></span><strong>${h(r.printed + proof.unit)}</strong></div>
   <div class="bench" aria-hidden="true"><i></i></div></div>`,
   )
   .join('')}
   <div class="axis"><span id="from"></span><span id="until"></span></div>
 </div>
 <div class="plot-tools"><small id="axis-note"></small><button id="magnify" type="button" hidden>${t('Zoom to points', '放大看点位')}</button>
 <button id="restore" type="button">${t('Reset', '重置')}</button></div>
 <figcaption id="difference" aria-live="polite" aria-atomic="true"></figcaption>
 </figure>
 <details class="proof-data">
 <summary>${t('Compare the original rows', '核对原始数据表')}</summary>
 <table><thead><tr><th scope="col">${t('Setting', '条件')}</th><th scope="col">${h(proof.metric[lang])}</th></tr></thead>
 <tbody>${rows.map((r) => `<tr><th scope="row">${r.i + 1} · ${h(r.name)}</th><td>${r.printed}${h(proof.unit)}</td></tr>`).join('')}</tbody></table>
 </details>
 <small>${h(proof.at[lang])}</small>`;
}

export function guide(p: PaperGuide, lang: Locale, program: string) {
  const t = localeWords(lang),
    r = reviewFor.get(p.id)!,
    text = p[lang];
  const q = preparePrediction(r, demoFor.get(p.id), predictions[p.id]!, lang);
  const { step, index, sequence } = sequenceFor.get(p.id)!;
  const solution = stepSolutions[p.id]!;
  const route = '../' + t('index', 'zh') + '.html#route-' + sequence.id;
  const previous = sequence.reading[index - 1],
    next = sequence.reading[index + 1];
  const proof = r.comparison;
  const original = r.fullText ?? p.url;
  const calc = chartWork(r, lang);
  const task = chartQuestion(r, lang);
  const cited = chartSources(p.id, original, lang);
  const ask = (prompt: string, answer: string) =>
    `<details><summary>${h(prompt)}</summary><p>${h(answer)}</p></details>`;
  const info = `<article>
   <div class="kicker">${p.venue.includes(String(p.year)) ? '' : p.year + ' · '}${h(p.venue)}</div>
   <h1 lang="en">${h(p.title)}</h1>
   <p class="sub">${h(sourceById.get(p.source)?.authors ?? '')}</p>
   <p><a href="${route}">${h(sequence.label[lang])} · ${index + 1} / ${sequence.reading.length}</a></p>
   <p class="lead">${h(text.one)}</p>
   <p>${h(text.like)}</p>
   <nav class="sections" aria-label="${t('In this guide', '本篇导读')}">
     <a href="#try">${t('Try it', '试一试')}</a><a href="#method">${t('Math', '公式')}</a><a href="#evidence">${t('Evidence', '证据')}</a><a href="#code">Python</a><a href="#check">${t('Questions', '自测')}</a>
   </nav>
   <details><summary>${t('Key terms', '术语')}</summary><dl>${text.words.map((w) => `<dt>${h(w.term)}</dt><dd>${h(w.means)}</dd>`).join('')}</dl></details>
   ${lab(p, lang, q)}
   <section id="method">
    <h2>${h(r.question[lang])}</h2>
    <p>${h(text.stuck)}</p><p>${h(text.idea)}</p>
    <p>${h(r.baseline[lang])}</p><p>${h(r.mechanism[lang])}</p>
    ${display(paperFormula(r.formula, lang), lang)}
    <ol>${equationNotes[p.id]![lang].map((line) => `<li>${h(line)}</li>`).join('')}</ol>
    ${renderToStaticMarkup(createElement(PaperKey, { entries: equationKeys[p.id]!, locale: lang }))}
    <p>${h(r.walk[lang])}</p>
   </section>
   <section id="evidence">
    <h2>${t('Read the evidence', '核对证据')}</h2>
    <p>${h(r.experiment[lang])}</p>
    ${comparison(proof, lang)}
    ${cited.note ? '<p>' + h(cited.note) + '</p>' : ''}
    ${cited.pages.length ? '<p class="chart-pages">' + t('Check the source', '回查原文') + ' · ' + cited.pages.map((v) => bibliography(v.href, v.label)).join(' · ') + '</p>' : ''}
    ${task ? renderToStaticMarkup(createElement(ChartQuestionPanel, { task, pair: proof.pair, locale: lang, offline: true })) : ''}
    ${calc ? renderToStaticMarkup(createElement(PaperRows, { calc, plot: proof, pair: proof.pair, locale: lang, offline: true })) : ''}
    <h3>${t('Reading the original comparison', '怎样理解原始对照')}</h3>
    <p>${h(r.interpretation[lang])}</p>
    <p>${h(r.caveat[lang])}</p>
    ${renderToStaticMarkup(createElement(PaperClaim, { id: p.id, locale: lang, task: evidenceChecks[p.id]! }))}
    <h3>${t('Check the original', '回到原文')}</h3>
    <p>${bibliography(original, r.edition)}</p>
    <p>${h(r.locations[lang])}</p>
    <ol>${evidenceTrail(p, lang)
      .map(({ claim, limit, primary, other }) => {
        return `<li>${limit ? '<b>' + t('Limit', '适用范围') + ' · </b>' : ''}${h(claim)} <small>${bibliography(primary.href, primary.label)}${other ? ' · ' + bibliography(other.href, other.label) : ''}</small></li>`;
      })
      .join('')}</ol>
    <details><summary>${t('Where to start in the paper', '从原文哪里读起')}</summary>
      ${text.read.map((v) => `<p><strong>${h(placeIn(lang, v.at))}</strong> · ${h(v.why)}</p>`).join('')}
    </details>
    <h3>${t('Read alongside', '对照阅读')}</h3>
    <p>${bibliography(r.next.url, r.next.title)} · ${h(r.next.where[lang])}</p>
    <p>${h(r.next.lesson[lang])}</p>
   </section>
   <section id="code">
     <h2>${t('Run both inputs in Python', '用 Python 对照两次输入')}</h2>
     <p>${t('These files use the two original prediction settings. Open the notebook in Jupyter, or run the program with Python 3. Moving the slider leaves both files intact.', '文件沿用预测题的两个初始设置。用 Jupyter 打开笔记本，或用 Python 3 运行程序。移动滑块不会改写这两份文件。')}</p>
     <p class="files"><a download href="${p.id}.ipynb">Jupyter · .ipynb</a><a download href="${p.id}.py">Python · .py</a></p>
     <details><summary>${t('Read the code', '阅读代码')}</summary><pre dir="ltr" tabindex="0"><code>${h(program)}</code></pre></details>
   </section>
   <section id="check">
     <h2>${t('Check your reasoning', '检验思路')}</h2>
     ${r.checks.map(([question, answer]) => ask(question[lang], answer[lang])).join('')}
     <details id="path-answer"><summary>${h(step.goal[lang])}</summary>
       <p>${h(solution.answer[lang])}</p>${solution.math ? display(solution.math, lang) : ''}
     </details>
     ${!next ? '<h3>' + t('Put the ideas together', '把几篇论文串起来') + '</h3>' + ask(sequence.mission[lang], sequence.answer[lang]) : ''}
   </section>
   <nav class="out" aria-label="${t('Reading path', '串读路线')}">
    ${previous ? `<a href="${previous.id}.html">← ${h(previous.alias[lang])}</a>` : ''}
    <a href="${route}">${t('All steps', '全部步骤')}</a>
    ${next ? `<a href="${next.id}.html">${h(next.alias[lang])} →</a>` : ''}
   </nav>
 </article>`;
  return layout(lang, info, p);
}
