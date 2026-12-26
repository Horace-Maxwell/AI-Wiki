import { useId } from 'react';
import type { WorkPicture } from '../../lib/recall';

const white = '#f7fbff',
  aqua = '#51e7ff',
  lilac = '#c4a4ff',
  gold = '#ffcd62',
  mint = '#50efbb',
  pale = '#bfcee8',
  pink = '#ff9685';
const inks = [aqua, lilac, gold, mint, pink];
const points = (n: number) => Array.from({ length: n }, (_, i) => i);
const f = (v: number, d = 3) => String(+v.toFixed(d)).replace('-', '−');
function text(
  x: number,
  y: number,
  value: number | string,
  color = white,
  size = 21,
  space = 460,
  anchor: 'middle' | 'end' | 'start' = 'middle',
) {
  const s = String(value);
  const units = [...s].reduce(
    (n, c) => n + (/[^\x00-\xff]/.test(c) ? 1.02 : /[. 1il]/.test(c) ? 0.4 : 0.7),
    0,
  );
  return (
    <text
      x={x}
      y={y}
      textAnchor={anchor}
      fill={color}
      fontSize={Math.min(size, space / Math.max(1, units))}
      fontWeight={690}
    >
      {s}
    </text>
  );
}
function box(x: number, y: number, w: number, h: number, color: string, opacity = 0.15, r = 10) {
  return (
    <rect
      x={x}
      y={y}
      width={w}
      height={h}
      rx={r}
      fill={color}
      fillOpacity={opacity}
      stroke={color}
      strokeOpacity=".86"
      strokeWidth={1.7}
    />
  );
}
function path(d: string, color: string = white, width = 2, dash?: string) {
  return (
    <path
      d={d}
      stroke={color}
      strokeWidth={width}
      strokeDasharray={dash}
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  );
}
function arrow(x: number, y: number, n: number, color: string, back = false) {
  return (
    <g transform={`translate(${back ? x + n : x} ${y}) scale(${back ? -1 : 1} 1)`}>
      {path(`M0 0h${n} m-8 -6 8 6 -8 6`, color, 3)}
      <circle
        r="3.2"
        cx={0}
        fill="#fff"
        style={{ '--flight': n + 'px' } as React.CSSProperties}
        className="review-pulse"
      />
    </g>
  );
}

function curveGraph(
  scene: Extract<WorkPicture, { type: 'curve' }>,
  clip: string,
  reveal: boolean,
  zh: boolean,
) {
  const { f: fun, low, high, min, max, x, slope, shift, secant } = scene;
  const X = (n: number) => 44 + ((n - low) / (high - low)) * 411,
    Y = (n: number) => 194 - ((n - min) / (max - min)) * 158;
  const point = fun(x);
  const pathOf = (fn: (v: number) => number) => {
    let s = '',
      up = true;
    for (let i = 0; i <= 180; i++) {
      const v = low + ((high - low) * i) / 180;
      const m = fn(v);
      if (!Number.isFinite(m)) {
        up = true;
        continue;
      }
      s += (up ? 'M' : 'L') + X(v).toFixed(3) + ' ' + Y(m).toFixed(3);
      up = false;
    }
    return s;
  };
  const xZero = X(Math.max(low, 0)),
    yZero = Y(Math.max(min, 0));
  const valid = Number.isFinite(point);
  return (
    <>
      {points(5).map((i) => (
        <path
          key={i}
          d={`M44 ${36 + 39.5 * i}H455M${44 + 102.75 * i} 36V194`}
          stroke="#90c0ff36"
          strokeWidth="1.5"
        />
      ))}
      {path(`M44 ${yZero}H455 M${xZero} 34V194`, '#b7cde4', 1.7)}
      {text(35, 42, f(max), pale, 17, 32, 'end')}
      {text(35, 193, f(min), pale, 17, 32, 'end')}
      {text(46, 219, f(low), pale, 17, 42)}
      {text(455, 219, f(high), pale, 17, 44)}
      <g clipPath={`url(#${clip})`}>
        {shift !== undefined &&
          path(
            pathOf((n) => fun(n) + shift),
            lilac,
            2.2,
            '6 5',
          )}
        {path(pathOf(fun), aqua, 4)}
        {valid &&
          slope !== undefined &&
          reveal &&
          path(
            pathOf((n) => point + (n - x) * slope),
            lilac,
            3.5,
          )}
        {reveal && valid && secant !== undefined && (
          <>
            {path(
              pathOf((n) => point + (n - x) * ((fun(x + secant) - point) / secant)),
              mint,
              2.8,
              '7 5',
            )}
            <circle
              cx={X(x + secant)}
              cy={Y(fun(x + secant))}
              r={5.5}
              fill={mint}
              stroke={white}
              strokeWidth={2}
            />
          </>
        )}
        {valid && path(`M${X(x)} 194V${Y(point)}H${xZero}`, gold, 2, '4 4')}
      </g>
      {valid && (
        <circle
          className="review-marker"
          cx={X(x)}
          cy={Y(point)}
          r="7"
          fill={gold}
          stroke={white}
          strokeWidth="2.7"
        />
      )}
      {text(
        243,
        22,
        `x = ${f(x)}      ·      y ${reveal ? (valid ? '≈ ' + f(point) : zh ? '无定义' : 'undefined') : '= ?'}`,
        gold,
        19,
        415,
      )}
    </>
  );
}

