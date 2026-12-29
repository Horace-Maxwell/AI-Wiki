/** Verify the portable guide outputs. Only execute the code compiled from the
 * checked-in input definitions. Compare built downloads in --dist mode first.
 * --nbformat uses a separate Python environment with Jupyter nbformat installed. */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import sharp from 'sharp';
import papers from '../src/data/papers.json' with { type: 'json' };
import { paperNotebook } from '../src/lib/paper-notebook.ts';
import { paperFormula } from '../src/lib/paper-formula.ts';
import { reviewFor } from '../src/data/research/index.ts';
import { demoFor } from '../src/data/paper-experiments.ts';
import { stepSolutions } from '../src/data/paper-solutions/index.ts';
import { sequenceFor } from '../src/data/paper-sequences.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { evidenceChecks } from '../src/data/paper-evidence/index.ts';
import { equationKeys } from '../src/data/paper-keys/index.ts';
import { claimFor } from '../src/lib/paper-claim.ts';
import { chartRecipes } from '../src/data/paper-chart-recipes.ts';
import { chartQuestion } from '../src/lib/paper-chart-question.ts';
import { chartSources } from '../src/lib/paper-chart-pages.ts';
import { contrast } from '../src/lib/research-comparison.ts';
import { comparisonFrame } from '../src/lib/paper-frame.ts';
import { derivation, evidenceTrail } from '../src/lib/paper-portable.ts';
import katex from 'katex';
import { preparePrediction } from '../src/lib/paper-prediction.ts';

const built = process.argv.includes('--dist');
const schema = process.argv.includes('--nbformat');
const list = [];
let equations = 0,
  locators = 0,
  comparisons = 0,
  diagrams = 0,
  sketches = 0,
  details = 0;
