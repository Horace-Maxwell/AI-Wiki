/** Run the actual solved cells from both locales. Check the starter, too:
 * an untouched exercise must not earn an output match. No live services. */
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { practiceProgram } from './practice-program.mjs';
import { practiceCoach } from '../src/data/practice-coach';
import { compareRun } from '../src/lib/practice-feedback';
import { lessonOrder } from '../src/data/lessons';
import assert from 'node:assert/strict';

const names = lessonOrder.map((r) => r.lesson.id).filter((id) => id !== 'what-ai-does');
assert.deepEqual(Object.keys(practiceCoach).sort(), [...names].sort());
const cells = names.flatMap((lesson) =>
  (['en', 'zh'] as const).map((locale) => {
    const raw = readFileSync('src/content/lessons/' + locale + '/' + lesson + '.mdx', 'utf8');
    const { starter, solution } = practiceProgram(raw, lesson, locale);
    return { lesson, locale, starter, solution };
  }),
);
const program = String.raw`
import io,json,contextlib,sys
def run(body):
    stream=io.StringIO()
    try:
        with contextlib.redirect_stdout(stream):
            exec(body, {})
        return stream.getvalue(), ''
    except Exception as exc:
        return stream.getvalue(), str(exc)
payload=json.load(sys.stdin)
json.dump([run(src) for src in payload],sys.stdout)
`;
const py = spawnSync('python3', ['-c', program], {
  input: JSON.stringify(cells.flatMap((c) => [c.starter, c.solution])),
  timeout: 60000,
  encoding: 'utf8',
});
if (py.status !== 0) throw Error(py.stderr || py.error?.message);
const results = JSON.parse(py.stdout) as [string, string][];
assert.equal(results.length, 2 * cells.length);
for (const [i, { lesson, locale }] of cells.entries()) {
  const meta = practiceCoach[lesson]![locale];
  const name = locale + '/' + lesson;
  const [base, issue] = results[2 * i]!;
  const [answer, error] = results[2 * i + 1]!;
  assert.equal(issue, '', name + ' starter');
  assert.notEqual(compareRun(meta, base).state, 'match', name + ' unfinished');
  assert.equal(error, '', name + ' solution error');
  assert.equal(
    compareRun(meta, answer).state,
    'match',
    name + ' expected ' + meta.expected + ', got ' + answer,
  );
  if (locale === 'zh' && lesson !== 'decisions')
    assert.equal(answer, results[2 * i - 1]![0], name + ' languages');
}
console.log(
  names.length +
    ' exercises, ' +
    cells.length +
    ' starters and ' +
    cells.length +
    ' solutions verified in Python',
);
