import { memo, useMemo } from 'react';
import { layouts, makeMarks, type Layout, type Mark, type Spot } from '../../lib/classic-ml';
import {
  accuracy,
  classify,
  freshScores,
  methods,
  regionPaths,
  X,
  Y,
  type BoundarySet,
  type Method,
  type Predictor,
} from '../../lib/boundary-study';
import { CircleCheck, RefreshCw } from 'lucide-react';
export const cyan = '#32cfff',
  amber = '#ff9d26';
export const ink = (m: Mark) => (m.side ? cyan : amber);

const profiles = layouts.map((layout) => makeMarks(layout, 5, 48));
export function DotExample({ layout }: { layout: Layout }) {
  return (
    <svg className="ml-example" viewBox="0 0 66 40" aria-hidden="true">
      {profiles[layouts.indexOf(layout)]!.map((m, i) => (
        <circle
          key={i}
          cx={33 + Math.round(m.x * 25)}
          cy={20 - Math.round(m.y * 18)}
          r="2.75"
          fill={m.side ? 'var(--pips)' : '#ff9e12'}
        />
      ))}
    </svg>
  );
}
export const Boundary = memo(function Boundary({
  model,
  size = 80,
}: {
  model: Predictor;
  size?: number;
}) {
  const p = useMemo(() => regionPaths(model, size), [model, size]);
  return (
    <g>
      <g shapeRendering="crispEdges">
        {p.buckets.map(
          (d, i) =>
            d && (
              <path
                key={i}
                fill={i >= 12 ? '#0662f6' : '#c4630d'}
                opacity={0.23 + (i % 12) * 0.035}
                d={d}
              />
            ),
        )}
      </g>
      <path
        className="ml-border"
        d={p.boundary}
        fill="none"
        stroke="white"
        strokeLinecap="round"
        strokeWidth={size === 80 ? 2.4 : 4.3}
      />
    </g>
  );
});
export function MiniPlot({
  model,
  at,
  marks,
}: {
  model: Predictor | undefined;
  at: Spot;
  marks: Mark[];
}) {
  return (
    <svg viewBox="0 0 480 480" className="ml-mini" aria-hidden="true">
      <rect width="480" height="480" fill="#001437" />
      {model && <Boundary model={model} size={40} />}
      {marks.map((m, i) => (
        <circle
          key={i}
          cx={X(m.x)}
          cy={Y(m.y)}
          r="6.9"
          fill={m.test ? '#081f47' : ink(m)}
          stroke={m.test ? ink(m) : 'none'}
          strokeWidth="4"
        />
      ))}
      <circle cx={X(at[0])} cy={Y(at[1])} r="17" fill="none" stroke="white" strokeWidth="5" />
      <circle cx={X(at[0])} cy={Y(at[1])} r="6" fill="white" />
    </svg>
  );
}
type Labels = Record<Method, string>;
export function MiniMethods({
  models,
  at,
  marks,
  held,
  method,
  choose,
  names,
  title,
  zh,
}: {
  models?: BoundarySet;
  at: Spot;
  marks: Mark[];
  held: Mark[];
  method: Method;
  choose: (m: Method) => void;
  names: Labels;
  title: string;
  zh: boolean;
}) {
  return (
    <div className="ml-methods" role="group" aria-label={title}>
      {methods.map((m) => {
        const model = models?.[m];
        const predicted = model ? classify(model, at) : undefined;
        const result = model ? accuracy(model, held) : undefined;
        const caption = result && result.count ? `${result.right} / ${result.count}` : '–';
        return (
          <button
            key={m}
            type="button"
            aria-label={names[m]}
            aria-pressed={m === method}
            onClick={() => choose(m)}
          >
            <MiniPlot model={model} at={at} marks={marks} />
            <span>
              <b>{names[m]}</b>
              <span>
                {zh ? '留出集答对' : 'Held out'} <strong>{caption}</strong>
              </span>
              {predicted !== undefined && (
                <i data-blue={predicted === 1}>
                  {zh ? '此处' : 'Here'} · {predicted ? (zh ? '蓝' : 'blue') : zh ? '橙' : 'orange'}
                </i>
              )}
            </span>
          </button>
        );
      })}
    </div>
  );
}
export function QueryReadout({ model, at, zh }: { model: Predictor; at: Spot; zh: boolean }) {
  const answer = classify(model, at);
  const score = model.decision(at),
    fraction = model.value(at);
  const t = (en: string, cn: string) => (zh ? cn : en);
  const name = {
    line: t('Estimated P(blue)', '预测蓝色概率'),
    near: t('Blue votes', '蓝色票数占比'),
    tree: t('Blue in this leaf', '叶节点中的蓝色占比'),
    margin: t('Signed SVM score', 'SVM 决策分数'),
  };
  return (
    <div className="ml-score" data-blue={!!answer}>
      <b>{name[model.method]}</b>
      {model.method === 'margin' ? (
        <span className="ml-separator">
          <i
            style={{
              left: Math.min(50, fraction * 100) + '%',
              width: Math.abs(0.5 - fraction) * 100 + '%',
            }}
          />
        </span>
      ) : (
        <span>
          <i style={{ width: fraction * 100 + '%' }} />
        </span>
      )}
      <strong>
        {model.method === 'margin'
          ? score.toFixed(3).replace('-', '−')
          : (fraction * 100).toFixed(1) + '%'}
      </strong>
    </div>
  );
}
export function FocusPoint({ at, zh }: { at: Spot; zh: boolean }) {
  const x = X(at[0]),
    y = Y(at[1]);
  const pos = x < 253 ? Math.max(5, Math.min(x + 48, 330)) : x - 171;
  const py = y < 145 ? y + 45 : y - 101;
  const signed = (v: number) => Number(v.toFixed(3)).toString().replace('-', '−');
  return (
    <g className="ml-focus" transform={`translate(${x} ${y})`}>
      <path
        d={`M0 0L${pos - x + (x < 253 ? 15 : 107)} ${py - y + 30}`}
        stroke="#e7f4ff"
        strokeWidth="1.8"
      />
      <g transform={`translate(${pos - x} ${py - y})`}>
        <rect width="122" height="62" rx="11" fill="#05193be8" stroke="#ade5ff" strokeWidth="1.5" />
        <text x="61" y="22" textAnchor="middle">
          {zh ? '查询位置' : 'Query point'}
        </text>
        <text x="61" y="45" textAnchor="middle">
          ({signed(at[0])}, {signed(at[1])})
        </text>
      </g>
      <circle className="ml-ping" r="13" stroke="#effbff" fill="#7dd6ff30" strokeWidth="2.2" />
      <path d="M-22 0H22M0 -22V22" stroke="white" strokeWidth="1.8" />
      <circle r="4" stroke="white" strokeWidth="2" fill="#1050bd" />
    </g>
  );
}
export function FreshEvaluation({
  models,
  layout,
  seed,
  zh,
  held,
  names,
  custom,
  at,
  set,
}: {
  at: number;
  set: (i: number) => void;
  models: BoundarySet;
  layout: Layout;
  seed: number;
  zh: boolean;
  held: Mark[];
  names: Labels;
  custom: boolean;
}) {
  const result = useMemo(
    () => (at > 0 ? freshScores(models, layout, seed, at) : undefined),
    [models, layout, seed, at],
  );
  const line = (r: ReturnType<typeof accuracy>) =>
    r.count ? `${r.right}/${r.count} · ${((100 * r.right) / r.count).toFixed(1)}%` : '—';
  const t = (en: string, cn: string) => (zh ? cn : en);
  return (
    <div className="ml-fresh">
      <h2>{t('Will it work on new dots?', '换一批数据，还能分对吗？')}</h2>
      <p>
        {t(
          'Once you use the held-out dots to pick a setting, their score can be optimistic. Freeze these four fits and test them on 300 new dots.',
          '看过留出集成绩再选择参数，分数可能偏乐观。把四个模型固定下来，用另外 300 个点再测。',
        )}
      </p>
      {custom && (
        <p className="tx-note">
          {t(
            'You edited the dots. The new sample still follows the original generator. It cannot reproduce your edits.',
            '你修改了数据。新样本仍由原始生成器产生，不包括你的改动。',
          )}
        </p>
      )}
      <button type="button" className="tx-add" onClick={() => set(at + 1)}>
        <RefreshCw size={18} />
        {result
          ? t('Draw another sample', '再测一批')
          : t('Test on 300 new dots', '另取 300 个点测试')}
      </button>
      {result && (
        <>
          <div className="ml-result">
            <table>
              <thead>
                <tr>
                  <th>{t('Model', '模型')}</th>
                  <th>{t('Held out', '留出集')}</th>
                  <th>
                    {t('Sample', '新样本')} {at}
                  </th>
                </tr>
              </thead>
              <tbody>
                {methods.map((m, i) => (
                  <tr key={m}>
                    <th scope="row">{names[m]}</th>
                    <td>{line(accuracy(models[m], held))}</td>
                    <td>{line(result[i]!)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p role="status" className="tx-note">
            <CircleCheck size={16} />
            {t(
              'All four used the same new points. Changing a model clears this comparison. Repeated test-guided choices introduce selection bias here too.',
              '四个模型用同一批新点。修改模型会清除本次对照。反复参考这批分数做选择也会引入偏差。',
            )}
          </p>
        </>
      )}
    </div>
  );
}
