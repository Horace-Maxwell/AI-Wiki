import { metric as m, type Display } from '../../lib/experiment-inspect';
import { Chart, Node, Arrow, Hint, Pick, between, blue, gold, mint, coral } from './Chart';
const cell = (i: number) => '(' + (Math.floor(i / 6) + 1) + ', ' + ((i % 6) + 1) + ')';
export function Search({ r, stage, b, t, inspect, pick }: Display) {
  const { visits, frontier, solution } = r.trace!;
  const index = between(pick, 0, visits!.length - 1),
    now = visits![index]!,
    open = frontier![index]!,
    top = open[0]!;
  const xy = (i: number) => [37 + (i % 6) * 57, 37 + Math.floor(i / 6) * 57].join(' ');
  const unique = new Set(visits!.slice(0, index));
  return (
    <>
      <div className="xl-bar">
        <span>{t('Start', '起点')} (1, 1)</span>
        <b>{t('Goal', '终点')} (6, 6)</b>
        <strong>w = {b}</strong>
      </div>
      <Chart
        height={360}
        label={
          t('Next square ', '下一格 ') +
          cell(now) +
          ' · ' +
          t('Path', '路径') +
          ' ' +
          solution!.map(cell).join(' → ')
        }
      >
        {r.matrix!.flat().map((v, i) => {
          const wall = v === -1,
            done = unique.has(i),
            isOpen = open.some((c) => c.cell === i),
            active = now === i;
          return (
            <g key={i} transform={`translate(${xy(i)})`}>
              <rect
                x="-26"
                y="-26"
                width="52"
                height="52"
                rx="9"
                fill={
                  wall
                    ? '#5c6f90'
                    : active
                      ? '#1765e4'
                      : done
                        ? '#196582'
                        : isOpen
                          ? '#173779'
                          : '#0b2548'
                }
                stroke={active ? gold : wall ? '#899bb8' : isOpen ? blue : '#24538e'}
                strokeWidth={active ? 3 : 1.5}
              />
              {wall && <path d="M-14 -14L14 14M-14 14L14 -14" stroke="#c7d1df" strokeWidth="3" />}
              {!wall && (
                <text
                  textAnchor="middle"
                  fill={active ? gold : '#def1ff'}
                  fontSize="22"
                  fontWeight="660"
                  y="8"
                >
                  {i === 0
                    ? 'S'
                    : i === 35
                      ? 'G'
                      : stage === 1
                        ? 10 - Math.floor(i / 6) - (i % 6)
                        : active
                          ? '◆'
                          : done
                            ? '•'
                            : isOpen
                              ? '○'
                              : ''}
                </text>
              )}
            </g>
          );
        })}
        {stage === 3 && solution!.length > 1 && (
          <path
            d={'M' + solution!.map(xy).join('L')}
            fill="none"
            stroke={mint}
            strokeWidth="6.5"
            opacity=".76"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}
        <g transform="translate(372 9)">
          <text x="0" y="26" fill={mint} fontSize="23" fontWeight="660">
            {t('Open queue', '待选队列')} · {open.length}
          </text>
          {['(r,c)', 'g', 'h', 'g + wh'].map((s, j) => (
            <text
              x={[36, 116, 171, 242][j]}
              key={j}
              y="67"
              textAnchor="middle"
              fontSize="21"
              fill="#c7dcff"
            >
              {s}
            </text>
          ))}
          {open.slice(0, 6).map((v, i) => (
            <g transform={`translate(0 ${107 + 42 * i})`} key={v.cell}>
              {!i && (
                <rect x="-7" y="-26" width="290" height="38" rx="9" fill="#154e95" stroke={gold} />
              )}
              {[cell(v.cell), v.distance, v.estimate, m(v.distance + b * v.estimate, 2)].map(
                (s, j) => (
                  <text
                    x={[36, 116, 171, 242][j]}
                    key={j}
                    y="2"
                    textAnchor="middle"
                    fontSize="21"
                    fill={!i ? gold : '#e1f5ff'}
                  >
                    {s}
                  </text>
                ),
              )}
            </g>
          ))}
        </g>
      </Chart>
      <Pick
        n={visits!.length}
        min={1}
        name={t('Expansion', '扩展顺序')}
        value={index + 1}
        go={(i) => inspect(i - 1)}
      />
      <Hint
        stage={stage}
        work={
          cell(now) +
          ' · ' +
          top.distance +
          ' + ' +
          b +
          ' × ' +
          top.estimate +
          ' = ' +
          m(top.distance + b * top.estimate)
        }
      >
        {t(
          'S is the start. G is the goal. Crosses are walls. One step moves up, down, left or right.',
          'S 是起点，G 是终点。叉号是墙。每步只能上下左右移动一格。',
        )}
        {t(
          'Each number counts the moves left without walls. This is h. The cost so far is g.',
          '数字是无墙时剩余的步数 h。已经走了多少步记作 g。',
        )}
        {t(
          'The yellow outline marks the next cell. Hollow circles are still waiting. The list shows the first six queued cells before removal.',
          '黄框是下一个要取出的格子，空心圆还在排队。右侧显示出队前的前六项。',
        )}
        {t(
          'The green trace is the final path. Scrub the queue above to find when each turn first became available.',
          '绿线是最终路径。拖动上方滑块，找到每个转弯处第一次进入队列的时刻。',
        )}
      </Hint>
    </>
  );
}
export function Minimax({ a, b, r, t, stage }: Display) {
  const leaves = r.matrix![0]!,
    order = r.trace!.visits!;
  const bottom = [0, 2, 4, 6].map((i) => Math.max(leaves[i]!, leaves[i + 1]!));
  const mid = [Math.min(bottom[0]!, bottom[1]!), Math.min(bottom[2]!, bottom[3]!)];
  const levels = [[Math.max(...mid)], mid, bottom, leaves];
  const x = (i: number, n: number) => 30 + ((i + 0.5) * 604) / n;
  const y = (level: number) => 39 + 91 * level;
  return (
    <>
      <div className="xl-bar">
        <strong>{b ? t('Right first', '先看右边') : t('Left first', '先看左边')}</strong>
        <span>
          {t('Skipped leaves', '跳过叶子')} · {8 - order.length}
        </span>
      </div>
      <Chart
        height={378}
        label={
          t('Full minimax backup, leaf to root.', '极小极大值从叶向根回推。') +
          levels
            .slice()
            .reverse()
            .map((l) => l.join(' '))
            .join(' → ')
        }
      >
        {levels.map((vs, i) => (
          <g key={i}>
            {vs.map((v, j) => {
              const skip = i === 3 && !order.includes(j);
              const orderIndex = order.indexOf(j);
              const X = x(j, vs.length),
                Y = y(i);
              return (
                <g key={j}>
                  {i !== 0 && (
                    <Arrow
                      path={`M${X} ${Y - 22}L${x(Math.floor(j / 2), vs.length / 2)} ${Y - 68}`}
                      c={skip ? 4 : i === 2 ? 2 : 0}
                      dotted={skip}
                      on={!skip && stage >= 4 - i}
                    />
                  )}
                  <Node
                    x={X}
                    y={Y}
                    w={i === 3 ? 64 : 110}
                    h={40}
                    active={3 - stage === i && !skip}
                    c={skip ? 4 : i === 1 ? 2 : i === 3 ? 1 : 0}
                    dim={skip}
                  >
                    {v}
                  </Node>
                  {i === 3 && (
                    <text
                      x={X}
                      y={Y + 53}
                      fontSize="20"
                      fill={skip ? coral : mint}
                      textAnchor="middle"
                    >
                      {skip ? '✕' : '#' + (orderIndex + 1)}
                    </text>
                  )}
                </g>
              );
            })}
            {i < 3 && (
              <text fill={i === 1 ? gold : blue} fontSize="20" x="4" y={y(i) + 6}>
                {i === 1 ? 'MIN' : 'MAX'}
              </text>
            )}
          </g>
        ))}
      </Chart>
      <Hint
        stage={stage}
        work={
          [
            'a = ' + a,
            'MAX → ' + bottom.join(' · '),
            'MIN → ' + mid.join(' · '),
            'MAX(' + mid.join(', ') + ') = ' + levels[0]![0],
          ][stage]
        }
      >
        {t(
          'The numbers under the leaves give the actual visit order. Crossed leaves were pruned.',
          '叶子下方标出实际访问顺序。叉号表示被剪去。',
        )}
        {t(
          'Take the larger score in each adjacent pair. These are the full values, including skipped leaves.',
          '相邻两两取大。图上列出完整回推值，包含被跳过的叶子。',
        )}
        {t(
          'The opponent picks the smaller child. An already inferior branch may need no more visits.',
          '对手会选较小的子节点。若一条分支已确定不占优，就可能提前停止访问。',
        )}
        {t(
          'Pick the larger of the two guaranteed values. Reverse the search to compare the amount of work.',
          '根节点选择两个保底值中较大的那个。反转遍历顺序，对照访问量。',
        )}
      </Hint>
    </>
  );
}
const lit = (v: number) => (v < 0 ? '¬' : '') + (Math.abs(v) === 1 ? 'A' : 'B');
const clause = (c: number[]) => (c.length ? c.map(lit).join(' ∨ ') : '□');
export function Resolve({ stage, a, inspect, pick, r, t }: Display) {
  const clauses = r.trace!.left!,
    links = r.trace!.links!,
    offset = clauses.length - links.length;
  const j = between(pick, 0, links.length - 1);
  const [l, k, v] = links[j]!;
  const result = clause(clauses[offset + j]!);
  const contradiction = r.stats[0]!.value === 'yes';
  return (
    <>
      <div className="xl-bar">
        <b>
          {t('Case', '案例')} {a}
        </b>
        <strong>
          {contradiction ? t('Contradiction', '矛盾') : t('No empty clause yet', '尚无空子句')}
        </strong>
      </div>
      <div className="xl-atoms">
        {clauses.map((c, i) => (
          <span
            key={i}
            data-mark={i === l || i === k ? 'parent' : i === j + offset ? 'result' : ''}
          >
            <small>{i + 1}</small>
            {clause(c)}
          </span>
        ))}
      </div>
      <Chart
        height={235}
        label={clause(clauses[l]!) + ' + ' + clause(clauses[k]!) + ' → ' + result}
      >
        {[l, k].map((i, u) => (
          <g key={i}>
            <Node x={173 + u * 314} y={40} w={272} h={55} c={u} active={stage < 2}>
              {clause(clauses[i]!)}
            </Node>
            <Arrow
              path={`M${173 + u * 314} 71Q${173 + u * 314} 128 330 140 V162`}
              c={u}
              on={stage > 0}
            />
          </g>
        ))}
        <Node x={330} y={103} c={2} w={148} s={20}>
          {lit(v)} × {lit(-v)}
        </Node>
        <Node x={330} y={194} h={52} w={214} c={result === '□' ? 4 : 3} active={stage >= 2}>
          {result}
        </Node>
      </Chart>
      <Pick
        name={t('Resolution step', '归结步骤')}
        min={1}
        n={links.length}
        value={j + 1}
        go={(v) => inspect(v - 1)}
      />
      <Hint stage={stage} work={'#' + (l + 1) + ' + #' + (k + 1) + ' → #' + (offset + j + 1)}>
        {t(
          'A clause with ∨ needs at least one side to be true. The first ',
          '含 ∨ 的子句要求至少一项为真。最初给定 ',
        ) +
          offset +
          t(' clauses were supplied.', ' 个子句。')}
        {t(
          'Look for the same letter with opposite signs. Exactly one of the two opposite literals must be true.',
          '寻找同一个字母与它的否定。这一对互补文字中，恰有一个为真。',
        )}
        {t(
          'Drop the complementary pair and join what remains with OR. The square means nothing remains.',
          '消去一对互补文字，把其余项用「或」连接。方框表示一个文字都没剩下。',
        )}
        {contradiction
          ? t(
              'The last derived clause is empty. No assignment can satisfy the original clauses together.',
              '最后导出了空子句，没有赋值能同时满足所有已知子句。',
            )
          : a === 3
            ? t('A and B both true satisfy this case.', '在此例中，把 A、B 都设为真即可满足要求。')
            : t('Try allowing one more round before deciding.', '把推导轮数加一再判断。')}
      </Hint>
    </>
  );
}
export function Domains({ a, b, r, stage, t }: Display) {
  const history = r.trace!.domains!,
    first = history[0]!,
    last = history.at(-1)!;
  const current =
    stage === 0
      ? [
          [1, 2, 3],
          [1, 2, 3],
          [1, 2, 3],
        ]
      : stage === 1
        ? first
        : stage === 2
          ? history[Math.min(history.length - 1, 1)]!
          : last;
  return (
    <>
      <div className="xl-bar">
        <strong>X = {a}</strong>
        <span>Y ≠ {b}</span>
        <b>{t('All different', '两两不同')}</b>
      </div>
      <Chart
        height={325}
        label={current.map((d, i) => 'XYZ'[i] + ' ∈ {' + d.join(',') + '}').join(' ')}
      >
        {current.map((domain, i) => (
          <g key={i}>
            <text x="48" y={71 + i * 96} fontSize="36" fill="#e1f4ff" fontWeight="660">
              {'XYZ'[i]}
            </text>
            {[1, 2, 3].map((n, j) => {
              const ok = domain.includes(n);
              return (
                <g key={n}>
                  <Node
                    x={174 + 170 * j}
                    y={58 + i * 96}
                    h={72}
                    w={136}
                    c={ok ? (domain.length === 1 ? 3 : 0) : 4}
                    active={ok && domain.length === 1}
                    dim={!ok}
                    s={34}
                  >
                    {n}
                  </Node>
                  {!ok && (
                    <path
                      d={`M${138 + j * 170} ${80 + 96 * i}l72 -44`}
                      stroke={coral}
                      strokeWidth="4"
                    />
                  )}
                </g>
              );
            })}
          </g>
        ))}
      </Chart>
      <Hint
        stage={stage}
        work={current.map((d, i) => 'XYZ'[i] + ' ∈ {' + d.join(', ') + '}').join(' · ')}
      >
        {t('Each variable can start with 1, 2 or 3.', '三个变量最初都能取 1、2、3。')}
        {t(
          'Keep only the fixed value for X. Cross out the excluded choice for Y.',
          'X 只保留指定值。划去 Y 被排除的候选值。',
        )}
        {t(
          'Check every remaining choice against a neighbour. If the neighbour has only one value, that value must be removed here.',
          '逐个检查候选项。如果邻居只剩一个值，当前变量就不能再取它。',
        )}
        {last.every((d) => d.length === 1)
          ? t(
              'All three variables now have one choice. Check every pair.',
              '三个变量都只剩一个候选。检查是否两两不同。',
            )
          : t(
              'Some choices remain open. Try assigning one to Y, then check Z.',
              '仍有多种选择。试着为 Y 指定一个值，再看 Z。',
            )}
      </Hint>
    </>
  );
}
