import { practiceProgram } from './practice-program.mjs';

/** Build-only navigation for the frozen from-zero lessons. All original
 * paragraphs and cell bodies are retained, in order. No browser parsing. */
export function lessonSections(text, path) {
  const match = path.match(/\/content\/lessons\/(zh|en)\/([a-z0-9-]+)\.mdx$/);
  if (!match) return text;
  const [, locale, id] = match;
  const zh = locale === 'zh';
  const imports = [...text.matchAll(/^import .+$/gm)];
  const last = imports.at(-1);
  if (!last) throw new Error('Missing activity imports in ' + id);
  const start = last.index + last[0].length;
  const body = text.slice(start);
  const first = body.match(/^<[A-Z]\w+ client:load [^\n]*?\/>$/m);
  if (!first || first.index !== body.search(/^<[A-Z]\w+ client:/m))
    throw new Error('Missing opening activity in ' + path);
  const intro = body.slice(0, first.index);
  const rest = body.slice(first.index + first[0].length);
  const codeFirst = first[0].startsWith('<PythonCell ');
  const heads = [...rest.matchAll(/^## (.+)$/gm)];
  const exercises = heads.findIndex(
    (m) => m[1] === (zh ? '试一试' : 'Your turn') || m[1] === (zh ? '检查一下' : 'Check yourself'),
  );
  const program = codeFirst ? 1 : heads.findIndex((m) => m[1].includes('Python'));
  if (exercises < 1 || (id !== 'what-ai-does' && (program < 1 || program >= exercises)))
    throw new Error('Check lesson headings in ' + path);
  let i = 0;
  const bodyWithLinks = rest.replace(/^## (.+)$/gm, (line, title) => {
    const index = i++;
    const section =
      index === 0
        ? 'walkthrough'
        : index === program
          ? 'python'
          : index === exercises
            ? 'practice'
            : '';
    const note = /^(An easy mistake|Two easy mistakes|容易[出想]错|两个容易出错)/.test(title);
    const insert =
      section || note
        ? `<div class="lesson-anchor" ${section ? `id="${section}"` : ''} data-kind="${note ? 'pitfall' : section}" aria-hidden="true"></div>\n\n`
        : '';
    return insert + line;
  });
  const transformed = [
    text.slice(0, start),
    "import LessonFrame from '../../../components/lesson/LessonFrame.astro';",
    "import CheckPrediction from '../../../components/lesson/CheckPrediction.astro';",
    '',
    '<details class="activity-setup">',
    '<summary>' + (zh ? '查看题目背景和操作说明' : 'Context and instructions') + '</summary>',
    intro,
    '</details>',
    '',
    first[0],
    '',
    `<CheckPrediction lesson="${id}" locale="${locale}" />`,
    bodyWithLinks,
  ].join('\n');
  let bench = transformed;
  if (id !== 'what-ai-does') {
    const task = practiceProgram(text, id, locale);
    const cut = transformed.indexOf('id="practice"');
    if (cut < 0) throw Error('Practice anchor missing for ' + id);
    const tail = transformed.slice(cut);
    const exercise = tail.match(/^<PythonCell client:load [^\n]*?\/>$/gm);
    if (exercise?.length !== 1) throw Error('Need one practice editor for ' + id);
    const slot = `<PracticeBench client:load locale="${locale}" lesson="${id}" starter={${JSON.stringify(task.starter)}} solution={${JSON.stringify(task.solution)}} />`;
    bench =
      transformed
        .slice(0, cut)
        .replace(
          'import LessonFrame from',
          "import PracticeBench from '../../../components/lesson/PracticeBench';\nimport LessonFrame from",
        ) + tail.replace(exercise[0], () => slot);
  }
  let count = 0;
  const decorated = bench.replace(
    /^<Quiz client:load /gm,
    () => `<Quiz client:load locale="${locale}" reviewKey="${id}-${++count}" `,
  );
  if (count !== 2) throw Error('Check question IDs in ' + id);
  return decorated.replace(/^<([A-Z]\w+) client:load [^\n]*?\/>$/gm, (line, name) => {
    if (name === 'PythonCell' || name === 'Quiz' || name === 'PracticeBench') return line;
    return `<LessonFrame name="${name}" locale="${locale}">\n\n${line}\n\n</LessonFrame>`;
  });
}
