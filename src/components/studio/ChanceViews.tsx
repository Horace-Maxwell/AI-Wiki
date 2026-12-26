import { memo, useState } from 'react';
import { Users, Target, CloudRain, Sun, ArrowRight } from 'lucide-react';
import { showFine } from '../../lib/lesson-math';
import { type cohort, type gardenChanges, type weatherTrace } from '../../lib/chance-study';
import { Milestones, Playback } from './ExperimentSteps';
const shade = ['#ffc938', '#cb8719', '#46ecfd', '#6585bc'];
type Counts = ReturnType<typeof cohort>;
const Crowd = memo(function Crowd({
  counts,
  live,
  stage,
  label,
}: {
  counts: number[];
  live: boolean[];
  stage: number;
  label: string;
}) {
  const kept = counts.filter((i) => live[i]).length;
  let active = 0;
  return (
    <svg viewBox="0 0 484 306" className="ex-curve ex-crowd" role="img" aria-label={label}>
      <defs>
        {shade.map((v, i) => (
          <radialGradient id={'crowd' + i} key={i} cx=".39" cy=".3" r=".69">
            <stop stopColor={['#fffac4', '#ffe297', '#adffff', '#9bb3dc'][i]} />
            <stop offset=".6" stopColor={v} />
            <stop offset="1" stopColor={['#eb8812', '#af6714', '#03c5ef', '#3568b4'][i]} />
          </radialGradient>
        ))}
      </defs>
      {counts.map((k, i) => {
        const on = live[k]!;
        const order = stage === 2 && on ? active++ : i;
        const shift = stage === 2 && on ? Math.floor((25 - Math.ceil(kept / 40)) / 2) : 0;
        return (
          <circle
            key={i}
            data-kind={k}
            data-keep={on}
            cx={8 + (order % 40) * 12}
            cy={9 + (Math.floor(order / 40) + shift) * 12}
            r={stage === 1 && !on ? 3.7 : 5.35}
            fill={`url(#crowd${k})`}
            opacity={stage === 0 || on ? 1 : stage === 2 ? 0 : 0.17}
          />
        );
      })}
    </svg>
  );
});
export function Population({
  zh,
  c,
  positive,
  names,
  label,
  stage,
  go,
}: {
  zh: boolean;
  c: Counts;
  positive: boolean;
  names: string[];
  label: string;
  stage: number;
  go: (i: number) => void;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const [playing, play] = useState(false);
  const steps = [
    t('All 1,000', '全部千人'),
    positive ? t('Positive only', '只看阳性') : t('Negative only', '只看阴性'),
    t('Count both groups', '分组计数'),
  ];
  const notice = [
    t(
      'Each dot is one person. Warm colours mark the condition, cool colours its absence.',
      '每点代表一人。暖色表示有病，冷色表示无病。',
    ),
    t(
      'Keep the people with this result. Everyone else fades out.',
      '只保留这次检测结果相同的人，其他点变暗。',
    ),
    c.selected
      ? t('Among these ', '这 ') +
        c.selected +
        t(' dots, ', ' 个点里，') +
        c.positiveIll +
        t(' have the condition.', ' 个有病。')
      : t(
          'No matching dots after rounding. Use the exact calculation.',
          '取整后没有匹配的点，请看精确计算。',
        ),
  ];
  return (
    <div className="pr-cohort">
      <h3>
        <Users />
        {t('A fictional group of 1,000', '假想的 1,000 人')}
      </h3>
      <div className="pr-crowd">
        <Crowd stage={stage} counts={c.counts} live={c.live} label={label} />
        <ul>
          {names.map((name, i) => (
            <li key={name} data-on={stage === 0 || c.live[i]}>
              <i style={{ background: shade[i] }} />
              <span>{name}</span>
              <strong>{c.groups[i]}</strong>
            </li>
          ))}
          <li>
            <span>{stage ? t('Matched', '保留') : t('Total', '总人数')}</span>
            <strong>{stage ? c.selected : '1,000'}</strong>
          </li>
        </ul>
      </div>
      <p>{notice[stage]}</p>
      <Milestones
        names={steps}
        zh={zh}
        at={stage}
        go={(i) => {
          play(false);
          go(i);
        }}
      />
      <Playback
        zh={zh}
        names={steps}
        at={stage}
        go={go}
        playing={playing}
        play={play}
        duration={4800}
      />
    </div>
  );
}
export function Posterior({
  c,
  zh,
  positive,
  fmt,
}: {
  c: Counts;
  zh: boolean;
  positive: boolean;
  fmt: (n?: number) => string;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const [a, b] = c.expected.map((x) => (x > 0 && x < 1e-5 ? x.toExponential(2) : showFine(x, 3)));
  return (
    <section className="pr-result">
      <h3>
        <Target />
        {t('Chance of illness given a ', '检测结果为')}
        {positive ? t('positive', '阳性') : t('negative', '阴性')}
        {t(' result', '时的患病概率')}
      </h3>
      {c.exact.after === undefined ? (
        <p role="status">
          {t(
            'No one could have this result. The denominator is zero.',
            '这种结果不可能出现，分母为零。',
          )}
        </p>
      ) : (
        <>
          <div className="pr-answer">
            <div>
              <span>
                <i>{a}</i>
              </span>
              <span>
                <i>{a}</i> + <i>{b}</i>
              </span>
            </div>
            <span>≈</span>
            <b className="ex-big-number" aria-live="polite">
              {fmt(c.exact.after)}
            </b>
          </div>
          <div className="pr-split">
            <span>
              {t('With the condition', '其中有病')}
              <b>{a}</b>
            </span>
            <span>
              {t('Without it', '其中无病')}
              <b>{b}</b>
            </span>
          </div>
          <p className="tx-note">
            {t(
              'These are expected counts per 1,000, before rounding to whole dots. The fraction uses unrounded probabilities.',
              '这是按 1,000 人折算的期望人数，还没取整。比例用未舍入的概率计算。',
            )}
          </p>
        </>
      )}
    </section>
  );
}
export function Evidence({
  zh,
  result,
  title,
  items,
}: {
  zh: boolean;
  result: ReturnType<typeof gardenChanges>;
  title: string;
  items: string[];
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const fmt = (v?: number) => (v === undefined ? '—' : showFine(v * 100, 2) + '%');
  return (
    <section className="pr-evidence">
      <h3>{title}</h3>
      <div>
        <span>
          {t('Prior', '观察前')} <b>{fmt(result.base)}</b>
        </span>
        <ArrowRight />
        <span>
          {t('Posterior', '观察后')} <b>{fmt(result.now)}</b>
        </span>
      </div>
      <p>
        {t(
          'Remove one observation at a time, keeping the others. How much did each one change the answer?',
          '每次拿掉一条观察，保留其余观察。每条观察让答案变化了多少？',
        )}
      </p>
      <ul>
        {result.alt.map((r, i) =>
          r.delta !== undefined && items[i] ? (
            <li key={i}>
              <span>
                {t('Without ', '去掉')}
                {items[i]}
              </span>
              <strong>{fmt(r.absent)}</strong>
              <b>
                {r.delta > 0 ? '+' : ''}
                {showFine(100 * r.delta, 2)} {t('pp', '个百分点')}
              </b>
            </li>
          ) : null,
        )}
      </ul>
      <p className="tx-note">
        {t(
          'Change in percentage points = full answer minus the answer without that clue. These effects need not add up.',
          '百分点变化量 = 全部证据下的答案减去移除该条后的答案。各项变化不一定能直接相加。',
        )}
      </p>
    </section>
  );
}
export function Sequences({
  zh,
  trace,
  sky,
  at,
  go,
}: {
  zh: boolean;
  trace: ReturnType<typeof weatherTrace>;
  sky: string[];
  at: number;
  go: (v: number) => void;
}) {
  const tr = (en: string, cn: string) => (zh ? cn : en);
  return (
    <section className="pr-sequences">
      <h3>{tr('A week can disagree with its days', '逐日猜和整周猜会不同吗？')}</h3>
      <p>
        {tr(
          'Both rows use the same observations. The first picks the likelier weather on each day. Viterbi picks one sequence with the greatest joint probability.',
          '两行使用相同的观察。第一行每天各选概率更高的天气，维特比算法选联合概率最大的整条序列。',
        )}
      </p>
      {[trace.modes, trace.path.story].map((story, j) => (
        <div key={j}>
          <p>
            <b>{j ? 'Viterbi' : tr('Day by day', '逐日选择')}</b>
            <strong>{showFine((j ? trace.posterior : trace.local) * 100, 2)}%</strong>
          </p>
          <div>
            {story.map((v, i) => (
              <button
                aria-pressed={at === i}
                data-wet={!!v}
                type="button"
                key={i}
                onClick={() => go(i)}
              >
                <small>{i + 1}</small>
                {v ? <CloudRain /> : <Sun />}
                <span>{sky[v]}</span>
              </button>
            ))}
          </div>
        </div>
      ))}
      <p className="tx-note">
        {tr(
          'Each percentage is the probability of that entire sequence given the umbrella observations. Both divide by P(observations) ≈ ',
          '百分比是已知带伞情况后整条天气序列的概率。两行都除以 P(观察) ≈ ',
        )}
        {trace.match < 1e-5 ? trace.match.toExponential(2) : showFine(trace.match, 6)}.
      </p>
    </section>
  );
}
