import { metric as m, text, type Display } from '../../lib/experiment-inspect';
import {
  Chart,
  Orb,
  Hint,
  Pick,
  Node,
  Arrow,
  xy,
  pixel,
  blue,
  gold,
  mint,
  coral,
  colors,
  between,
} from './Chart';
export function Arms({ r, b, t, stage, pick, inspect }: Display) {
  const pulls = r.trace!.pulls!,
    at = between(pick, 0, b - 1);
  const p = [0.2, 0.4, 0.7],
    row = pulls[at]!,
    values = [0, 0, 0],
    hits = [0, 0, 0],
    count = [0, 0, 0];
  for (const event of pulls.slice(0, at + 1)) {
    count[event.arm]!++;
    hits[event.arm]! += event.reward;
    values[event.arm] = event.estimate;
  }
  const upper = Math.max(1, r.line!.at(-1)!.y);
  const X = (i: number) => pixel(71 + (558 * i) / b),
    Y = (v: number) => pixel(333 - (117 * v) / upper);
  return (
    <>
      <div className="xl-bar">
        <strong>
          {t('Arm', '拉杆')} {row.arm + 1}
        </strong>
        <span>
          {t('Observed reward', '观测奖励')} · {row.reward}
        </span>
      </div>
      <Chart
        label={
          t('Pull counts', '拉杆次数') +
          ' ' +
          text(count) +
          ' · ' +
          t('Mean rewards', '奖励均值') +
          ' ' +
          text(values)
        }
        height={369}
      >
        {p.map((v, i) => {
          const x = 125 + i * 205;
          return (
            <g key={i}>
              <Node x={x} y={38} w={180} h={49} c={i} active={row.arm === i}>
                {i + 1} · p = {v}
              </Node>
              <rect x={x - 85} y="88" width="170" height="25" rx="8" fill="#183870" />
              <rect
                x={x - 85}
                y="88"
                width={pixel(170 * values[i]!)}
                height="25"
                rx="8"
                fill={colors[i]}
              />
              <path d={`M${x - 85 + 170 * v} 80V120`} stroke="white" strokeWidth="2.5" />
              <text x={x} textAnchor="middle" y="149" fontSize="21" fill={colors[i]}>
                {count[i] ? hits[i] + ' / ' + count[i] + ' ≈ ' + m(values[i]!, 2) : '—'}
              </text>
            </g>
          );
        })}
        <text x="70" y="199" fill="#dfedff" fontSize="19">
          {t('Cumulative pseudo-regret', '累计伪遗憾')}
        </text>
        <text x="61" y="223" fill="#ceecff" fontSize="19" textAnchor="end">
          {m(upper, 1)}
        </text>
        <path d="M71 216V333H629" stroke="#88aed2" fill="none" />
        <path
          d={`M71 333L${r.line!.map((v) => xy(X(v.x), Y(v.y))).join('L')}`}
          stroke={gold}
          fill="none"
          opacity={stage === 3 ? 1 : 0.66}
          strokeWidth="3.5"
        />
        <Orb x={X(at + 1)} y={Y(r.line![at]!.y)} r={8} active c={2} />
        <text x="71" y="358" fontSize="19" fill="#c2e0ff">
          0
        </text>
        <text x="629" y="358" fontSize="19" fill="#c2e0ff" textAnchor="end">
          {b}
        </text>
      </Chart>
      <Pick name={t('Pull', '第几次')} min={1} n={b} value={at + 1} go={(i) => inspect(i - 1)} />
      <Hint
        stage={stage}
        work={
          t('Cost this pull', '本次代价') +
          ' · 0.7 − ' +
          p[row.arm] +
          ' = ' +
          m(0.7 - p[row.arm]!) +
          ' · ' +
          t('total', '累计') +
          ' ' +
          m(r.line![at]!.y)
        }
      >
        {t(
          'Pull each arm once to start. The white tick marks its true success rate.',
          '先各试一次。白线标出每根拉杆的真实成功率。',
        )}
        {t(
          'Explore at random with probability ε. Otherwise pick an arm with the best observed average.',
          '以概率 ε 随机探索，否则挑经验均值最高的拉杆。',
        )}
        {t(
          'A bar shows observed wins divided by pulls so far. Move through the run to see each average change.',
          '每根柱子表示截至当前的中奖次数除以尝试次数。逐步查看均值变化。',
        )}
        {t(
          'The trace grows by the expected reward gap. The panel totals refer to the complete run.',
          '曲线每次增加期望奖励的差距。结果栏显示整场的累计值。',
        )}
      </Hint>
    </>
  );
}
export function Q({ r, a, b, t, stage, pick, inspect }: Display) {
  const trace = r.trace!,
    q = trace.directions!,
    last = trace.qUpdate!;
  const s = between(pick, 0, 15),
    v = q[s]!,
    arrows = ['↑', '→', '↓', '←'];
  const action = (s: number) => q[s]!.indexOf(Math.max(...q[s]!));
  const at = (i: number) => xy(52 + (i % 4) * 83, 53 + Math.floor(i / 4) * 83);
  return (
    <>
      <div className="xl-bar">
        <strong>
          {a} {t('episodes', '回合')}
        </strong>
        <span>ε = {b}</span>
        <b>
          {t('State', '状态')} {s}
        </b>
      </div>
      <Chart
        height={357}
        label={t('Action values for state ', '各动作价值，状态 ') + s + ' ' + text(v)}
      >
        {q.map((row, i) => (
          <g key={i} transform={`translate(${at(i)})`}>
            <rect
              x="-38"
              y="-38"
              width="76"
              height="76"
              rx="11"
              fill={i === 15 ? '#17966b' : i === s ? '#164ed6' : '#164670'}
              stroke={s === i ? gold : '#6cb6f0'}
              strokeWidth={s === i ? 3 : 1}
            />
            <text x="-27" y="-13" fontSize="17" fill="#d3edff">
              {i}
            </text>
            <text fontSize="31" fill="#fff" y="9" textAnchor="middle">
              {i === 15 ? '★' : arrows[action(i)]}
            </text>
            <text fontSize="17" fill="#e1f4ff" y="30" textAnchor="middle">
              {m(Math.max(...row), 2)}
            </text>
          </g>
        ))}
        <text x="496" y="39" fontSize="23" fontWeight="680" textAnchor="middle" fill="#ecfaff">
          {s === 15 ? t('Goal', '终点') : t('Q by action', '各动作 Q 值')}
        </text>
        {v.map((score, i) => (
          <Node
            key={i}
            x={500}
            y={88 + i * 67}
            c={s !== 15 && i === action(s) ? 3 : 0}
            w={245}
            h={52}
            s={23}
            active={s !== 15 && i === action(s)}
          >
            {arrows[i]}　{s === 15 ? '—' : m(score, 4)}
          </Node>
        ))}
      </Chart>
      <Pick min={0} n={15} value={s} name={t('Inspect state', '查看状态')} go={inspect} />
      <Hint
        stage={stage}
        work={
          stage < 2
            ? t('Selected row', '所选状态') + ' Q[' + s + '] = ' + text(v)
            : t('Last update from 0', '最后一次从 0 出发') +
              ' ' +
              arrows[last.action] +
              ' ' +
              last.to +
              ' · ' +
              m(last.old, 3) +
              ' + 0.3 × (' +
              m(last.target, 3) +
              ' − ' +
              m(last.old, 3) +
              ') ≈ ' +
              m(last.value, 3)
        }
      >
        {t(
          'Start at state 0 and aim for the star. A move into the border leaves the agent in place.',
          '从 0 号格走向星星。撞到边界就留在原格。',
        )}
        {t(
          'An arrow points to a highest-valued move. The goal has no outgoing moves.',
          '箭头表示当前价值最大的动作。到达终点后没有后续动作。',
        )}
        {t('For that move from state 0 the target was ', '这次从 0 出发的更新目标为 ') +
          m(last.reward) +
          ' + 0.95 × ' +
          m(last.future, 4) +
          ' ≈ ' +
          m(last.target, 4) +
          '.'}
        {t(
          'The start-state action moved 30% of the distance to the target. Compare the first and last training presets.',
          '起点动作的价值向目标移动了差距的 30%。用两组预设比较训练前后的结果。',
        )}
      </Hint>
    </>
  );
}
export function Adjust({ a, b, t, r, stage }: Display) {
  const mixture = r.matrix!,
    average = [a, 1 - a].map((_, i) => i * 2 + mixture[1]![i]! * b);
  const delta = Number(r.stats[0]!.value);
  return (
    <>
      <div className="xl-bar">
        <strong style={{ color: blue }}>C = 0</strong>
        <b>Y = 2T + {b}C</b>
        <strong style={{ color: gold }}>C = 1</strong>
      </div>
      <Chart
        height={342}
        label={
          t('Group proportions and observed difference', '分组比例和观察差值') +
          ' ' +
          text(mixture.flat()) +
          ' → ' +
          m(delta)
        }
      >
        {[0, 1].map((i) => {
          const w = pixel(267 * mixture[0]![i]!),
            x = 40 + 313 * i;
          return (
            <g key={i}>
              <text x={x + 133} y="31" textAnchor="middle" fill="#fff" fontSize="23">
                {i ? t('Treated', '接受处理') : t('Untreated', '未处理')} · T = {i}
              </text>
              <rect x={x} y="52" width="267" height="45" rx="8" fill={gold} />
              <rect x={x} y="52" width={w} height="45" rx="7" fill={blue} />
              <text x={x} y="129" fill={blue} fontSize="22">
                {m(mixture[0]![i]! * 100, 1)}%
              </text>
              <text x={x + 266} y="129" fill={gold} fontSize="22" textAnchor="end">
                {m(mixture[1]![i]! * 100, 1)}%
              </text>
              <text x={x + 133} y="171" textAnchor="middle" fontSize="22" fill="#edfbff">
                {'Y = '}
                <tspan fill={blue}>{2 * i}</tspan>
                {' / '}
                <tspan fill={gold}>{m(2 * i + b)}</tspan>
              </text>
              <Node x={x + 133} y={224} w={266} h={50} c={i} s={21} active={stage === 2}>
                {t('Mean', '均值')} {m(average[i]!)}
              </Node>
              <Arrow c={i} path={`M${x + 133} 252Q${x + 133} 273 330 273V285`} on={stage >= 2} />
            </g>
          );
        })}
        <Node x={330} y={312} w={470} s={23} c={stage === 3 ? 3 : 2} active>
          {stage === 3
            ? t('Within each group', '组内差值') + ' · 2'
            : m(average[1]!) + ' − (' + m(average[0]!) + ') = ' + m(delta)}
        </Node>
      </Chart>
      <Hint stage={stage} work={'Δ = 2 + ' + b + ' × (2 × ' + a + ' − 1) = ' + m(delta)}>
        {t(
          'Blue and amber indicate the two groups. A colour has the same meaning on each side.',
          '蓝色和黄色分别表示两个组，两边含义相同。',
        )}
        {t(
          'The amber share is a among the treated and 1 − a among the untreated. Unequal mixes can bias the raw comparison.',
          '处理人群中黄组占 a，未处理人群中占 1 − a。比例不同可能影响直接比较的结果。',
        )}
        {t(
          'Weight the two outcomes by their shares on each side. Subtract the untreated mean from the treated mean.',
          '两边各按比例给两种结果加权。用处理组均值减去未处理组均值。',
        )}
        {t(
          'Compare blue with blue, then amber with amber. Treatment adds 2 either way.',
          '蓝色只和蓝色比，黄色只和黄色比。两组处理后的结果都增加 2。',
        )}
      </Hint>
    </>
  );
}
export function Results({ r, t, a, b, stage, pick, inspect }: Display) {
  const [scores, labels, returned] = r.matrix!;
  const n = returned!.reduce((s, v) => s + v, 0),
    hits = returned!.reduce((s, v, i) => s + v * labels![i]!, 0),
    index = between(pick, 0, 9);
  return (
    <>
      <div className="xl-bar">
        <span style={{ color: mint }}>✓ {t('Relevant', '相关')}</span>
        <span style={{ color: coral }}>× {t('Other', '无关')}</span>
        <b>k = {b}</b>
      </div>
      <Chart
        label={t('Documents returned ', '返回文档 ') + n + ' · ' + t('relevant ', '相关 ') + hits}
        height={357}
      >
        {scores!.map((s, i) => {
          const x = 56 + i * 61,
            on = returned![i] === 1,
            valid = labels![i] === 1;
          return (
            <g key={i}>
              <rect
                x={x - 25}
                y="33"
                width="50"
                height="225"
                rx="9"
                stroke={index === i ? gold : on ? blue : '#416295'}
                strokeWidth={i === index ? 3 : 1.5}
                fill="#0d2c54"
              />
              <rect
                x={x - 21}
                y={pixel(254 - s * 214)}
                width="42"
                height={pixel(s * 214)}
                rx="7"
                fill={valid ? mint : coral}
                opacity={stage === 0 || (stage === 1 && s >= a) || on ? 1 : 0.26}
              />
              <text x={x} y="23" fill="#d3eaff" fontSize="18" textAnchor="middle">
                {s}
              </text>
              <text x={x} y="287" fill={valid ? mint : coral} fontSize="23" textAnchor="middle">
                {valid ? '✓' : '×'}
              </text>
              <text
                x={x}
                y="327"
                fontWeight="700"
                fill={on ? blue : '#bbd8f3'}
                fontSize="22"
                textAnchor="middle"
              >
                {i + 1}
              </text>
            </g>
          );
        })}
        <path
          d={`M20 ${pixel(254 - a * 214)}H640`}
          stroke="#fff"
          strokeWidth="2.5"
          strokeDasharray="8 6"
          opacity={stage > 0 ? 1 : 0.45}
        />
      </Chart>
      <Pick value={index + 1} min={1} n={10} name={t('Rank', '名次')} go={(n) => inspect(n - 1)} />
      <Hint
        stage={stage}
        work={
          t('Document ', '文档 ') +
          (index + 1) +
          ' · ' +
          scores![index] +
          ' · ' +
          (returned![index]
            ? t('returned', '已返回')
            : scores![index]! < a
              ? t('below threshold', '低于阈值')
              : t('outside top k', '超出数量上限'))
        }
      >
        {t(
          'Rank by score, highest first. The five ticks indicate relevance judgments.',
          '按得分从高到低排序。五个对勾标出相关文档。',
        )}
        {t(
          'The white line is the threshold. Scores equal to the line are kept.',
          '白线代表阈值。与阈值相等的得分也会保留。',
        )}
        {t(
          'Stop after k surviving documents. Only the bright bars are returned.',
          '候选通过阈值后，最多取 k 篇。高亮的柱子代表最终返回的文档。',
        )}
        {t('Relevant hits', '相关命中') +
          ' ' +
          hits +
          ' / ' +
          n +
          t(' returned · ', ' 篇返回 · ') +
          hits +
          ' / 5 ' +
          t('relevant documents found', '篇相关文档被找到')}
      </Hint>
    </>
  );
}
