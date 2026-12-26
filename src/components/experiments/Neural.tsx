import { metric as m, kernel, type Display } from '../../lib/experiment-inspect';
import {
  Chart,
  Orb,
  Hint,
  Node,
  Arrow,
  Strip,
  grid,
  xy,
  blue,
  gold,
  coral,
  between,
  colors,
} from './Chart';
export function Backward({ a, b, r, t, stage }: Display) {
  const z = a * b,
    p = Math.tanh(z),
    loss = (p - 1) ** 2 / 2,
    grad = (p - 1) * (1 - p * p) * b;
  const { X, Y, path } = grid(-4, 4, -0.16, 2.12);
  const factors = [b, 1 - p * p, p - 1];
  const h = 1e-5;
  const val = (w: number) => (Math.tanh(w * b) - 1) ** 2 / 2;
  const approx = (val(a + h) - val(a - h)) / (2 * h);
  return (
    <>
      <div className="xl-bar">
        <strong>w = {a}</strong>
        <span>x = {b}</span>
        <b>{t('Target', '目标')} = 1</b>
      </div>
      <Chart
        height={439}
        label={
          t('Forward and backward along one weight. Gradient ', '单个权重的前向和反向。梯度 ') +
          m(grad)
        }
      >
        {[
          ['w', a],
          ['wx', z],
          ['tanh', p],
          ['L', loss],
        ].map(([name, v], i) => (
          <g key={i}>
            <text textAnchor="middle" x={85 + 163 * i} y="28" fontSize="22" fill={colors[i]}>
              {name}
            </text>
            <Node x={85 + 163 * i} y={66} w={130} s={22} c={i} active={i === stage}>
              {m(v!, 3)}
            </Node>
            {i < 3 && <Arrow path={`M${151 + 163 * i} 66h30`} on={stage >= i} c={i} />}
            {i < 3 && (
              <g>
                <Arrow
                  path={`M${248 + i * 163} 99 V116 H${85 + i * 163}V99`}
                  c={4}
                  on={stage === 3}
                />
                <text textAnchor="middle" x={166 + i * 163} y="150" fill={coral} fontSize="21">
                  × {m(factors[i]!, 4)}
                </text>
              </g>
            )}
          </g>
        ))}
        <g transform="translate(0 173) scale(1 .79)">
          <path d={`M73 ${Y(0)}H613 M${X(0)} 15V310`} stroke="#6593ca" />
          <defs>
            <clipPath id="x-loss">
              <rect x="68" y="8" width="555" height="298" />
            </clipPath>
          </defs>
          <path d={path(r.line!)} stroke={blue} strokeWidth="4" fill="none" />
          <path
            d={path([-4, 4].map((w) => ({ x: w, y: loss + grad * (w - a) })))}
            stroke={gold}
            strokeWidth="3"
            strokeDasharray="6 6"
            clipPath="url(#x-loss)"
            fill="none"
          />
          <Orb c={2} x={X(a)} y={Y(loss)} active r={10} />
        </g>
        <text x="34" y="196" fontSize="21" fill={blue}>
          L
        </text>
        <text x="616" y="418" fontSize="21" fill="#d7e7ff">
          w
        </text>
        {[-4, -2, 0, 2, 4].map((v) => (
          <text x={X(v)} textAnchor="middle" y="433" fill="#c9e2ff" fontSize="20" key={v}>
            {v}
          </text>
        ))}
      </Chart>
      <Hint
        stage={stage}
        work={
          [
            'w × x = ' + m(z),
            'ŷ = tanh(' + m(z) + ') ≈ ' + m(p),
            'L = (ŷ − 1)² / 2 ≈ ' + m(loss),
            'dL/dw ≈ ' + m(grad, 5) + ' · ' + t('numerical', '数值估计') + ' ≈ ' + m(approx, 5),
          ][stage]
        }
      >
        {t(
          'Move the weight. Each unit change in w changes wx by x.',
          '拖动权重。w 每增加 1，wx 就改变 x。',
        )}
        {t(
          'The activation squeezes the product into (−1, 1). Its slope is 1 − ŷ².',
          '激活函数把乘积压到 (−1, 1) 内。斜率为 1 − ŷ²。',
        )}
        {t(
          'The blue curve is loss as a function of the weight. The slope of the loss with respect to the prediction is ŷ − 1.',
          '蓝线表示损失随权重的变化。损失对预测值的导数为 ŷ − 1。',
        )}
        {t(
          'Read the three multipliers from right to left. Their product gives the slope of the yellow tangent. The numerical check uses w ± 0.00001.',
          '从右往左读三个乘数。它们的乘积就是黄线的斜率。数值核对用 w ± 0.00001。',
        )}
      </Hint>
    </>
  );
}
export function Conv({ a, b, r, t, pick, stage, set }: Display) {
  const cell = between(pick, 0, 8),
    { i, j, input, w, work, answer } = kernel(r, cell);
  const names = [t('Edge', '边缘'), t('Average', '均值'), t('Sharpen', '锐化')];
  return (
    <>
      <div className="xl-bar">
        <strong>{t('Filter', '卷积核')}</strong>
        <Strip at={a} labels={names} name={t('Filter', '卷积核')} onPick={(v) => set(v, b)} />
      </div>
      <Chart
        height={390}
        label={
          names[a] +
          ' · ' +
          t('Row, column', '行、列') +
          ' ' +
          (i + 1) +
          ', ' +
          (j + 1) +
          ' → ' +
          m(answer)
        }
      >
        {[input, w].map((_, ix) => {
          const data = ix ? w : input,
            n = ix ? 68 : 49,
            x = ix ? 482 : 150,
            y = 157,
            k = ix ? 1 : 2;
          return (
            <g key={ix}>
              {data.map((row, h) =>
                row.map((v, l) => {
                  const on = !ix && h >= i && h < i + 3 && l >= j && l < j + 3;
                  return (
                    <g
                      key={h * 5 + l}
                      transform={`translate(${xy(x + (l - k) * n, y + (h - k) * n)})`}
                    >
                      <rect
                        x={-n / 2 + 2}
                        y={-n / 2 + 2}
                        width={n - 4}
                        height={n - 4}
                        rx="7"
                        fill={ix ? '#553e92' : on ? '#106ac8' : v ? '#45628c' : '#142746'}
                        stroke={on ? blue : ix ? '#ad8cff' : '#305b89'}
                      />
                      <text fill="white" y="8" textAnchor="middle" fontSize="23">
                        {v === 1 / 9 ? '1/9' : v}
                      </text>
                    </g>
                  );
                }),
              )}
              {!ix && (
                <rect
                  x={x + (j - 2.5) * n}
                  y={y + (i - 2.5) * n}
                  width={n * 3}
                  height={n * 3}
                  stroke={gold}
                  strokeWidth="4"
                  rx="10"
                  fill="none"
                />
              )}
              <text x={x} y="23" fill={ix ? '#cbbdff' : blue} fontSize="21" textAnchor="middle">
                {ix ? t('Kernel', '卷积核') : t('Image', '图像')}
              </text>
            </g>
          );
        })}
        <text x="322" y="169" fontWeight="700" fontSize="38" textAnchor="middle" fill="#fff">
          ×
        </text>
        <Arrow path="M150 289V305Q150 321 230 321H330V335" on={stage > 1} />
        <Arrow path="M482 289V305Q482 321 426 321H330V335" on={stage > 1} c={1} />
        <Node x={330} y={362} w={330} active={stage === 3}>
          {'Y[' + (i + 1) + ', ' + (j + 1) + '] ≈ ' + m(answer, 4)}
        </Node>
      </Chart>
      <Hint
        stage={stage}
        work={
          t('Row sums', '各行之和') +
          ' · ' +
          work
            .map((row) =>
              m(
                row.reduce((s, v) => s + v, 0),
                3,
              ),
            )
            .join(' + ') +
          ' ≈ ' +
          m(answer, 3)
        }
      >
        {t(
          'Change the centre pixel. Every valid window contains it, but different kernel entries touch it.',
          '改变中心像素。每个有效窗口都包含它，但落在上面的核元素不同。',
        )}
        {t(
          'Select a result cell to move the yellow window. Row and column numbers start at 1.',
          '点击输出格，移动黄色窗口。行号和列号从 1 开始。',
        )}
        {t(
          'Multiply each blue square by the purple square in the same position. The kernel stays upright.',
          '将每个蓝格与对应的紫格相乘。这里不翻转卷积核。',
        )}
        {t(
          'Sum each row of products. Their three totals give the selected pixel.',
          '先把每行的乘积相加，再将三行结果加起来，就是选中的输出值。',
        )}
      </Hint>
    </>
  );
}
export function Recur({ a, b, r, t, stage, pick, inspect }: Display) {
  const at = between(pick, 0, 7),
    p = r.line![at]!,
    input = r.points![at]!.y,
    previous = at ? r.line![at - 1]!.y : 0;
  const { X, Y, axis, path } = grid(0, 8, -2.2, 2.2);
  return (
    <>
      <div className="xl-bar">
        <strong style={{ color: gold }}>{t('Scaled input', '缩放后的输入')}</strong>
        <b style={{ color: blue }}>{t('Hidden state', '隐藏状态')}</b>
      </div>
      <Chart height={354} label={'t = ' + (at + 1) + ', h ≈ ' + m(p.y)}>
        {axis}
        <g transform="translate(67.5 0)">
          <rect x={X(at) - 27} y="24" width="54" height="283" rx="12" fill="#1e8fff36" />
          {r.points!.map((q, i) => (
            <g key={i}>
              <path d={`M${X(i)} ${Y(0)}V${Y(q.y)}`} stroke={gold} strokeWidth="3" />
              <Orb x={X(i)} y={Y(q.y)} c={2} active={i === at && stage === 0} r={7} />
            </g>
          ))}
          <path d={path(r.line!)} fill="none" stroke={blue} strokeWidth="4" />
          {r.line!.map((q, i) => (
            <Orb key={i} x={X(i)} y={Y(q.y)} r={8} active={at === i} />
          ))}
        </g>
      </Chart>
      <div className="xl-bar">
        <span>{t('Step', '时间步')}</span>
        <Strip
          name={t('Step', '时间步')}
          at={at}
          onPick={inspect}
          labels={r.points!.map((_, i) => String(i + 1))}
        />
      </div>
      <Hint
        stage={stage}
        work={
          'h' +
          (at + 1) +
          ' = tanh(' +
          m(input) +
          ' + ' +
          a +
          ' × ' +
          m(previous, 3) +
          ') ≈ ' +
          m(p.y)
        }
      >
        {t('Each amber dot is the input multiplied by ', '每个黄点代表输入乘以 ') + b + '.'}
        {t(
          'Follow the blue line back one position. The previous state is ',
          '沿蓝线往前找一步。前一状态是 ',
        ) +
          m(previous) +
          '.'}
        {t('The recurrent contribution is ', '循环项贡献为 ') +
          m(a * previous) +
          t(
            '. Its sign determines whether it adds or subtracts.',
            '。正负号决定这一项是加还是减。',
          )}
        {t(
          'Apply tanh to the sum. Try changing the sign of the recurrent weight and watch the zero-input steps.',
          '对和取 tanh。把循环权重变号，观察输入为零的各步。',
        )}
      </Hint>
    </>
  );
}
