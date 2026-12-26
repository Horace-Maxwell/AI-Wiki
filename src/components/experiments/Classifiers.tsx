import { nearest, metric as m, pt, splitScore, type Display } from '../../lib/experiment-inspect';
import {
  Chart,
  Orb,
  Pick,
  Hint,
  Node,
  Arrow,
  grid,
  xy,
  pixel,
  blue,
  gold,
  colors,
  coral,
  between,
} from './Chart';
import type { Point } from '../../lib/lab-engine';
export function Vote({ r, a, b, t, stage, pick, inspect }: Display) {
  const query = r.points!.at(-1)!,
    near = nearest(r.points!, a);
  const pos = between(pick, 0, b - 1),
    sel = near[pos]!;
  const { X, Y, axis } = grid(-3.4, 3.4, -2.7, 2.7, true);
  return (
    <>
      <div className="xl-bar">
        <strong>
          {t('Query', '查询点')} {pt(query)}
        </strong>
        <span style={{ color: blue }}>
          {t('Class', '类')} 0 · {r.stats[1]!.value}
        </span>
        <span style={{ color: gold }}>
          {t('Class', '类')} 2 · {r.stats[2]!.value}
        </span>
      </div>
      <Chart
        label={
          t('Nearest neighbours', '最近邻') +
          ' ' +
          near
            .slice(0, b)
            .map((s) => pt(s.p))
            .join(', ')
        }
      >
        {axis}
        <g clipPath="url(#xp-box)">
          <circle
            cx={X(a)}
            cy={Y(0.7)}
            r={pixel(near[b - 1]!.d * (X(1) - X(0)))}
            fill="#20caff15"
            stroke={blue}
            strokeDasharray="6 5"
            opacity={stage >= 2 ? 1 : 0.3}
          />
          {near.slice(0, b).map(({ p }, i) => (
            <Arrow
              key={i}
              head={false}
              on={stage > 0}
              c={p.group!}
              weight={pos === i ? 4 : 1.55}
              path={`M${xy(X(a), Y(0.7))} L${xy(X(p.x), Y(p.y))}`}
            />
          ))}
          {near.map(({ p }, i) => (
            <g key={i} opacity={i >= b && stage >= 2 ? 0.53 : 1}>
              <Orb x={X(p.x)} y={Y(p.y)} c={p.group} r={i >= b ? 6 : 8} active={i === pos} />
            </g>
          ))}
          <Orb x={X(a)} y={Y(0.7)} c={4} active r={10} />
        </g>
      </Chart>
      <Pick
        name={t('Neighbour rank', '近邻名次')}
        min={1}
        value={pos + 1}
        n={b}
        go={(x) => inspect(x - 1)}
      />
      <Hint stage={stage} work={pt(query) + ' → ' + pt(sel.p) + ' · d ≈ ' + m(sel.d, 4)}>
        {t(
          'Move the pink query left or right. The examples stay fixed.',
          '左右移动粉色查询点。样本位置不动。',
        )}
        {t(
          'The brighter line shows a Euclidean distance. Move the rank slider to inspect another neighbour.',
          '高亮的线段表示欧氏距离。改变名次，检查另一位邻居。',
        )}
        {t(
          'The circle reaches the last of the selected neighbours. All k votes have equal weight.',
          '圆周经过第 k 个近邻。选中的 k 个点每票权重相同。',
        )}
        {t('The majority chooses class ', '多数票选中类别 ') +
          r.stats[0]!.value +
          t('. Try a different odd k.', '。换一个奇数 k 试试。')}
      </Hint>
    </>
  );
}
export function Clusters({ r, a, b, t, stage, pick, inspect }: Display) {
  const points = r.points!.slice(0, 45),
    centres = r.points!.slice(45);
  const j = between(pick, 0, centres.length - 1),
    c = centres[j]!,
    cluster = points.filter((p) => p.group === j);
  const { axis, X, Y } = grid(-3.8, 3.8, -3.05, 3.05, true);
  const old = r.trace!.before!;
  return (
    <>
      <div className="xl-bar">
        <strong>k = {a}</strong>
        <span>
          {t('Round', '轮次')} {b}
        </span>
        <b>{t('45 points', '45 个点')}</b>
      </div>
      <Chart label={centres.map((v, i) => 'C' + i + ' ' + pt(v)).join(', ')}>
        {axis}
        <g clipPath="url(#xp-box)">
          {points.map((p, i) => {
            const z = stage < 2 ? old[r.trace!.assignment![i]!]! : centres[p.group!]!;
            const color = stage < 2 ? r.trace!.assignment![i]! : p.group!;
            return (
              <g key={i} opacity={stage > 0 && j !== color ? 0.56 : 1}>
                {stage !== 0 && (
                  <path
                    d={`M${xy(X(p.x), Y(p.y))}L${xy(X(z.x), Y(z.y))}`}
                    stroke={colors[color]}
                    strokeWidth="1.8"
                    opacity=".63"
                  />
                )}
                <Orb x={X(p.x)} y={Y(p.y)} c={stage ? color : 0} r={6.5} />
              </g>
            );
          })}
          {centres.map((v, i) => {
            const prior = old[i]!,
              current = stage < 2 ? prior : v;
            return (
              <g key={i}>
                {stage === 2 && (
                  <Arrow
                    c={i}
                    path={`M${xy(X(prior.x), Y(prior.y))}L${xy(X(v.x), Y(v.y))}`}
                    weight={5}
                  />
                )}
                <rect
                  x={X(current.x) - 12}
                  y={Y(current.y) - 12}
                  width="24"
                  height="24"
                  transform={`rotate(45 ${xy(X(current.x), Y(current.y))})`}
                  fill={colors[i]}
                  stroke={j === i ? '#fff' : '#031532'}
                  strokeWidth="3"
                />
                <text
                  x={X(current.x)}
                  y={Y(current.y) + 6}
                  textAnchor="middle"
                  fontSize="17"
                  fontWeight="800"
                  fill="#001733"
                >
                  {i}
                </text>
              </g>
            );
          })}
        </g>
      </Chart>
      <div className="xl-bar">
        <span>{t('Inspect centre', '查看中心')}</span>
        <div className="xl-strip">
          {centres.map((_, i) => (
            <button key={i} type="button" onClick={() => inspect(i)} aria-pressed={i === j}>
              C{i}
            </button>
          ))}
        </div>
      </div>
      <Hint
        stage={stage}
        work={
          'C' +
          j +
          ' · ' +
          pt(old[j]!) +
          ' → ' +
          pt(c) +
          ' · ' +
          cluster.length +
          t(' points after reassignment', ' 个点（重新分配后）')
        }
      >
        {t(
          'The diamonds show the incoming centres at the start of this round.',
          '菱形是这一轮开始时的中心。',
        )}
        {t(
          'Each point takes the colour of its nearest incoming centre.',
          '按本轮开始时最近的中心给每个点着色。',
        )}
        {t(
          'The new diamond is the mean of the assigned points. A stationary diamond may already be at the mean.',
          '新菱形移到本组样本的均值处。没有移动的菱形可能已经位于均值。',
        )}
        {t(
          'After the update, a new neighbour may now be closer. Compare the colours with the previous assignment.',
          '更新后，有的点会更靠近另一个中心。对照上轮分配后的颜色。',
        )}
      </Hint>
    </>
  );
}
export function Tree({ r, a, b, t, stage }: Display) {
  const pts = r.points!,
    sides = splitScore(pts, a);
  return (
    <>
      <div className="xl-bar">
        <span style={{ color: blue }}>{t('Class 0', '类别 0')}</span>
        <b>x ≤ {a}</b>
        <span style={{ color: gold }}>{t('Class 1', '类别 1')}</span>
      </div>
      <Chart
        height={363}
        label={
          t('Left and right impurity ', '左右两边不纯度 ') + sides.map((s) => m(s.g)).join(' · ')
        }
      >
        <path d={`M${60 + a * 60} 14V113`} stroke="#fff" strokeDasharray="5 5" strokeWidth="3" />
        {pts.map((p, i) => (
          <g key={i}>
            <text x={60 + 60 * i} y="38" fontSize="20" fill="#d8ecff" textAnchor="middle">
              {i}
            </text>
            <Orb x={60 + 60 * i} y={73} r={17} active={i === b} c={2 * p.y} />
          </g>
        ))}
        <Node x={330} y={137} w={196} c={1} active={stage === 1}>
          {'x ≤ ' + a + ' ?'}
        </Node>
        {sides.map(({ n, n1, g }, i) => {
          const x = 178 + 304 * i;
          return (
            <g key={i}>
              <Arrow path={`M330 162 Q330 187 ${x} 187V214`} on={stage >= 2} c={i * 2} />
              <Node x={x} y={244} w={255} c={i * 2} active={stage === 2}>
                {(i ? t('Right', '右侧') : t('Left', '左侧')) + ' · ' + n}
              </Node>
              <text x={x} y="297" textAnchor="middle" fontSize="21">
                <tspan fill={blue}>{n - n1}</tspan>
                <tspan fill="#c2dffa"> + </tspan>
                <tspan fill={gold}>{n1}</tspan>
              </text>
              <text x={x} y="339" textAnchor="middle" fontSize="24" fill="#fff">
                G = {m(g, 3)}
              </text>
            </g>
          );
        })}
      </Chart>
      <Hint
        stage={stage}
        work={
          sides.map((s) => s.n + '/10 × ' + m(s.g, 3)).join(' + ') +
          ' ≈ ' +
          m(Number(r.stats[1]!.value), 3)
        }
      >
        {t(
          'Numbers above the dots are indices. Set the flip index to −1 to keep all original labels.',
          '点上方是编号。翻转编号设成 −1 可保留原来的标签。',
        )}
        {t(
          'The dashed line divides indices at or below the threshold from those above it.',
          '虚线左边的编号不超过阈值，右边的编号大于阈值。',
        )}
        {t(
          'Count the two colours in each group. The larger child has more weight in the final score.',
          '数一数每组中两种颜色各有几个。孩子的样本越多，最后的权重就越大。',
        )}
        {t(
          'A pure group contributes no impurity. A split with one empty side changes nothing.',
          '纯组不贡献不纯度。若一边为空，切分没有影响。',
        )}
      </Hint>
    </>
  );
}
export function Margin({ r, a, b, t, stage, pick, inspect }: Display) {
  const { axis, X, Y } = grid(-3.4, 3.4, -2.4, 2.4, true);
  const score = (p: Point) => p.x + a * p.y + b;
  const cost = (p: Point) => Math.max(0, 1 - (p.group ? 1 : -1) * score(p));
  const sorted = r.points!.slice().sort((p, q) => cost(q) - cost(p));
  const i = between(pick, 0, sorted.length - 1),
    p = sorted[i]!,
    bad = sorted.filter((p) => cost(p) > 0).length;
  return (
    <>
      <div className="xl-bar">
        <strong>
          {t('Violations', '间隔违例')} {bad} / 30
        </strong>
        <span>
          f = x + {m(a)}y + {m(b)}
        </span>
      </div>
      <Chart label={t('Margin width ', '间隔宽度 ') + m(Number(r.stats[0]!.value), 3)}>
        {axis}
        <g clipPath="url(#xp-box)">
          {[-1, 0, 1].map((n) => (
            <path
              key={n}
              d={`M${xy(X(n + 3 * a - b), Y(-3))}L${xy(X(n - 3 * a - b), Y(3))}`}
              stroke={n ? gold : '#fff'}
              strokeDasharray={n ? '8 6' : undefined}
              opacity={n && stage < 1 ? 0.2 : 1}
              strokeWidth="3"
            />
          ))}
          {sorted.map((p, j) => (
            <g key={j}>
              <Orb x={X(p.x)} y={Y(p.y)} r={7.5} active={i === j} c={p.group ? 2 : 0} />
              {stage >= 2 && cost(p) > 0 && (
                <circle cx={X(p.x)} cy={Y(p.y)} r="11" stroke={coral} strokeWidth="2" fill="none" />
              )}
            </g>
          ))}
        </g>
      </Chart>
      <Pick
        name={t('Rank by hinge loss', '按铰链损失排序')}
        value={i + 1}
        n={30}
        min={1}
        go={(n) => inspect(n - 1)}
      />
      <Hint
        stage={stage}
        work={
          pt(p) +
          ' · ' +
          t('label', '标签') +
          ' ' +
          (p.group ? 1 : '−1') +
          ' · f ≈ ' +
          m(score(p), 3) +
          ' · ℓ ≈ ' +
          m(cost(p), 3)
        }
      >
        {t(
          'The white line has score zero. Blue dots should have negative scores, gold dots positive.',
          '白线上的得分为零。蓝点应为负分，黄点应为正分。',
        )}
        {t(
          'The dashed lines have scores +1 and −1. Moving the bias shifts both lines equally.',
          '两条虚线的得分为 +1 和 −1。改变偏置会让两条线平移相同距离。',
        )}
        {t(
          'Pink rings mark points on the wrong side or inside the margin. Inspect the largest penalty first.',
          '粉圈标出分错的点或落在间隔内的点。从损失最大的开始检查。',
        )}
        {t(
          'The objective adds all hinge losses and half the squared norm. Try reducing the loss by moving one control.',
          '目标函数为所有铰链损失之和加上权重范数平方的一半。试着调整一个参数来降低目标值。',
        )}
      </Hint>
    </>
  );
}
