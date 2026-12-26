import { metric as m, pt, type Display } from '../../lib/experiment-inspect';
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
  mint,
  coral,
  between,
} from './Chart';
export function Projection({ r, a, b, stage, t }: Display) {
  const [v, p] = r.points!;
  const u = { x: Math.cos((a * Math.PI) / 180), y: Math.sin((a * Math.PI) / 180) };
  const { X, Y, axis } = grid(-4, 4, -3.4, 3.4, true);
  const projected = r.stats[0]!.value as number;
  const error = Math.hypot(v!.x - p!.x, v!.y - p!.y);
  const ux = 13 * u.x,
    uy = -13 * u.y;
  const dx = X(v!.x) - X(p!.x),
    dy = Y(v!.y) - Y(p!.y),
    d = Math.hypot(dx, dy) || 1;
  const rx = (dx / d) * 13,
    ry = (dy / d) * 13;
  return (
    <>
      <div className="xl-bar">
        <strong>v = {pt(v!)}</strong>
        <b>θ = {a}°</b>
        <span>u ≈ {pt(u)}</span>
      </div>
      <Chart label={t('Projection point ', '投影点 ') + pt(p!)}>
        {axis}
        <g clipPath="url(#xp-box)">
          <path
            d={`M${xy(X(-10 * u.x), Y(-10 * u.y))}L${xy(X(10 * u.x), Y(10 * u.y))}`}
            fill="none"
            stroke={blue}
            strokeDasharray="8 8"
            strokeWidth="2.5"
          />
          <Arrow c={2} path={`M${xy(X(0), Y(0))}L${xy(X(2), Y(b))}`} weight={5} />
          <Arrow
            c={0}
            path={`M${xy(X(0), Y(0))}L${xy(X(p!.x), Y(p!.y))}`}
            on={stage >= 2}
            weight={6}
          />
          <Arrow
            c={3}
            path={`M${xy(X(p!.x), Y(p!.y))}L${xy(X(2), Y(b))}`}
            on={stage === 3}
            dotted
            head={false}
            weight={3}
          />
          {error > 0.46 && (
            <path
              d={`M${xy(X(p!.x) + ux, Y(p!.y) + uy)}l${xy(rx, ry)}l${xy(-ux, -uy)}`}
              fill="none"
              stroke={mint}
              strokeWidth="2"
            />
          )}
          <Orb x={X(p!.x)} y={Y(p!.y)} active={stage === 2} r={7} />
          <Orb x={X(v!.x)} y={Y(v!.y)} c={2} active={!stage} r={6} />
        </g>
        {error > 1e-8 && error < 0.47 && (
          <g>
            <circle cx="164" cy="111" r="60" stroke="#3d8fca" strokeWidth="2.5" fill="#06234f" />
            <path
              d={`M${xy(164 - u.x * 58, 111 + u.y * 58)}L${xy(164 + u.x * 58, 111 - u.y * 58)}`}
              fill="none"
              stroke={blue}
              strokeWidth="3"
            />
            <path
              d={`M164 111l${xy((dx / d) * 46, (dy / d) * 46)}`}
              fill="none"
              stroke={mint}
              strokeWidth="4"
            />
            <Orb x={164} y={111} />
            <Orb x={164 + (dx / d) * 46} y={111 + (dy / d) * 46} c={2} />
            <text x="164" y="195" fill="#e8f4ff" textAnchor="middle" fontSize="18">
              {t('Detail', '局部放大')}
            </text>
          </g>
        )}
        <text x={X(2) + 16} y={Y(b)} fill={gold} fontSize="23">
          v
        </text>
        <text x={X(p!.x) - 24} y={Y(p!.y) + 24} fill={blue} fontSize="23">
          p
        </text>
      </Chart>
      <Hint
        stage={stage}
        work={
          [
            'v = ' + pt(v!),
            'u = [cos θ, sin θ] ≈ ' + pt(u, 3),
            'p = ' + m(projected, 3) + 'u ≈ ' + pt(p!, 3),
            'v − p ≈ ' + pt({ x: 2 - p!.x, y: b - p!.y }, 3),
          ][stage]
        }
      >
        {t(
          'The amber arrow always starts at zero. Change y to raise or lower its tip.',
          '黄色向量从原点出发。调整 y，让箭头升降。',
        )}
        {t('The blue dashed line turns with the unit direction u.', '蓝色虚线随单位方向 u 转动。')}
        {t(
          'The blue dot is the closest point on the line. A negative length puts it behind the unit arrow.',
          '蓝点是直线上最近的点。长度带负号时，投影在单位向量的反方向。',
        )}
        {t(
          'The green segment is what the line cannot represent. Its dot product with u is zero.',
          '绿色线段是这条直线无法表示的部分，它与 u 的内积为零。',
        )}
      </Hint>
    </>
  );
}
export function Bayes({ r, t, a, b, stage }: Display) {
  const size = 10000,
    hit = size * 0.9 * a,
    err = size * (1 - a) * b,
    posterior = hit / (hit + err);
  return (
    <>
      <div className="xl-bar">
        <strong>{t('Expected counts', '期望人数')}</strong>
        <b>{t('Sensitivity', '灵敏度')} 90%</b>
      </div>
      <Chart height={365} label={m(hit) + ' + ' + m(err) + ' → ' + m(posterior * 100) + '%'}>
        {[0, 1].map((i) => {
          const x = 174 + 312 * i,
            c = i ? 0 : 2;
          return (
            <g key={i}>
              <Arrow c={c} path={`M330 49 Q330 65 ${x} 65V88`} on={stage > 0} />
              <Node x={x} y={111} c={c} w={275} h={42} s={20} active={stage === 0}>
                {(i ? t('Without H', '无 H') : t('With H', '有 H')) +
                  ' · ' +
                  m(i ? size * (1 - a) : size * a)}
              </Node>
              <Arrow c={c} path={`M${x} 134V191`} on={stage > 0} />
              <text x={x + 17} y={170} fontSize="22" fill={i ? blue : gold}>
                × {m(i ? b : 0.9)}
              </text>
              <Node x={x} y={215} c={c} w={252} active={stage === 1}>
                {m(i ? err : hit, 2) + ' ' + t('alerts', '次报警')}
              </Node>
              <Arrow
                c={c}
                path={`M${x} 239V249Q${x} 270 ${330 + (i ? 22 : -22)} 270L330 289`}
                on={stage >= 2}
              />
            </g>
          );
        })}
        <Node x={330} y={28} w={235} c={1}>
          {t('Group of 10,000', '共 10,000 人')}
        </Node>
        <Node x={330} y={312} w={374} c={3} active={stage >= 2}>
          {m(hit, 2)} ÷ {m(hit + err, 2)} ≈ {m(posterior * 100, 2)}%
        </Node>
      </Chart>
      <div className="xl-share">
        <span style={{ width: pixel(100 * posterior) + '%', background: gold }} />
      </div>
      <Hint
        stage={stage}
        work={
          t('P(H) = ', 'P(H) = ') +
          m(a * 100, 2) +
          '% → P(H | +) ≈ ' +
          m(Number(r.stats[0]!.value) * 100, 2) +
          '%'
        }
      >
        {t(
          'The prior divides a fictional population into two groups. Fractions are expected counts.',
          '先验把假想人群分为两组。这里展示期望人数，可以有小数。',
        )}
        {t(
          'The amber branch has true alerts. Blue counts false alerts. The two rates have different denominators.',
          '黄色分支表示正确报警，蓝色表示误报，两种比率的分母不同。',
        )}
        {t(
          'Keep both groups of alerts in the denominator. Only the true ones belong in the numerator.',
          '把两组报警都放进分母。只有正确报警进入分子。',
        )}
        {t(
          'Of all the alerts, what share are true? Increase the prior and watch the amber region.',
          '全部报警中有多少是真的？调高先验，观察黄色部分。',
        )}
      </Hint>
    </>
  );
}
export function Descent({ r, a, b, stage, t, pick, inspect }: Display) {
  const points = [...r.points!, { x: Number(r.stats[0]!.value), y: Number(r.stats[1]!.value) }];
  const at = between(pick, 0, 20),
    p = points[at]!,
    prev = points[Math.max(0, at - 1)]!;
  const bound = Math.max(4, ...points.map((x) => Math.abs(x.x))) * 1.04;
  const { axis, X, Y, path } = grid(-bound, bound, 0, bound ** 2);
  const curve = Array.from({ length: 101 }, (_, i) => {
    const x = bound * (i / 50 - 1);
    return { x, y: x * x };
  });
  return (
    <>
      <div className="xl-bar">
        <strong>f(x) = x²</strong>
        <b>η = {a}</b>
        <span>x₀ = {b}</span>
      </div>
      <Chart label={'x = ' + m(p.x) + ', f(x) = ' + m(p.y)}>
        {axis}
        <path d={path(curve)} fill="none" stroke={blue} strokeWidth="4" />
        <path d={path(points.slice(0, at + 1))} stroke={mint} strokeWidth="2.7" fill="none" />
        <path
          d={path(points.slice(at))}
          stroke={mint}
          strokeDasharray="4 6"
          opacity=".65"
          strokeWidth="2"
          fill="none"
        />
        {points.map(
          (v, i) => i !== at && <Orb x={X(v.x)} y={Y(v.y)} c={i < at ? 3 : 1} key={i} r={4.5} />,
        )}
        <g clipPath="url(#xp-box)">
          <path
            d={path(
              [-1, 1].map((x) => ({ x: x * bound, y: prev.y + 2 * prev.x * (x * bound - prev.x) })),
            )}
            fill="none"
            stroke={gold}
            strokeWidth="2.5"
            strokeDasharray="6 6"
          />
        </g>
        <Orb x={X(p.x)} y={Y(p.y)} c={2} active r={10} />
      </Chart>
      <Pick name={t('Inspect update', '查看第几步')} min={0} n={20} value={at} go={inspect} />
      <Hint
        stage={stage}
        work={at ? m(prev.x) + ' − ' + a + ' × ' + m(2 * prev.x) + ' ≈ ' + m(p.x) : 'x₀ = ' + b}
      >
        {t('At update 0 the dot is still at its starting position.', '第 0 步时，点还在起点。')}
        {t(
          'The yellow tangent belongs to the previous point. Its slope is twice the horizontal coordinate.',
          '黄线是上一个点处的切线，其斜率为横坐标的两倍。',
        )}
        {t(
          'The rate controls how far the point moves in the opposite direction to the slope.',
          '沿坡度的反方向走，学习率决定步子大小。',
        )}
        {t(
          'Scrub the updates. The results panel always reports the point after 20 steps.',
          '逐步查看移动过程。结果栏始终显示走完 20 步后的数值。',
        )}
      </Hint>
    </>
  );
}
export function Fit({ r, t, stage, pick, inspect, a }: Display) {
  const i = between(pick, 0, 13),
    pts = r.points!,
    p = pts[i]!;
  const target = Math.sin(3 * p.x),
    prediction = sumAt(p.x, r.trace!.coefficients!);
  const truth = r.line!.map(({ x }) => ({ x, y: Math.sin(3 * x) }));
  const extent = Math.max(1.4, ...[...pts, ...r.line!].map((s) => Math.abs(s.y))) * 1.09;
  const { axis, X, Y, path } = grid(-1, 1, -extent, extent);
  return (
    <>
      <div className="xl-bar">
        <span style={{ color: blue }}>
          {t('Fit', '拟合')} · {a}
        </span>
        <span style={{ color: gold }}>{t('Training dots', '训练点')}</span>
        <span style={{ color: mint }}>sin(3x)</span>
      </div>
      <Chart label={t('Fit and signal', '拟合与信号') + ' · ' + pt(p)}>
        {axis}
        <path d={path(truth)} fill="none" stroke={mint} strokeWidth="3.6" strokeDasharray="9 6" />
        <path
          d={path(r.line!)}
          fill="none"
          stroke={blue}
          strokeWidth="3.6"
          opacity={stage >= 2 ? 1 : 0.28}
        />
        {pts.map((v, j) => (
          <g key={j}>
            <path
              d={`M${X(v.x)} ${Y(v.y)}V${Y(stage === 1 ? Math.sin(3 * v.x) : sumAt(v.x, r.trace!.coefficients!))}`}
              stroke={coral}
              strokeWidth={j === i ? 4 : 1.5}
            />
            <Orb x={X(v.x)} y={Y(v.y)} c={2} active={i === j} r={7} />
          </g>
        ))}
      </Chart>
      <Pick
        name={t('Training point', '训练点')}
        min={1}
        n={14}
        value={i + 1}
        go={(v) => inspect(v - 1)}
      />
      <Hint
        stage={stage}
        work={`x = ${m(p.x, 2)} · y = ${m(p.y, 3)} · sin(3x) = ${m(target, 3)} · ŷ = ${m(prediction, 3)}`}
      >
        {t(
          'The dashed line is the clean wave. We know its exact value at every x.',
          '虚线是真实波形。这里任意 x 的真值都是已知的。',
        )}
        {t(
          'Gold dots include random offsets from the wave. Change the noise amplitude to stretch those offsets.',
          '金色点偏离真实波形。调节噪声幅度可以放大这些偏移。',
        )}
        {t(
          'The polynomial uses only the dots. Compare the pink residuals at adjacent points.',
          '多项式只根据样本点拟合。看相邻点的粉色残差线。',
        )}
        {t(
          'For the second error, compare the fitted curve with the dashed wave at 101 equally spaced locations.',
          '计算第二项误差时，在 101 个等距位置比较拟合曲线与虚线的高度。',
        )}
      </Hint>
    </>
  );
}
const sumAt = (x: number, w: number[]) => w.reduce((s, k, i) => s + k * x ** i, 0);
