import { active, type World, type Try, ends } from '../../lib/rl-lab';
import { compareTargets, components, directions, square } from '../../lib/reward-study';
import { show, showFine } from '../../lib/lesson-math';
import { ChartNoAxesColumn, Calculator } from 'lucide-react';
import { useState } from 'react';
import { pairedHistory } from '../../lib/reward-study';
import Formula, { texRounded as v } from '../lesson/Formula';
import { Choice, Slider } from '../lesson/kit';
const n = (x: number) => showFine(x, 3);
interface Rows {
  zh: boolean;
  world: World;
  s: number;
  dir: number;
  set: (i: number) => void;
  values: number[];
  dirs: string[];
  tries?: number[];
  previous: number[];
  zero: boolean;
}
export function MoveTable({ zh, world, s, dir, set, values, dirs, tries, previous, zero }: Rows) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const scale = Math.max(1, ...values.map(Math.abs));
  const top = Math.max(...values);
  const rows = components(world, previous, s, dir);
  const plan = !tries;
  return (
    <section className="rl-pick">
      <h3>
        <ChartNoAxesColumn size={19} />
        {plan ? t('Expected return', '动作的预期回报') : t('Learned Q values', '学到的 Q 值')} · (
        {square(s)})
      </h3>
      {!active(world, s) ? (
        <p>{t('Select an open square to compare moves.', '请点选一个空格比较动作。')}</p>
      ) : plan && zero ? (
        <p>
          {t('Sweep once to look one step ahead from here.', '扫一遍，就能从这个格子向前看一步。')}
        </p>
      ) : (
        <>
          <div className="rl-actions" role="group" aria-label={t('Compare moves', '比较走法')}>
            {values.map((v, i) => (
              <button
                type="button"
                key={i}
                aria-pressed={i === dir}
                aria-label={dirs[i]}
                onClick={() => set(i)}
              >
                <b>
                  {directions[i]} {dirs[i]}
                </b>
                <span>
                  <i
                    style={{
                      left: 50 + (50 * Math.min(0, v)) / scale + '%',
                      width: (50 * Math.abs(v)) / scale + '%',
                    }}
                    data-top={v > top - 1e-9}
                  />
                </span>
                <strong>{n(v)}</strong>
                {tries && (
                  <small>
                    {tries[i]} {t('visits', '次')}
                  </small>
                )}
              </button>
            ))}
          </div>
          {plan ? (
            <>
              <h3>
                <Calculator size={19} />
                {t('If you choose', '如果选择')} {dirs[dir]}
              </h3>
              <div className="rl-outcomes">
                {rows.map((o) => (
                  <div key={o.dir} data-main={o.dir === dir}>
                    <strong>
                      {directions[o.dir]} {show(o.chance * 100, 1)}%
                    </strong>
                    <span>
                      {o.to === s
                        ? t('Stay', '不动')
                        : world.tiles[o.to] === 'pit'
                          ? t('Pit', '坑')
                          : ends(world, o.to)
                            ? t('Goal', '目标')
                            : '(' + square(o.to) + ')'}
                    </span>
                    <b>
                      {o.term > 0 ? '+' : ''}
                      {n(o.term)}
                    </b>
                  </div>
                ))}
              </div>
              <div className="rl-total">
                <span>{t('Weighted sum', '加权求和')}</span>
                <strong>{n(values[dir]!)}</strong>
              </div>
              <p className="tx-note">
                {t(
                  'Each contribution uses the previous sweep. The arrow picks the largest sum.',
                  '每一项都用上一遍的估值。格子里的箭头指向总和最大的动作。',
                )}
              </p>
            </>
          ) : (
            <p>
              {directions[dir]} {dirs[dir]} ·{' '}
              {tries[dir]
                ? t('Updated', '已更新') + ' ' + tries[dir] + ' ' + t('times', '次')
                : t('Untried. Its estimate starts at zero.', '还没试过，初始估值是零。')}
            </p>
          )}
        </>
      )}
    </section>
  );
}
export function SameTransition({
  last,
  discount,
  nextChoice,
  setChoice,
  dirs,
  zh,
}: {
  last: Try;
  discount: number;
  nextChoice: number;
  setChoice: (n: number) => void;
  dirs: string[];
  zh: boolean;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const next =
    nextChoice === -1
      ? last.next < 0
        ? last.nextValues.indexOf(Math.min(...last.nextValues))
        : last.next
      : nextChoice;
  const pair = compareTargets(last.reward, discount, last.nextValues, next, last.done);
  return (
    <section className="rl-same">
      <h3>{t('Same reward, different next action', '奖励不变，换个下一步')}</h3>
      {last.done ? (
        <p>
          {t(
            'Both targets equal the final reward. No action follows the terminal square.',
            '两种目标都等于最后一次奖励。终止格后没有下一步。',
          )}
        </p>
      ) : (
        <>
          <p>
            {last.next >= 0
              ? t('SARSA sampled ', 'SARSA 抽到的下一步是') +
                dirs[last.next] +
                t('. Try a different choice below.', '。在下面换个动作试试。')
              : t(
                  'Q-learning uses the largest estimate. Pick a hypothetical next move for SARSA. Start with the smallest estimate.',
                  'Q 学习取最大的估值。给 SARSA 假设一个下一步，先试试估值最小的动作。',
                )}
          </p>
          <Choice
            name={t('Hypothetical action', '假设的动作')}
            options={dirs.map((d, i) => [i, d + ' ' + n(last.nextValues[i]!)] as const)}
            value={next}
            onChange={setChoice}
          />
        </>
      )}
      <div className="rl-pair">
        {(['q', 'sarsa'] as const).map((k) => (
          <div key={k}>
            <b>{k === 'q' ? 'Q-learning' : 'SARSA'}</b>
            <Formula
              tex={
                last.done
                  ? String.raw`Y=${v(last.reward)}`
                  : String.raw`\begin{aligned}Y&\approx ${v(last.reward)}\\&\quad+${v(discount)}\cdot${v(k === 'q' ? pair.best : pair.picked, 3, true)}\end{aligned}`
              }
            />
            <strong>{n(pair[k])}</strong>
          </div>
        ))}
      </div>
      <p className="tx-note">
        {t('The two targets differ by', '两个目标相差')} <b>{n(pair.q - pair.sarsa)}</b>.{' '}
        {t(
          'These calculations use the estimates just before this update. Trying a move here leaves the robot unchanged.',
          '这里使用本次更新前的估值。试算不会修改机器人的经验。',
        )}
      </p>
    </section>
  );
}
export function ArmPointer({
  zh,
  pays,
  lines,
  index,
  set,
}: {
  zh: boolean;
  pays: number[];
  lines: number[][];
  index: number;
  set: (i: number) => void;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const last = lines.length - 1,
    time = index === -1 ? last : Math.min(index, last);
  const chances = lines[time]!;
  const mean = chances.reduce((s, p, i) => s + p * pays[i]!, 0);
  return (
    <div className="rl-hold">
      {last > 0 && (
        <Slider
          name={t('Inspect after pull', '回看第几次之后')}
          value={time}
          min={0}
          max={last}
          digits={0}
          step={1}
          onChange={(i) => set(i === last ? -1 : i)}
        />
      )}
      <div className="rl-odds">
        {chances.map((p, i) => (
          <div key={i}>
            <b>
              {t('Machine ', '机器 ')}
              {i + 1}
            </b>
            <span>{(100 * p).toFixed(1)}%</span>
            <small>× {show(pays[i]!, 2)}</small>
          </div>
        ))}
      </div>
      <div className="rl-total">
        <span>{t('Expected payout per pull', '每次拉动的期望奖励')}</span>
        <strong>{n(mean)}</strong>
      </div>
      <p className="tx-note">
        {t(
          'Multiply each selection chance by its payout probability and add. This is what that policy would earn on average if you kept it fixed.',
          '各台机器的选择概率乘给奖概率，再相加。把这一刻的策略固定下来，长期平均每次就能得到这么多。',
        )}
      </p>
    </div>
  );
}

export function PairedLearning({
  zh,
  world,
  rate,
  explore,
}: {
  zh: boolean;
  world: World;
  rate: number;
  explore: number;
}) {
  const [run, save] = useState<{
    world: World;
    rate: number;
    explore: number;
    result: ReturnType<typeof pairedHistory>;
  }>();
  const data =
    run?.world === world && run.rate === rate && run.explore === explore ? run.result : undefined;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const lo = Math.min(0, ...(data?.scores.flat() ?? [])),
    hi = Math.max(1, ...(data?.scores.flat() ?? []));
  const x = (i: number) => 57 + 17 * i;
  const y = (v: number) => 16 + ((hi - v) * 150) / (hi - lo);
  return (
    <section className="rl-duel">
      <h3>{t('What happens over many tries?', '多试几轮，结果怎样？')}</h3>
      <p>
        {t(
          'Start both methods from zero on this map. Use the current α and ε, six seeds, and 250 tries per seed. Your own robot keeps its experience.',
          '两种方法都在当前地图上从零开始，沿用现在的 α 和 ε。各用六个种子，每个种子试 250 次。你手里的机器人保留原来的经验。',
        )}
      </p>
      {!data ? (
        <button
          type="button"
          className="tx-add"
          onClick={() =>
            save({ world, rate, explore, result: pairedHistory(world, rate, explore) })
          }
        >
          {t('Compare Q-learning and SARSA', '对照 Q 学习和 SARSA')}
        </button>
      ) : (
        <>
          <div className="rl-pair" role="status">
            {(['q', 'sarsa'] as const).map((k) => (
              <div key={k}>
                <b>{k === 'q' ? 'Q-learning' : 'SARSA'}</b>
                <strong>{n(data[k])}</strong>
                <span>{t('Mean of last 50', '末 50 次均值')}</span>
              </div>
            ))}
          </div>
          <svg
            className="rl-comparison"
            viewBox="0 0 487 200"
            role="img"
            aria-label={t(
              'Mean undiscounted return by ten-try block, blue solid for Q-learning and amber dashed for SARSA',
              '每十次一组的平均未折扣回报。蓝实线为 Q 学习，橙虚线为 SARSA。',
            )}
          >
            {[hi, (hi + lo) / 2, lo].map((v) => (
              <g key={v}>
                <path d={`M50 ${y(v)}h422`} stroke="var(--line-strong)" strokeDasharray="3 4" />
                <text x={46} y={y(v) + 5} textAnchor="end">
                  {show(v, 1)}
                </text>
              </g>
            ))}
            {data.scores.map((points, j) => (
              <path
                key={j}
                d={`M${points.map((p, i) => x(i) + ' ' + y(p)).join('L')}`}
                fill="none"
                strokeWidth="3.6"
                strokeLinecap="round"
                strokeLinejoin="round"
                stroke={j ? 'var(--rust)' : 'var(--blue)'}
                strokeDasharray={j ? '7 6' : undefined}
              />
            ))}
            {[0, 4, 9, 14, 19, 24].map((i) => (
              <text key={i} x={x(i)} y={190} textAnchor="middle">
                {(i + 1) * 10}
              </text>
            ))}
          </svg>
          <p className="tx-note">
            {t(
              'Undiscounted return during training. Each point averages a block of ten tries over all seeds. Q-learning is solid blue and SARSA dashed amber. The two learners start with the same seeds but can take different paths.',
              '图中为训练时未折扣的回报，每十次一组，在全部种子上取平均。蓝实线是 Q 学习，橙虚线是 SARSA。两者从相同的种子出发，实际轨迹可以不同。',
            )}
          </p>
          <details>
            <summary>{t('Check the six runs', '查看六组结果')}</summary>
            <table>
              <thead>
                <tr>
                  <th>{t('Seed', '种子')}</th>
                  <th>Q-learning</th>
                  <th>SARSA</th>
                </tr>
              </thead>
              <tbody>
                {data.rows.map((r) => (
                  <tr key={r.seed}>
                    <td>{r.seed}</td>
                    <td>{n(r.q)}</td>
                    <td>{n(r.sarsa)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </>
      )}
    </section>
  );
}
