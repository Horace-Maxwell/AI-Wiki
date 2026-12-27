import { withReadyControls } from '../withReadyControls';
import { useEffect, useRef, useState } from 'react';
import { Pause, Play, RotateCcw, ChevronRight, ArrowRight } from 'lucide-react';
import report from '../../../projects/double-q-results.json';
import type { Locale } from '../../lib/types';
import { useLocaleCarry } from '../studio/useLocaleCarry';
import './double-q.css';

const fmt = (v: number, d = 3) => v.toFixed(d).replace('-', '−');
const optimal = [0.2, 5 * 0.95 ** 4 - 1 - 0.95 - 0.95 ** 2 - 0.95 ** 3];
const colors = ['#ffbf52', '#53eeff'];
const names = ['Q', 'Double Q'];
type Arm = (typeof report.arms)[number];
const source =
  'https://papers.nips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf#page=7';
function Plot({
  arms,
  pos,
  metric,
  zh,
  onPick,
}: {
  arms: Arm[];
  pos: number;
  metric: number;
  zh: boolean;
  onPick: (n: number) => void;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const ticks = metric === 0 ? [-1.2, -0.8, -0.4, 0, 0.4] : [-10, -5, 0, 5, 10, 15, 20];
  const ix = metric ? 3 : 1,
    min = ticks[0]!,
    max = ticks.at(-1)!;
  const x = (i: number) => 62 + (i / 99) * 492,
    y = (n: number) => 20 + (206 * (max - n)) / (max - min);
  const title = metric
    ? t('Estimated value at the start', '起点估值')
    : t('Reward per move', '每步奖励');
  const ref = optimal[metric]!;
  const path = (arm: Arm, amount = 0) =>
    arm.rows.map((r, i) => x(i) + ',' + y(r[ix]! + amount * r[ix + 1]!));
  return (
    <section className="dq-plot">
      <h3>{title}</h3>
      <svg
        className="dq-svg"
        width="582"
        height="279"
        viewBox="0 0 582 279"
        role="img"
        aria-label={
          title +
          ' · ' +
          arms.map((arm, i) => names[i] + ' ' + fmt(arm.rows[pos]![ix]!)).join(' · ')
        }
        onPointerDown={(e) => {
          if (e.button !== 0) return;
          const screen = e.currentTarget.getScreenCTM();
          if (!screen) return;
          const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(screen.inverse());
          onPick(Math.min(99, Math.max(0, Math.round(((p.x - 62) * 99) / 492))));
        }}
      >
        {ticks.map((v) => (
          <g key={v}>
            <text x={49} y={y(v) + 6} textAnchor="end">
              {v}
            </text>
            <path d={`M62 ${y(v)}h492`} stroke="#6788bd7d" />
          </g>
        ))}
        {[0, 24, 49, 74, 99].map((i) => (
          <g key={i}>
            <text x={x(i)} y="258" textAnchor="middle">
              {i === 99 ? '10k' : report.block * (i + 1)}
            </text>
            <path d={`M${x(i)} 20V226`} stroke="#6687b636" />
          </g>
        ))}
        <path d={`M62 ${y(ref)}H554`} stroke="#deffe8" strokeDasharray="5 6" strokeWidth={1.9} />
        {arms.map((arm, k) => {
          const value = arm.rows[pos]![ix]!;
          return (
            <g key={k}>
              <polygon
                fill={colors[k]}
                opacity=".28"
                points={[...path(arm, 2), ...path(arm, -2).reverse()].join(' ')}
              />
              <polyline
                points={path(arm).join(' ')}
                fill="none"
                stroke={colors[k]}
                strokeWidth="2.5"
                strokeLinejoin="round"
                strokeDasharray={k ? '' : '11 4'}
              />
              <circle
                cx={x(pos)}
                cy={y(value)}
                r="6.5"
                fill={colors[k]}
                stroke="white"
                strokeWidth={2.5}
              />
            </g>
          );
        })}
        <path d={`M${x(pos)} 20V226`} stroke="#e5efff91" strokeWidth={2} />
      </svg>
      <dl>
        {arms.map((arm, i) => {
          const row = arm.rows[pos]!;
          return (
            <div key={arm.method}>
              <dt style={{ color: colors[i] }}>{names[i]}</dt>
              <dd>
                {fmt(row[ix]!)} <span>± {fmt(row[ix + 1]!)}</span>
              </dd>
            </div>
          );
        })}
      </dl>
      <p>
        {t('Dashed reference', '白色参考线')} · {metric ? '0.36265625' : '0.2'}
      </p>
    </section>
  );
}
function DoubleQ({ locale }: { locale: Locale }) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const [pos, seek] = useState(99),
    [power, set] = useState(0.8),
    [play, run] = useState(false),
    [walk, stage] = useState(0);
  const root = useRef<HTMLElement>(null);
  const arms = report.arms.filter((a) => a.power === power);
  useLocaleCarry(
    'double-q-project',
    () => ({ pos, power, walk }),
    (payload) => {
      if (!payload || typeof payload !== 'object') return;
      const saved = payload as { pos: number; power: number; walk: number };
      if (Number.isInteger(saved.pos) && saved.pos >= 0 && saved.pos < 100) seek(saved.pos);
      if (saved.power === 1 || saved.power === 0.8) set(saved.power);
      if (Number.isInteger(saved.walk) && saved.walk >= 0 && saved.walk <= 5) stage(saved.walk);
    },
  );
  useEffect(() => {
    if (!play) return;
    const stop = () => run(false);
    let i = pos;
    const timer = window.setInterval(() => {
      i = Math.min(i + 1, 99);
      seek(i);
      if (i === 99) stop();
    }, 130);
    window.addEventListener('blur', stop);
    document.addEventListener('visibilitychange', stop);
    const observer = new IntersectionObserver((rows) => {
      if (rows.some((r) => !r.isIntersecting)) stop();
    });
    if (root.current) observer.observe(root.current);
    return () => {
      clearInterval(timer);
      window.removeEventListener('blur', stop);
      document.removeEventListener('visibilitychange', stop);
      observer.disconnect();
    };
  }, [play]);
  const step = (pos + 1) * 100;
  const [q, d] = arms.map((a) => a.rows[pos]!);
  const gap = d![1]! - q![1]!,
    se = Math.hypot(d![2]!, q![2]!);
  const read = (n: number) => {
    run(false);
    seek(n);
  };
  const route = [6, 3, 0, 1, 2],
    active = route[Math.min(walk, 4)]!;
  return (
    <section className="dq-replication" ref={root} id="replication" aria-labelledby="dq-title">
      <header>
        <a href={source}>
          {t('Paper replication · Figure 2', '论文复现 · 图 2')} <ArrowRight size={18} />
        </a>
        <h2 id="dq-title">
          {t(
            'Can a robot choose well and still get the numbers wrong?',
            '选对了路，就一定算得准吗？',
          )}
        </h2>
        <p>
          {t(
            'A robot moves on a tiny grid. Every ordinary move gives either −12 or +10, each with probability ½. Can it learn a good route when the rewards are this noisy?',
            '机器人在小方格中移动。普通动作各有一半机会得到 −12 或 +10。奖励波动这么大，它能学会选好路线吗？',
          )}
        </p>
      </header>
      <div className="dq-tour">
        <div className="dq-grid" aria-hidden="true">
          {Array.from({ length: 9 }, (_, i) => (
            <span key={i} data-goal={i === 2} data-path={route.slice(0, walk).includes(i)}>
              {i === active ? (
                walk === 5 ? (
                  '+5'
                ) : (
                  <img
                    width="58"
                    height="58"
                    src="/illustrations/guide.webp"
                    loading="lazy"
                    alt=""
                  />
                )
              ) : i === 2 ? (
                'G'
              ) : i === 6 ? (
                'S'
              ) : route.slice(0, walk).includes(i) ? (
                i < 2 ? (
                  '→'
                ) : (
                  '↑'
                )
              ) : (
                ''
              )}
            </span>
          ))}
        </div>
        <div>
          <h3>{t('Why the shortest episode takes five actions', '为什么最短也要五个动作？')}</h3>
          <p>
            {t(
              'Start at the lower left. Reach the upper right in four moves. Take one more action there for +5 and stop. A move off the grid leaves you in place.',
              '从左下角出发，走四步到右上角。在那里再执行一个动作，得到 +5 后结束。走出边界会留在原地。',
            )}
          </p>
          <div className="dq-step">
            <button onClick={() => stage((walk + 1) % 6)}>
              {walk === 5 ? <RotateCcw size={18} /> : <ChevronRight size={19} />}
              {walk === 5 ? t('Reset path', '重置路线') : t('Take one action', '执行一步')}
            </button>
            <span aria-live="polite">
              {walk}/5 ·{' '}
              {walk === 5
                ? t('Episode ends, +5', '本局结束，+5')
                : walk === 0
                  ? t('Start', '起点')
                  : walk === 4
                    ? t('At the goal, one action left', '到达终点，还剩一个动作')
                    : t('Expected reward −1', '期望奖励 −1')}
            </span>
          </div>
          <p>
            {t(
              'Four moves average −1 each. This route earns (−4 + 5) / 5 = 0.2 per action in expectation. With a discount of 0.95 the expected return at the start is about 0.363.',
              '前四步各自期望得 −1。最短路线期望每步得 (−4 + 5) / 5 = 0.2。折扣系数为 0.95 时，起点的期望折扣回报约为 0.363。',
            )}
          </p>
        </div>
      </div>
      <div className="dq-explain">
        <div>
          <h3>Q-learning</h3>
          <p>
            {t(
              'One table picks the highest estimate for the next move and uses that number to teach the current move. An unusually lucky estimate is more likely to win that comparison.',
              '用同一张表选出下一步最高的估值，再用这个数更新当前动作。一次碰巧偏高的估计更容易在比较中胜出。',
            )}
          </p>
        </div>
        <div>
          <h3>Double Q-learning</h3>
          <p>
            {t(
              'Keep two tables. Toss a coin to decide which to update. That table chooses the next move. The other estimates its value. Use their average to guide the robot.',
              '维护两张表。抛硬币选出本次要更新的表。用它挑出下一步，再用另一张表给这一步估值。实际行动时，参考两张表的平均值。',
            )}
          </p>
        </div>
      </div>
      <div className="dq-explore">
        <div className="dq-head">
          <h3>{t('Replay 10,000 runs per setting', '回放每组 10,000 次实验')}</h3>
          <div>
            <span>{t('Step size', '学习率')}</span>
            {[1, 0.8].map((n) => (
              <button
                key={n}
                aria-pressed={power === n}
                onClick={() => {
                  set(n);
                  run(false);
                }}
              >
                {n === 1 ? '1/n' : '1/n⁰·⁸'}
              </button>
            ))}
          </div>
        </div>
        <div className="dq-charts">
          {[0, 1].map((i) => (
            <Plot key={i} metric={i} pos={pos} arms={arms} zh={zh} onPick={read} />
          ))}
        </div>
        <div className="dq-controls">
          <button
            onClick={() => {
              if (pos === 99) seek(0);
              run(!play);
            }}
          >
            {play ? <Pause size={17} /> : <Play size={17} />}
            {play ? t('Pause', '暂停') : t('Replay', '回放')}
          </button>
          <label>
            <span>
              {t('Step', '步数')} {step}
            </span>
            <input
              type="range"
              min={100}
              max={10000}
              step={100}
              value={step}
              onChange={(e) => read(e.currentTarget.valueAsNumber / 100 - 1)}
            />
          </label>
          <button onClick={() => read(99)}>{t('Last step', '最后一步')}</button>
        </div>
        <p aria-live={play ? 'off' : 'polite'}>
          {t(
            `Steps ${step - 99}–${step} · Double Q minus Q in reward per move = ${fmt(gap)} ± ${fmt(se)}. At step ${step}, the Double Q estimate is ${fmt(Math.abs(d![3]! - optimal[1]!))} away from the optimal start value.`,
            `第 ${step - 99} 至 ${step} 步，Double Q 每步奖励减去 Q 的每步奖励为 ${fmt(gap)} ± ${fmt(se)}。第 ${step} 步时，Double Q 的起点估计与最优价值相差 ${fmt(Math.abs(d![3]! - optimal[1]!))}。`,
          )}
        </p>
        <p className="dq-key">
          {t(
            'Each shaded band extends two standard errors above and below the mean. Numbers show ± one standard error across runs. Each reward point summarizes 100 steps. The value plot takes one snapshot at the end of each interval.',
            '阴影带为均值上下各两个标准误，读数显示跨实验的正负一个标准误。每个奖励点汇总 100 步，估值图取对应区间最后一步的快照。',
          )}
        </p>
      </div>
      <details>
        <summary>{t('How to reproduce the comparison', '怎样复现这组比较')}</summary>
        <p>
          {t(
            'The project ZIP includes the code, observations and a bilingual guide. The standard projects use Python alone. This optional extension used Python 3.12.4 and NumPy 1.26.4 on CPU. Start with the smaller run.',
            '项目压缩包包含代码、实测结果与双语指南。主项目只用 Python。这个扩展用 Python 3.12.4、NumPy 1.26.4 和 CPU 运行。建议从小规模开始。',
          )}
        </p>
        <pre>
          <code>
            {
              'python3 replicate_double_q.py --check\npython3 replicate_double_q.py --out small.json\npython3 replicate_double_q.py --full --out rerun.json\npython3 compare_double_q.py rerun.json'
            }
          </code>
        </pre>
        <p>
          {t(
            'We start with zero scores. Each state explores with probability 1/√visits. The learning rate counts updates n for that state and action in the selected table. Ties are random. For Double Q we average tables before taking the maximum. The four settings use separate seeds from 731 to 734.',
            '所有估值从零开始。每个状态以访问次数平方根的倒数进行探索。学习率中的 n 是所选表里该状态与动作的更新次数。平局随机选择。双表先求均值再取最大值。四组种子依次为 731 至 734。',
          )}
        </p>
        <p>
          {t(
            'Our data reproduce the reward ordering in Section 4.2. They also show how far the estimates remain from the theoretical reference. The paper gives plots. The exact seeds, averaging windows and choices for tied actions here belong to our implementation.',
            '本次数据复现了论文第 4.2 节的奖励排序，也显示出估值与理论值之间的距离。论文给出的是图。这里的随机种子、统计窗口与并列处理方式是本次实现的选择。',
          )}
        </p>
        <a href="/projects/reproduction.zip" download>
          {t('Download the code and all four runs', '下载代码与四组完整数据')} ↓
        </a>
      </details>
    </section>
  );
}

export default withReadyControls(DoubleQ);