assert.equal(new Set(papers.map((p) => p.id)).size, 200);
for (const paper of papers) {
  const { id } = paper;
  const r = reviewFor.get(id);
  const task = predictions[id];
  const byKey = new Map();
  for (const locale of ['en', 'zh']) {
    const compiled = await paperNotebook(paper, locale);
    const book = built
      ? JSON.parse(readFileSync(`dist/${locale}/examples/papers/${id}.ipynb`, 'utf8'))
      : compiled;
    if (built) assert.deepEqual(book, compiled, id + ' stale download');
    assert.equal(book.nbformat, 4);
    assert.equal(book.nbformat_minor, 5);
    const map = new Map(book.cells.map((c) => [c.id, c]));
    assert.equal(map.size, book.cells.length);
    const { sequence, index, step } = sequenceFor.get(id);
    assert.equal(book.metadata.aiwiki.sequence, sequence.id);
    assert.equal(book.metadata.aiwiki.step, index + 1);
    const plain = (s) => s.replaceAll('\\\\', '').replace(/\\([*_\[\]])/g, '$1');
    assert.ok(plain(map.get('guide').source).includes(step.goal[locale]), id + ' question');
    const solution = stepSolutions[id];
    const response = map.get('path-answer').source;
    assert.ok(plain(response).includes(solution.answer[locale]), id + ' reasoning');
    if (solution.math) assert.ok(response.includes(solution.math), id + ' equation');
    const next = sequence.reading[index + 1];
    assert.ok(
      plain(map.get('sequence').source).includes(
        next ? next.id + '.ipynb' : sequence.answer[locale],
      ),
      id + ' continuation',
    );
    for (const cell of book.cells) {
      assert.match(cell.id, /^[a-zA-Z0-9_-]{1,64}$/);
      assert.ok(cell.source.trim().length > 10);
      assert.ok(['code', 'markdown'].includes(cell.cell_type));
      if (cell.cell_type === 'code') {
        assert.equal(cell.execution_count, null);
        assert.deepEqual(cell.outputs, []);
        if (cell.id !== 'compare') {
          const actions = cell.source.split('\n').filter((l) => !l.trimStart().startsWith('#'));
          if (locale === 'en') byKey.set(cell.id, actions);
          else assert.deepEqual(actions, byKey.get(cell.id), id + ' translated code');
        }
      }
    }
    const chart = map.get('plot');
    assert.match(chart.source, /attachment:inputs\.png/);
    const png = Buffer.from(chart.attachments['inputs.png']['image/png'], 'base64');
    const info = await sharp(png).metadata();
    assert.equal(info.format, 'png');
    assert.equal(info.width, 1640);
    assert.ok([632, 936].includes(info.height));
    if (info.height === 936) details++;
    diagrams++;
    assert.ok(map.get('mechanism').source.includes(paperFormula(r.formula, locale)));
    for (const [key, en, cn] of equationKeys[id]) {
      assert.ok(
        plain(map.get('mechanism').source).includes(
          '| **' + key + '** | ' + (locale === 'zh' ? cn : en) + ' |',
        ),
        id + ' incomplete formula key',
      );
    }
    assert.ok(map.get('guide').source.includes(r.fullText ?? paper.url));
    assert.ok(map.get('reading').source.includes(r.next.url));
    assert.ok(map.get('license').source.includes('MIT License'));
    for (const section of [
      'guide',
      'predict',
      'plot',
      'mechanism',
      'evidence',
      'glossary',
      'evidence-links',
      'reading-results',
      'start-math',
      'then-math',
      'claim-choice',
      'questions',
      'answers',
      'reading',
      'sequence',
      'path-answer',
    ])
      if (locale === 'zh') assert.match(map.get(section).source, /\p{Script=Han}/u);
    const q = preparePrediction(r, demoFor.get(id), task, locale);
    const code = book.cells.filter((c) => c.cell_type === 'code').map((c) => c.source);
    assert.equal(code.length, 4);
    for (const [j, v] of q.values.entries()) {
      const block = map.get(j ? 'then-math' : 'start-math');
      const cell = block.source;
      const figures = [...cell.matchAll(/!\[.+?\]\(attachment:([a-z]+-\d\.png)\)/g)].map(
        (m) => m[1],
      );
      assert.equal(figures.length, 3, id + ' drawing count');
      assert.equal(
        new Set(figures.map((name) => block.attachments[name]['image/png'])).size,
        3,
        id + ' repeated frame',
      );
      for (const [k, row] of q.comparison.entries()) {
        const frame = comparisonFrame(r, demoFor.get(id), locale, v.url, k);
        const text = plain(cell).replaceAll('&lt;', '<').replaceAll('&gt;', '>');
        assert.ok(text.includes(frame.note), id + ' missing caption ' + k);
        if (!r.model)
          assert.ok(
            text.includes(row.label + ' = ' + row.cells[j].text),
            id + ' missing studio value ' + k,
          );
      }
      assert.deepEqual(figures, Object.keys(block.attachments));
      for (const name of figures) {
        const image = Buffer.from(block.attachments[name]['image/png'], 'base64');
        const meta = await sharp(image).metadata();
        assert.equal(meta.format, 'png');
        assert.equal(meta.width, 560);
        assert.equal(meta.height, 280);
        assert.ok(image.length > 380, id + ' drawing bytes');
        sketches++;
      }
      for (const part of derivation(r, demoFor.get(id), locale, v.url)) {
        assert.ok(
          plain(cell).replaceAll('&lt;', '<').replaceAll('&gt;', '>').includes(part.title),
          id + ' arithmetic heading',
        );
        for (const tex of part.equations) {
          assert.ok(cell.includes('$$\n' + tex + '\n$$'), id + ' substitution');
          katex.renderToString(tex, {
            displayMode: true,
            throwOnError: true,
            strict: 'error',
            trust: false,
          });
          equations++;
        }
      }
    }
    const claim = claimFor(id, evidenceChecks[id], locale);
    const question = plain(map.get('claim-choice').source);
    for (const line of claim.choices) assert.ok(question.includes(line), id + ' inference options');
    assert.ok(plain(map.get('answers').source).includes(claim.reason), id + ' inference reasoning');
    assert.ok(
      map.get('answers').source.includes(' · ' + (claim.target ? 'B' : 'A') + '**'),
      id + ' inference answer',
    );
    const notes = map.get('evidence-links').source;
    for (const entry of evidenceTrail(paper, locale)) {
      assert.ok(notes.includes(entry.primary.href), id + ' paper locator');
      if (entry.other) assert.ok(notes.includes(entry.other.href), id + ' reading copy');
      locators++;
    }
    const cited = chartSources(id, r.fullText ?? paper.url, locale);
    const section = map.get('evidence').source;
    assert.equal(
      (section.match(/#page=\d+/g) ?? []).length,
      cited.pages.length,
      id + ' chart locations',
    );
    for (const c of cited.pages)
      assert.ok(section.includes('[' + c.label + '](<' + c.href + '>)'), id + ' chart page');
    if (cited.note) assert.ok(plain(section).includes(cited.note), id + ' chart conversion');
    const exercise = chartQuestion(r, locale);
    assert.equal(map.has('chart-question'), Boolean(exercise), id);
    assert.equal(map.has('chart-solution'), Boolean(exercise), id);
    if (exercise) {
      const question = map.get('chart-question').source;
      const solution = map.get('chart-solution').source;
      assert.ok(
        plain(question).includes(exercise.find) && plain(question).includes(exercise.ask),
        id,
      );
      for (const row of exercise.rows) {
        assert.ok(plain(question).includes(row.name) && plain(solution).includes(row.name), id);
      }
      assert.ok(plain(solution).includes(exercise.why) && solution.includes(exercise.tex), id);
      katex.renderToString(exercise.tex, { throwOnError: true, strict: 'error', trust: false });
    }
    const plot = r.comparison;
    const recipe = chartRecipes[id];
    assert.equal(Boolean(recipe), plot.kind === 'example', id);
    assert.equal(map.has('row-work'), Boolean(recipe), id);
    if (recipe) {
      const page = map.get('row-work').source;
      assert.ok(plain(page).includes(recipe.why[locale]), id + ' row explanation');
      assert.equal(recipe.math.length, plot.rows.length);
      for (const expr of recipe.math) {
        assert.ok(page.includes(expr), id + ' missing row calculation');
        katex.renderToString(expr, { throwOnError: true, trust: false, strict: 'error' });
      }
      assert.ok(code.at(-1).includes(recipe.code), id + ' missing row code');
    }
    const pairs = plot.rows.flatMap((_, a) =>
      plot.rows.map((_, b) => [a + 1, b + 1, contrast(plot, a, b)]),
    );
    comparisons += pairs.length;
    list.push({
      id,
      locale,
      code,
      expect: q.values.map((v) => v.value),
      direction: q.direction,
      rows: plot.rows.map(([, n]) => Math.round(n * 10 ** plot.precision)),
      gap: contrast(plot, ...plot.pair),
      pairs,
    });
  }
}
const driver = String.raw`
import ast, contextlib, io, json, math, sys, pathlib
if 'verify-format' in sys.argv:
    import nbformat
total=0
for row in json.load(sys.stdin):
    scope={}
    name=row['id']
    if 'verify-format' in sys.argv:
        source=pathlib.Path('dist')/row['locale']/'examples'/'papers'/(name+'.ipynb')
        nbformat.validate(json.loads(source.read_bytes()))
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream):
        for cell in row['code']:
            tree=ast.parse(cell)
            allowed={'exp','floor','ceil','log','log2','sqrt','comb','radians','sin','cos','pi','isclose'}
            for node in ast.walk(tree):
                assert not isinstance(node,(ast.Import,ast.Attribute,ast.ClassDef,ast.FunctionDef)),name
                if isinstance(node,ast.ImportFrom):
                    assert node.module=='math' and all(v.name in allowed for v in node.names),name
                if isinstance(node,ast.Call):
                    assert isinstance(node.func,ast.Name) and node.func.id in allowed|{'min','max','sum','abs','range','len','format','print','round'},name
            exec(compile(tree,name,'exec'),scope)
            total+=1
    a,b=(scope[x] for x in ('start_result','then_result'))
    for x,y in zip([a,b],row['expect']):
        assert math.isclose(x,y,rel_tol=6e-7,abs_tol=1e-12),(name,x,y)
    assert len(stream.getvalue().splitlines())==8, name
    assert scope['last_place']==row['rows'],(name,scope['last_place'],row['rows'])
    assert scope['difference']==row['gap'],name
    for arow,brow,expected_delta in row['pairs']:
        sample=row['code'][-1]
        program='\n'.join('reference_row = '+str(arow) if s.startswith('reference_row =') else
                          'comparison_row = '+str(brow) if s.startswith('comparison_row =') else s
                          for s in sample.splitlines())
        test={}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(program,name,'exec'),test)
        assert test['difference']==expected_delta,(name,arow,brow,test['difference'],expected_delta)
    language = (('Same within rounding','Higher','Lower') if row['locale']=='en' else ('舍入精度内不变','升高','降低'))
    expected=language[['same','up','down'].index(row['direction'])]
    assert scope['change']==expected, (name,scope['change'],expected)
print(total,'executed cells,',total//4,'answers matched the browser model')
if 'verify-format' in sys.argv:
    print('nbformat',nbformat.__version__, 'verified the files in dist')
`;
if (schema) assert.ok(built, 'Use --dist with --nbformat.');
execFileSync(
  process.env.NOTEBOOK_PYTHON || 'python3',
  ['-I', ...(schema ? [] : ['-S']), '-c', driver, ...(schema ? ['verify-format'] : [])],
  { input: JSON.stringify(list), stdio: ['pipe', 'inherit', 'inherit'] },
);
console.log(
  equations,
  'worked equation blocks,',
  locators,
  'linked claims and limits,',
  comparisons,
  'row comparisons',
);
console.log(
  sketches,
  'embedded diagrams,',
  diagrams,
  'input plots,',
  details,
  'with a separate magnified view',
);
