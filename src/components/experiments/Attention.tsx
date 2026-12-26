import {
  signals,
  vectors,
  text,
  metric as m,
  sum,
  type Display,
} from '../../lib/experiment-inspect';
import { Chart, Node, Arrow, Hint, Strip, colors } from './Chart';
export default function Attention({ a, b, r, pick, stage, t, set, inspect }: Display) {
  const j = Math.min(2, pick),
    q = vectors[b]!,
    weights = r.matrix![b]!,
    row = r.trace!.output![b]!;
  const dots = vectors.map((k) => sum(k.map((v, d) => v * q[d]!)));
  const logits = dots.map((d) => d / (Math.sqrt(2) * a));
  const parts = weights.map((v, i) => vectors[i]!.map((k) => v * k));
  const active = signals[b]!;
  const percent = (v: number) => m(v * 100, 2) + '%';
  return (
    <>
      <div className="xl-bar">
        <b>{t('Query', '查询')}</b>
        <Strip name={t('Query word', '查询词')} labels={signals} at={b} onPick={(v) => set(a, v)} />
        <strong>Q = {text(q)}</strong>
      </div>
      <Chart
        height={398}
        label={
          active +
          ' ' +
          t('attention weights', '注意力权重') +
          ' ' +
          weights.map(percent).join(', ') +
          ' → ' +
          text(row)
        }
      >
        {signals.map((word, i) => {
          const x = 113 + 217 * i;
          return (
            <g key={i}>
              <Arrow
                c={i}
                path={`M330 55 C330 84 ${x} 60 ${x} 152`}
                on={stage >= 1}
                weight={2 + 7 * weights[i]!}
              />
              <Node x={x} y={113} h={37} w={154} s={22} c={i} active={stage === 2}>
                {stage === 0
                  ? 'K = ' + text(vectors[i]!)
                  : stage === 1
                    ? m(logits[i]!, 3)
                    : percent(weights[i]!)}
              </Node>
              <Node x={x} y={179} w={158} h={43} c={i} active={j === i}>
                {word}
              </Node>
              <text
                fontWeight="610"
                fill={colors[i]}
                x={x}
                textAnchor="middle"
                y="232"
                fontSize="19"
              >
                {text(vectors[i]!)} × {m(weights[i]!, 3)}
              </text>
              <Arrow c={i} path={`M${x} 242V257`} on={stage === 3} />
              <Node x={x} y={282} w={190} h={38} c={i} s={21} dim={stage < 3}>
                {text(parts[i]!, 3)}
              </Node>
              {i < 2 && (
                <text x={x + 108} y="291" fontSize="26" textAnchor="middle" fill="#ebf5ff">
                  +
                </text>
              )}
              <Arrow
                c={i}
                path={`M${x} 303 Q${x} 324 ${x + (i === 1 ? 0 : i === 0 ? 23 : -23)} 324 H330 V338`}
                on={stage === 3}
              />
            </g>
          );
        })}
        <Node x={330} y={32} w={151} h={50} s={28} active={stage === 0}>
          {active}
        </Node>
        <text x="202" y="376" fontSize="22" fontWeight="640" textAnchor="end" fill="#ebf8ff">
          {t('Output', '输出')}
        </text>
        <Node x={330} y={368} w={229} h={46} c={0} active={stage === 3}>
          {text(row)}
        </Node>
      </Chart>
      <div className="xl-bar">
        <span>{t('Trace a key', '跟踪一个键')}</span>
        <Strip name={t('Key', '键')} labels={signals} at={j} onPick={inspect} />
      </div>
      <Hint
        stage={stage}
        work={
          [
            active + ' · ' + signals[j] + ' = ' + dots[j],
            dots[j] + ' ÷ (√2 × ' + a + ') ≈ ' + m(logits[j]!, 4),
            'softmax(' + text(logits, 2) + ') → ' + percent(weights[j]!),
            signals[j] + ' → ' + text(parts[j]!, 4),
          ][stage]
        }
      >
        {t(
          'Multiply matching coordinates, then add. This is a dot product.',
          '对应的分量相乘再相加，这就是点积。',
        )}
        {t(
          'The key has two coordinates. Divide the dot product by √2, then by the temperature.',
          '键有两个分量。先把点积除以 √2，再除以温度。',
        )}
        {t(
          'Exponentiate the three scores and divide by their sum. The row now adds to one.',
          '将三个得分分别取指数，再除以指数总和。这一行相加得 1。',
        )}
        {t(
          'Each key contributes its value times its weight. Add the three first coordinates, then the three second coordinates.',
          '每个键贡献对应的值向量乘以权重。第一列分量相加，再将第二列分量相加。',
        )}
      </Hint>
    </>
  );
}
