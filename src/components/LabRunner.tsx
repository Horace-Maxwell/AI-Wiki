import { withReadyControls } from './withReadyControls';
import { lazy, Suspense, useState, useEffect, useMemo, useRef } from 'react';
import {
  FlaskConical,
  RotateCcw,
  Link2,
  Check,
  Play,
  ChevronRight,
  Lightbulb,
  CheckCircle2,
  CircleDot,
  Copy,
  SlidersHorizontal,
  Pause,
  ChevronLeft,
} from 'lucide-react';
import type { LabDefinition } from '../data/labs';
import type { Locale } from '../lib/types';
import type { ExperimentGuide } from '../data/experiment-guides';
import Formula from './lesson/Formula';
import { MathLine } from './studio/MathLine';
import { labEquations } from '../lib/lab-equations';
import { runLab } from '../lib/lab-engine';
import {
  atStart,
  fmt,
  term,
  labUrl,
  readFrame,
  readUrl,
  defaultInspect,
  sweep,
  type Frame,
  type Display,
} from '../lib/experiment-inspect';
import { labPython } from '../lib/experiment-python';
import { Playback, Milestones } from './studio/ExperimentSteps';
import { useLocaleCarry } from './studio/useLocaleCarry';
import Experiment from './experiments/Experiment';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';
import '../styles/experiments.css';
const PythonCell = lazy(() => import('./PythonCell'));
function Table({ id, r, t, zh, b, pick, set, inspect, a }: Display) {
  if (!r.matrix) return null;
  const attention = id === 'attention',
    conv = id === 'convolution',
    q = id === 'qlearning';
  const tag = (s: string) => term(s, zh);
  const max = Math.max(1e-14, ...r.matrix.flat().map(Math.abs));
  const scale = (v: number) => {
    const amount = Math.round((Math.abs(v) / max) * 95);
    return {
      background:
        v < 0
          ? `hsl(28 95% ${97 - amount * 0.62}%)`
          : `hsl(${219 + amount * 0.3} 91% ${97 - amount * 0.49}%)`,
      color: amount > (v < 0 ? 85 : 67) ? 'white' : '#051b46',
    };
  };
  return (
    <div className="xl-values">
      <table className="lab-matrix">
        <caption>
          {attention
            ? t('Attention weights', '注意力权重')
            : conv
              ? t('Select an output pixel', '选择输出像素')
              : q
                ? t('Best Q at each state', '各状态的最大 Q')
                : t('Computed values', '计算结果')}
        </caption>
        {r.columnLabels && (
          <thead>
            <tr>
              {r.rowLabels && <td />}
              {r.columnLabels.map((c, i) => (
                <th scope="col" key={i}>
                  {tag(c)}
                </th>
              ))}
            </tr>
          </thead>
        )}
        <tbody>
          {r.matrix.map((row, i) => (
            <tr key={i} data-query={attention && b === i}>
              {r.rowLabels && <th scope="row">{tag(r.rowLabels[i]!)}</th>}
              {row.map((v, j) => {
                const location = conv || q ? i * row.length + j : j;
                const name =
                  tag(r.rowLabels?.[i] ?? String(i + 1)) +
                  ' · ' +
                  tag(r.columnLabels?.[j] ?? String(j + 1));
                return (
                  <td key={j} style={scale(v)}>
                    {attention || conv || q ? (
                      <button
                        type="button"
                        aria-label={name + ' · ' + fmt(v, zh)}
                        aria-pressed={(attention ? i === b : true) && pick === location}
                        onClick={() => {
                          if (attention) set(a, i);
                          inspect(location);
                        }}
                      >
                        {fmt(v, zh, 3)}
                      </button>
                    ) : (
                      fmt(v, zh, 4)
                    )}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
function fullText(s: string, zh: boolean) {
  return zh ? s.replace(/^Input: /, '输入  ').replace(/^Kernel: /, '卷积核  ') : s;
}
function Numbers(props: Display) {
  const { t, zh, r, id } = props;
  const cols = [...(r.points ?? []), ...(r.line ?? [])];
  if (!cols.length && (!r.matrix || ['attention', 'qlearning'].includes(id)) && !r.steps)
    return null;
  return (
    <details className="xl-data">
      <summary>
        <ChevronRight size={20} />
        {t('Inspect the data and calculations', '查看数据和计算过程')}
      </summary>
      {r.matrix && !['convolution', 'attention', 'qlearning'].includes(id) && <Table {...props} />}
      {r.steps && (
        <ol>
          {r.steps.map((s, i) => (
            <li key={i}>{fullText(s, zh)}</li>
          ))}
        </ol>
      )}
      {[r.points, r.line].map(
        (data, index) =>
          data && (
            <div key={index} className="xl-raw">
              <table>
                <caption>
                  {index ? t('Line coordinates', '曲线坐标') : t('Point coordinates', '点坐标')}
                </caption>
                <thead>
                  <tr>
                    <th scope="col">#</th>
                    <th scope="col">x</th>
                    <th scope="col">y</th>
                    <th scope="col">{t('Group', '分组')}</th>
                  </tr>
                </thead>
                <tbody>
                  {data.map((p, i) => (
                    <tr key={i}>
                      <th scope="row">{term(p.label ?? String(i), zh)}</th>
                      <td>{fmt(p.x, zh, 6)}</td>
                      <td>{fmt(p.y, zh, 6)}</td>
                      <td>{p.group ?? '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ),
      )}
    </details>
  );
}
function LabRunner({
  lab,
  locale,
  guidance,
  formula,
}: {
  lab: LabDefinition;
  locale: Locale;
  guidance: ExperimentGuide;
  formula: string;
}) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const { id } = lab;
  const [frame, move] = useState<Frame>(() => atStart(lab));
  const { a, b, stage } = frame;
  // Different JS runtimes round tanh differently in the numerical derivative.
  const [local, ready] = useState(false);
  const [running, play] = useState(false);
  const [cycling, cycle] = useState(false);
  const [feedback, reply] = useState<number>();
  const [compared, pin] = useState<[number, number]>();
  const [share, copied] = useState('');
  const [answer, code] = useState<{ text: string; version: number } | undefined>();
  const [expanded, expand] = useState(false);
  const edit = useRef<HTMLElement>(null);
  const r = useMemo(() => runLab(id, a, b), [id, a, b]);
  const other = useMemo(() => compared && runLab(id, ...compared), [id, compared]);
  const text = guidance.words[locale];
  const lines = useMemo(() => labEquations(id, frame, r), [id, frame, r]);
  const simulation = useMemo(() => sweep(lab, frame, r), [lab, frame, r]);
  useEffect(() => {
    if (!cycling) return;
    if (simulation.at === simulation.n || document.hidden) return cycle(false);
    const pause = () => {
      if (document.hidden) cycle(false);
    };
    const timer = setTimeout(() => {
      if (!document.hidden) move(simulation.next(simulation.at + simulation.stride));
    }, simulation.delay);
    document.addEventListener('visibilitychange', pause);
    return () => {
      document.removeEventListener('visibilitychange', pause);
      clearTimeout(timer);
    };
  }, [cycling, simulation]);
  function stop() {
    play(false);
    cycle(false);
  }
  function change(at: number) {
    stop();
    move(simulation.next(at));
  }
  useEffect(() => {
    ready(true);
    const f = readUrl(lab, location.search);
    if (f) move(f);
  }, [lab]);
  useLocaleCarry(
    'experiment-' + id,
    () => ({ frame, compared, feedback }),
    (val) => {
      const s = val as { frame?: Frame; compared?: [number, number]; feedback?: number };
      const f = readFrame(lab, s?.frame);
      if (!f) return;
      move(f);
      if (
        s.compared &&
        Array.isArray(s.compared) &&
        s.compared.length === 2 &&
        readFrame(lab, { ...f, a: s.compared[0], b: s.compared[1] })
      )
        pin(s.compared);
      if ([0, 1, 2].includes(s.feedback ?? -1)) reply(s.feedback);
    },
  );
  useEffect(() => copied(''), [frame]);
  function set(x: number, y: number, phase = stage) {
    stop();
    move((s) => ({ a: x, b: y, pick: s.pick, stage: phase }));
  }
  function inspect(n: number) {
    stop();
    move((s) => ({ ...s, pick: n }));
  }
  function go(i: number) {
    cycle(false);
    move((s) => ({ ...s, stage: i }));
  }
  function start(x: number, y: number) {
    stop();
    move({ a: x, b: y, pick: defaultInspect(id), stage: 3 });
  }
  const display = { r, zh, t, id, ...frame, inspect, set };
  async function copy() {
    stop();
    const link = new URL(labUrl(locale, id, frame), location.href).href;
    try {
      await navigator.clipboard.writeText(link);
      copied('ok');
    } catch {
      copied(link);
    }
  }
  function run(update = false) {
    stop();
    if (!answer || update)
      code({ text: labPython(id, a, b, zh), version: (answer?.version ?? 0) + 1 });
    expand(true);
    requestAnimationFrame(() => {
      edit.current?.scrollIntoView({ block: 'start' });
      edit.current?.focus({ preventScroll: true });
    });
  }
  const heat = ['attention', 'convolution', 'qlearning'].includes(id);
  return (
    <>
      <div className="tx xl-lab" data-lab={id} data-ready={local}>
        <div className="xl-grid" aria-busy={!local}>
          <div
            className="xl-board"
            data-stage={stage}
            data-playing={running}
            data-cycling={cycling}
          >
            <Experiment {...display} />
            {simulation.n > 0 && (
              <div className="xl-sweep">
                <button
                  type="button"
                  aria-label={t('Previous value', '上一个值')}
                  title={t('Previous value', '上一个值')}
                  disabled={!simulation.at}
                  onClick={() => change(simulation.at - 1)}
                >
                  <ChevronLeft />
                </button>
                <button
                  type="button"
                  className="xl-auto"
                  onClick={() => {
                    play(false);
                    if (!cycling && simulation.at === simulation.n) move(simulation.next(0));
                    cycle(!cycling);
                  }}
                  aria-pressed={cycling}
                >
                  {cycling ? <Pause size={18} /> : <Play size={18} />}
                  {cycling ? t('Pause', '暂停') : t('Animate', '演示')} · {simulation.name[locale]}{' '}
                  <strong>{simulation.label(simulation.at)}</strong>
                </button>
                <button
                  type="button"
                  aria-label={t('Next value', '下一个值')}
                  title={t('Next value', '下一个值')}
                  disabled={simulation.at === simulation.n}
                  onClick={() => change(simulation.at + 1)}
                >
                  <ChevronRight />
                </button>
              </div>
            )}
            <Milestones
              at={stage}
              zh={zh}
              names={text.phases}
              go={(n) => {
                stop();
                go(n);
              }}
            />
            <Playback
              at={stage}
              zh={zh}
              names={text.phases}
              go={go}
              play={(v) => {
                cycle(false);
                play(v);
              }}
              playing={running}
              duration={4300}
            />
          </div>
          <div className="xl-side">
            <div className="xl-settings">
              <h2>
                <SlidersHorizontal size={20} />
                {t('Try it', '动手试试')}
              </h2>
              {[lab.a, lab.b].map((c, i) => (
                <label key={i}>
                  <span>
                    {c.label[locale]}
                    <strong>{fmt(i ? b : a, zh)}</strong>
                  </span>
                  {local ? (
                    <input
                      type="range"
                      min={c.min}
                      max={c.max}
                      step={c.step}
                      value={i ? b : a}
                      aria-label={c.label[locale]}
                      onChange={(e) =>
                        i ? set(a, e.target.valueAsNumber) : set(e.target.valueAsNumber, b)
                      }
                    />
                  ) : (
                    <span aria-hidden="true" className="xl-track" />
                  )}
                </label>
              ))}
              <div className="tx-examples xl-presets">
                {guidance.trials.map(([x, y], i) => (
                  <button
                    key={i}
                    type="button"
                    aria-pressed={a === x && b === y}
                    onClick={() => start(x, y)}
                  >
                    {text.trialNames[i]}
                  </button>
                ))}
                <button
                  type="button"
                  aria-label={t('Reset experiment', '重置实验')}
                  onClick={() => {
                    start(lab.a.value, lab.b.value);
                    pin(undefined);
                    reply(undefined);
                  }}
                >
                  <RotateCcw size={17} />
                  {t('Reset', '重置')}
                </button>
              </div>
            </div>
            {heat && (
              <div className="xl-matrix">
                <Table {...display} />
                <p className="tx-note">
                  {id === 'attention'
                    ? t(
                        'Rows are queries, columns are keys. Pick any cell to trace that contribution.',
                        '行是查询，列是键。点击任意一格，看它贡献了多少。',
                      )
                    : id === 'convolution'
                      ? t(
                          'Each output has its own 3 × 3 input window.',
                          '每个输出都对应一个 3 × 3 输入窗口。',
                        )
                      : t(
                          'Select any state to reveal all four action values.',
                          '任选一个状态，查看四个动作的价值。',
                        )}
                </p>
              </div>
            )}
            <div className="xl-numbers">
              <div className="xl-metrics" aria-live="polite" aria-atomic="true">
                {r.stats.map((s, i) => (
                  <div key={i} className="lab-stat">
                    <span>{s.label[locale]}</span>
                    <strong>
                      {!local && id === 'backprop' && i === 2 && Number(s.value) < 1e-8
                        ? '< 10⁻⁸'
                        : fmt(s.value, zh, 5)}
                    </strong>
                    {other && (
                      <small>
                        {t('Saved', '已记下')} {fmt(other.stats[i]!.value, zh, 5)}
                      </small>
                    )}
                  </div>
                ))}
              </div>
              <div className="xl-pin">
                <button type="button" onClick={() => pin(compared ? undefined : [a, b])}>
                  <Copy size={16} />
                  {compared
                    ? t('Clear comparison', '清除对照')
                    : t('Keep for comparison', '记下本组')}
                </button>
                <button type="button" onClick={copy}>
                  {share === 'ok' ? <Check size={17} /> : <Link2 size={17} />}
                  {share === 'ok' ? t('Copied', '已复制') : t('Copy link', '复制链接')}
                </button>
              </div>
              {compared && (
                <p className="tx-note">
                  {lab.a.label[locale]} {compared[0]} · {lab.b.label[locale]} {compared[1]}
                </p>
              )}
              {share && share !== 'ok' && (
                <input
                  type="text"
                  readOnly
                  value={share}
                  aria-label={t('Experiment link', '实验链接')}
                  onFocus={(e) => e.target.select()}
                />
              )}
            </div>
          </div>
        </div>
        <section id="experiment-math" className="xl-math" tabIndex={-1}>
          <div>
            <h2>
              <FlaskConical size={22} />
              {t('How it works', '计算原理')}
            </h2>
            <p>{text.note}</p>
          </div>
          <div className="xl-tex" dangerouslySetInnerHTML={{ __html: formula }} />
          <button
            type="button"
            className="tx-add"
            aria-expanded={expanded}
            aria-controls="experiment-python"
            disabled={!local}
            onClick={() => run()}
          >
            <Play size={18} />
            {t('Try in Python', '用 Python 试试')}
          </button>
        </section>
        <section
          className="xl-work"
          aria-label={t('Work through this example', '验算当前示例')}
          onFocusCapture={stop}
        >
          <div className="xl-explore">
            <label>
              <b>{simulation.name[locale]}</b>
              <input
                type="range"
                min={0}
                max={simulation.n || 1}
                disabled={!local || !simulation.n}
                step={1}
                value={simulation.at}
                aria-label={zh ? `验算步骤：${simulation.name.zh}` : `Worked example · ${simulation.name.en}`}
                aria-valuetext={simulation.label(simulation.at)}
                onChange={(e) => change(e.currentTarget.valueAsNumber)}
              />
              <output>{simulation.label(simulation.at)}</output>
            </label>
          </div>
          <div className="xl-substitution">
            {lines.map(({ en, zh: cn, rule, value }, i) => (
              <MathLine
                key={id + '-' + i}
                zh={zh}
                compact
                label={zh ? cn : en}
                rule={rule}
                value={value}
              />
            ))}
          </div>
        </section>
        <div className="xl-check" inert={!local}>
          <div>
            <h3>
              <Lightbulb size={23} />
              {t('Make a prediction', '先猜一猜')}
            </h3>
            <p>{text.question}</p>
          </div>
          <div>
            <div className="tx-examples">
              {text.choices.map((c, i) => (
                <button
                  key={i}
                  type="button"
                  aria-pressed={i === feedback}
                  onClick={() => {
                    stop();
                    reply(i);
                  }}
                >
                  {c}
                </button>
              ))}
            </div>
            {feedback !== undefined && (
              <p role="status">
                {feedback === guidance.answer ? <CheckCircle2 /> : <CircleDot />}
                <b>
                  {feedback === guidance.answer
                    ? t('Correct. ', '答对了。')
                    : t('Try again. ', '再试一次。')}
                </b>
                {text.explanation}
              </p>
            )}
          </div>
        </div>
        <p className="tx-note xl-note">
          {r.note[locale].split('$').map((s, i) => (i % 2 ? <Formula key={i} tex={s} /> : s))}
        </p>
        <Numbers {...display} />
      </div>
      <section
        className="xl-code"
        ref={edit}
        id="experiment-python"
        tabIndex={-1}
        hidden={!expanded}
      >
        {answer && (
          <>
            <h2>{lab.title[locale]} · Python</h2>
            <p>
              {t(
                'This code uses the settings you opened it with. Change one number and run it again. The chart keeps its own settings.',
                '代码保留打开时的参数。试着改一个数字再运行。图表使用自己的参数。',
              )}
            </p>
            <div>
              <button type="button" className="button" onClick={() => run(true)}>
                {t('Replace code with current settings', '用当前参数替换代码')}
              </button>
              <button type="button" className="button" onClick={() => expand(false)}>
                {t('Hide editor', '收起编辑器')}
              </button>
            </div>
            <Suspense fallback={<p role="status">{t('Loading editor…', '加载编辑器……')}</p>}>
              <PythonCell
                key={answer.version}
                locale={locale}
                code={answer.text}
                standalone={answer.text.split('\n').length > 26}
              />
            </Suspense>
          </>
        )}
      </section>
    </>
  );
}

export default withReadyControls(LabRunner);