export default function RecallGraph({
  picture,
  zh,
  reveal,
}: {
  picture: WorkPicture;
  zh: boolean;
  reveal: boolean;
}) {
  const uid = 'rec-' + useId().replace(/[^a-z0-9]/gi, '');
  const clip = uid + '-plot';
  const t = (en: string, cn: string) => (zh ? cn : en);
  const v = (value: number | string) => (reveal ? value : '?');
  const orb = (x: number, y: number, size: number, i: number, title: string | number) => {
    return (
      <g>
        <circle cx={x} cy={y} r={size + 4} fill={inks[i]} opacity=".16" />
        <circle
          cx={x}
          cy={y}
          r={size}
          fill={`url(#${uid}-${i})`}
          stroke={inks[i]}
          strokeWidth={2.6}
          className="review-marker"
        />
        <path
          d={`M${x - size * 0.75} ${y - size * 0.34}q${size * 0.58} ${-size * 0.9} ${size * 1.3} ${-size * 0.26}`}
          fill="none"
          stroke="#fff"
          opacity=".7"
          strokeWidth={1.8}
        />
        {text(x, y + 8, title, white, 27, 1.7 * size)}
      </g>
    );
  };
  const plot = () => {
    const d = picture;
    switch (d.type) {
      case 'curve':
        return curveGraph(d, clip, reveal, zh);
      case 'flow':
      case 'layers':
        return (
          <>
            {d.values.map((value, i) => {
              const x = 81 + i * 159,
                color = inks[i]!,
                calc = d.type === 'layers';
              return (
                <g key={i}>
                  {text(x, 42, d.names[i]!, color, 21, 142)}
                  {orb(x, 112, 48, i, i === 0 ? value : v(value))}
                  {i < d.values.length - 1 && arrow(x + 55, 112, 49, white)}
                  {calc && i > 0 && arrow(x - 118, 184, 77, gold, true)}
                  {calc && text(x, 193, v(d.weights?.[i] ?? 1), gold, 22, 72)}
                </g>
              );
            })}
            {d.type === 'layers' && text(240, 219, t('Loss gradients', '损失梯度'), pale, 16)}
            {d.type === 'flow' &&
              path('M76 177L76 185Q76 193 84 193H396Q404 193 404 185V177', pale)}
          </>
        );
      case 'slots': {
        const count = d.labels.length;
        const cols = count > 6 ? Math.ceil(count / 2) : count;
        const span = 432 / cols;
        const boxwidth = Math.min(157, span - 9);
        return (
          <>
            {d.labels.map((s, i) => {
              const x = 24 + span * ((i % cols) + 0.5),
                y = count > 6 ? 10 + 104 * Math.floor(i / cols) : 33;
              const active = d.active.includes(i),
                ink = active ? inks[i % 5]! : pale;
              return (
                <g key={i}>
                  {text(x, y + (count > 6 ? 20 : 23), s, ink, 23, boxwidth + 2)}
                  {box(
                    x - boxwidth / 2,
                    y + (count > 6 ? 29 : 40),
                    boxwidth,
                    count > 6 ? 54 : 76,
                    ink,
                    active ? 0.23 : 0.055,
                  )}
                  {text(
                    x,
                    y + (count > 6 ? 65 : 87),
                    v(d.values[i]!),
                    active ? white : pale,
                    28,
                    boxwidth - 6,
                  )}
                  {active && count <= 6 && path(`M${x - 9} ${y + 139}l9 -10 9 10`, ink, 3)}
                </g>
              );
            })}
          </>
        );
      }
      case 'bars': {
        const width = 442 / d.values.length;
        const bar = Math.min(88, width * 0.59);
        return (
          <>
            {points(4).map((i) => (
              <g key={i}>{path(`M22 ${52 + i * 42}H458`, '#86acf53d', 1.6)}</g>
            ))}
            {d.values.map((u, i) => {
              const x = 19 + (i + 0.5) * width,
                h = reveal ? (126 * u) / d.limit : 0;
              const ink = [aqua, gold, lilac, mint, pink][i % 5]!;
              const value = d.percent
                ? u > 0 && u < 0.0005
                  ? '<0.1%'
                  : u < 1 && u >= 0.9995
                    ? '>99.9%'
                    : f(100 * u, 1) + '%'
                : f(u, 3);
              return (
                <g key={i}>
                  <rect
                    x={x - bar / 2}
                    y={52}
                    width={bar}
                    height={126}
                    rx={7}
                    fill={ink}
                    opacity=".08"
                  />
                  {reveal && (
                    <rect
                      x={x - bar / 2}
                      y={178 - h}
                      width={bar}
                      height={h}
                      className="review-bar"
                      rx={Math.min(7, h / 2)}
                      fill={`url(#${uid}-bar-${i % 5})`}
                      stroke={ink}
                    />
                  )}
                  {text(x, 166 - h, v(value), ink, 22, width - 5)}
                  {text(x, 209, d.labels[i]!, white, 20, width - 7)}
                </g>
              );
            })}
            {path('M17 179H463', pale)}
          </>
        );
      }
      case 'shape': {
        const ok = d.b === d.c,
          ink = reveal ? (ok ? mint : pink) : gold;
        return (
          <>
            {[
              [d.a, d.b],
              [d.c, d.d],
            ].map((pair, i) => {
              const m = pair[0]!,
                n = pair[1]!,
                x = i ? 358 : 121,
                cell = 26;
              return (
                <g key={i}>
                  {text(x, 31, `${i ? 'B' : 'A'}    (${m}, ${n})`, i ? lilac : aqua, 21)}
                  {points(m * n).map((k) => {
                    const active = i ? k % n === 0 : k < n;
                    const left = x + ((k % n) - n * 0.5) * cell,
                      top = 108 + (Math.floor(k / n) - m * 0.5) * cell;
                    return (
                      <g key={k}>
                        {box(
                          left,
                          top,
                          cell - 4,
                          cell - 4,
                          active ? ink : pale,
                          active ? 0.66 : 0.07,
                          4,
                        )}
                      </g>
                    );
                  })}
                </g>
              );
            })}
            {text(240, 119, '@', pale, 29)}
            {text(240, 207, reveal ? (ok ? `${d.a} × ${d.d}` : `${d.b} ≠ ${d.c}`) : '?', ink, 24)}
          </>
        );
      }
      case 'bag': {
        const balls = [
          ...Array(d.red).fill(0),
          ...Array(d.blue).fill(1),
          ...Array(d.green).fill(2),
        ];
        return (
          <>
            {text(
              240,
              32,
              t('Red', '红') +
                '  ' +
                d.red +
                '      ' +
                t('Blue', '蓝') +
                '  ' +
                d.blue +
                '      ' +
                t('Green', '绿') +
                '  ' +
                d.green,
              white,
              21,
            )}
            {balls.map((i, k) => {
              const count = balls.length > 10 ? 7 : 5;
              const r = Math.floor(k / count),
                x = 240 + ((k % count) - (Math.min(count, balls.length - r * count) - 1) / 2) * 59,
                y = 85 + r * 74;
              const color = [pink, aqua, mint][i]!;
              const crossed = i === 0 && d.without && reveal;
              return (
                <g key={k}>
                  {orb(x, y, 22, [4, 0, 3][i]!, ['R', 'B', 'G'][i]!)}
                  {crossed && path(`M${x - 22} ${y - 22}l44 44m-44 0 44 -44`, color, 4)}
                </g>
              );
            })}
            {text(
              240,
              214,
              reveal && d.without
                ? t('Possible draws', '可能的球') + '  ' + (d.blue + d.green)
                : t('Total', '总计') + '  ' + balls.length,
              pale,
              18,
            )}
          </>
        );
      }
      case 'grid': {
        return (
          <>
            {text(106, 29, t('Image patch', '图块'), aqua, 19)}
            {text(297, 29, t('Filter', '卷积核'), lilac, 19)}
            {[d.a, d.b].map((m, i) => (
              <g key={i}>
                {m.flat().map((n, k) => {
                  const x = 64 + i * 191 + (k % 3) * 42,
                    y = 66 + Math.floor(k / 3) * 42;
                  return (
                    <g key={k}>
                      {box(
                        x - 19,
                        y - 19,
                        38,
                        38,
                        i ? (n < 0 ? pink : n === 0 ? pale : lilac) : aqua,
                        n === 0 ? 0.05 : 0.36,
                        7,
                      )}
                      {text(x, y + 7, n === -1 ? '−1' : n, white, 21)}
                    </g>
                  );
                })}
              </g>
            ))}
            {text(202, 116, '×', white, 30)}
            {arrow(372, 108, 19, pale)}
            {orb(434, 108, 31, 2, v(d.value))}
            {text(240, 206, t('First column', '起始列') + ' = ' + d.accent, pale, 20)}
          </>
        );
      }
      case 'steps':
        return (
          <>
            {d.values.map((s, i) => {
              const x = 65 + 116 * i,
                active = i === d.active;
              return (
                <g key={i} opacity={active ? 1 : 0.75}>
                  {orb(x, 97, 35, i, i + 1)}
                  {i < 3 && arrow(x + 42, 97, 31, white)}
                  {text(x, 174, v(s), active ? gold : white, 20, 110)}
                  {active && path(`M${x - 26} 188h52`, gold, 3)}
                </g>
              );
            })}
          </>
        );
      case 'fork':
        return (
          <>
            {path('M98 112C150 112 142 57 196 57M98 112C150 112 142 166 196 166', aqua, 3)}
            {path('M275 57C328 57 317 112 371 112M275 166C328 166 317 112 371 112', lilac, 3)}
            {text(60, 49, 'a, b', aqua)}
            {orb(60, 112, 41, 0, `${d.x}, ${d.y}`)}
            {text(155, 42, 'h₁', lilac)}
            {text(155, 196, 'h₂', gold)}
            {orb(236, 57, 40, 1, v(d.h1))}
            {orb(236, 166, 40, 2, v(d.h2))}
            {text(323, 48, '× 1', white, 19)}
            {text(323, 190, '× −2', white, 19)}
            {orb(414, 112, 41, 3, v(d.out))}
            {text(414, 49, 'out', mint)}
          </>
        );
    }
  };
  return (
    <svg
      viewBox="0 0 480 230"
      width="480"
      height="230"
      className="review-plot"
      data-drawing={picture.type}
      aria-hidden="true"
    >
      <defs>
        <clipPath id={clip}>
          <rect x="44" y="36" width="411" height="158" />
        </clipPath>
        {inks.map((ink, i) => (
          <radialGradient id={uid + '-' + i} cx="32%" cy="17%" r="85%" key={ink}>
            <stop offset="0%" stopColor={ink} />
            <stop
              offset=".54"
              stopColor={['#0660b0', '#6241c3', '#b95400', '#007c74', '#b33063'][i]}
            />
            <stop
              offset=".92"
              stopColor={['#043266', '#2e145e', '#8c4206', '#024949', '#77163a'][i]}
            />
            <stop offset="1" stopColor={ink} />
          </radialGradient>
        ))}
        {inks.map((ink, i) => (
          <linearGradient id={uid + '-bar-' + i} key={ink} x1=".5" y1="0" x2=".5" y2="1">
            <stop stopColor={ink} />
            <stop offset="1" stopColor={ink} stopOpacity=".24" />
          </linearGradient>
        ))}
      </defs>
      {plot()}
    </svg>
  );
}
