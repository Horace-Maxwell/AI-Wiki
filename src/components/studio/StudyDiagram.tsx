import { useId, type ReactNode } from 'react';
import {
  edgeSignal,
  flags,
  inputs,
  links,
  mixedRate,
  questionValue,
  range,
  smallNetwork,
  walkSlope,
  weights,
} from '../../lib/question-math';
import { formatBytes, formatNumber } from '../../lib/kv-lab';
import {
  distribution,
  items,
  percent,
  round as r,
  totals,
  type Example,
} from '../../lib/study-frames';

export type DiagramProps = { id: Example; n: number; phase: number; zh: boolean; compact: boolean };
const colors = {
  aqua: '#5be5ff',
  iris: '#baafff',
  amber: '#ffcd66',
  lime: '#65eec2',
  slate: '#b3c9eb',
};
type Hue = keyof typeof colors;
const palette = {
  aqua: ['#9bfaff', '#1aa7ff', '#0b4699', '#0b9eff'],
  iris: ['#fff', '#a181ff', '#31339e', '#7465f7'],
  amber: ['#fff1bd', '#ffb12a', '#995500', '#f7a010'],
  lime: ['#cfffee', '#0cba9e', '#075e65', '#23f6c4'],
  slate: ['#bcd1fa', '#456293', '#213966', '#344d77'],
};
type Point = [x: number, y: number];

function Illustration({
  uid,
  dim,
  children,
  label,
}: {
  uid: string;
  dim: string;
  children: ReactNode;
  label: string;
}) {
  return (
    <svg className="study-art" viewBox={'0 0 ' + dim} role="img" aria-label={label}>
      <defs>
        {Object.entries(palette).map(([key, [light, mid, dark, glow]]) => (
          <g key={key}>
            <radialGradient id={uid + key} cx=".53" cy=".53" r=".55" fx=".46" fy=".53">
              <stop stopColor="#0c193c" />
              <stop offset=".45" stopColor="#102351" />
              <stop offset=".73" stopColor={dark} />
              <stop offset=".87" stopColor={mid} />
              <stop offset=".95" stopColor={light} />
              <stop offset="1" stopColor={glow} />
            </radialGradient>
            <linearGradient id={uid + key + '-bar'} x2="0" y2="1">
              <stop stopColor={light} />
              <stop offset=".25" stopColor={colors[key as Hue]} />
              <stop offset=".68" stopColor={mid} />
              <stop offset="1" stopColor={glow} />
            </linearGradient>
            <linearGradient id={uid + key + '-panel'} x2=".12" y2="1">
              <stop stopColor={mid} stopOpacity=".54" />
              <stop offset=".5" stopColor={dark} stopOpacity=".37" />
              <stop offset=".76" stopColor="#081736" stopOpacity=".2" />
              <stop offset="1" stopColor={glow} stopOpacity=".38" />
            </linearGradient>
          </g>
        ))}
        <linearGradient id={uid + '-glass'} x1="0" y1="0" x2=".21" y2="1">
          <stop stopColor="white" stopOpacity=".77" />
          <stop offset=".35" stopColor="#f1fdff" stopOpacity=".16" />
          <stop offset=".85" stopColor="#c1ecff" stopOpacity="0" />
        </linearGradient>
      </defs>
      {children}
    </svg>
  );
}
function word(
  x: number,
  y: number,
  value: ReactNode,
  size = 21,
  c: string = '#fff',
  weight = 710,
  stroke = false,
) {
  return (
    <text
      x={x}
      y={y}
      textAnchor="middle"
      dominantBaseline="central"
      fontSize={size}
      fontWeight={weight}
      fill={c}
      {...(stroke
        ? { paintOrder: 'stroke', stroke: '#0f1e40', strokeWidth: 7, strokeLinejoin: 'round' }
        : {})}
    >
      {value}
    </text>
  );
}
function pane(
  uid: string,
  x: number,
  y: number,
  w: number,
  h: number,
  hue: Hue = 'aqua',
  strong = false,
) {
  const rx = Math.min(14, h * 0.25);
  return (
    <g color={colors[hue]} className={strong ? 'trace-lit' : ''}>
      <rect x={x} y={y} width={w} height={h} rx={rx} fill="#09132e" />
      <rect
        x={x}
        y={y}
        width={w}
        height={h}
        rx={rx}
        fill={`url(#${uid}${hue}-panel)`}
        stroke={colors[hue]}
        strokeWidth={strong ? 2.5 : 1.3}
      />
      <path d={`M${x + rx} ${y + 2}h${w - 2 * rx}`} stroke="#fff" strokeWidth={2} opacity=".26" />
    </g>
  );
}
const px = (v: number) => Number(v.toFixed(4));
function arrow(
  a: Point,
  b: Point,
  hue: Hue,
  hot = false,
  from = 0,
  to = 0,
  back = false,
  signal = false,
) {
  const [x, y] = back ? b : a,
    [X, Y] = back ? a : b;
  const angle = Math.atan2(Y - y, X - x);
  const dx = Math.cos(angle),
    dy = Math.sin(angle);
  const end = back ? from : to,
    start = back ? to : from;
  // Chromium and Node can differ in the last ULP of a trigonometric function.
  const ox = px(x + start * dx),
    oy = px(y + start * dy),
    ex = px(X - end * dx),
    ey = px(Y - end * dy);
  const d = `M${ox} ${oy}L${ex} ${ey}`;
  const k = hot ? 1 : 0.76;
  return (
    <g color={colors[hue]} opacity={hot ? 1 : 0.77} className={hot ? 'trace-lit' : undefined}>
      <path d={d} stroke="currentColor" strokeWidth={hot ? 4 : 2.4} strokeLinecap="round" />
      {hot && <path d={d} stroke="#fffdea" strokeWidth="1.75" />}
      <path
        d="M1,0 L-14,-7 L-12,0 L-14,7Z"
        fill="currentColor"
        transform={`translate(${ex},${ey}) rotate(${px((angle * 180) / Math.PI)}) scale(${k})`}
      />
      {signal && (
        <path
          className="trace-signal"
          d={d}
          pathLength="100"
          stroke="#fff"
          strokeDasharray="2 102"
          strokeLinecap="round"
          strokeWidth="5"
        />
      )}
    </g>
  );
}
function sphere(
  uid: string,
  [x, y]: Point,
  rad: number,
  hue: Hue,
  name: string,
  value: string,
  live: boolean,
) {
  return (
    <g transform={`translate(${x},${y})`} color={colors[hue]}>
      <g className={live ? 'trace-orb active' : 'trace-orb'}>
        <circle r={rad} fill={`url(#${uid}${hue})`} stroke="#cbe5ff" strokeWidth="1.8" />
        <ellipse rx={rad * 0.84} ry={rad * 0.49} cy={-rad * 0.42} fill={`url(#${uid}-glass)`} />
        <path
          d={`M${-rad * 0.74},${-rad * 0.48} Q${-rad * 0.28},${-rad * 1.07} ${rad * 0.27},${-rad * 0.84}`}
          fill="none"
          stroke="#fff"
          strokeWidth={rad * 0.04}
          strokeLinecap="round"
        />
      </g>
      <text
        textAnchor="middle"
        y={-rad * 0.235}
        fill="#fff"
        fontFamily="Georgia, serif"
        fontStyle="italic"
        fontWeight="bold"
        fontSize={rad * 0.585}
      >
        {name}
      </text>
      {word(
        0,
        rad * 0.36,
        value,
        rad * (value.length > 4 ? 0.5 : value.length > 3 ? 0.54 : 0.61),
        '#fff',
        820,
      )}
    </g>
  );
}
function Network({ uid, n, phase: s, zh, compact: m }: DiagramProps & { uid: string }) {
  const { hidden, p, gradient } = smallNetwork(n);
  const inp: Point[] = m
    ? [
        [89, 49],
        [295, 49],
      ]
    : [
        [140, 87],
        [140, 237],
      ];
  const mid: Point[] = m
    ? [
        [59, 208],
        [192, 208],
        [325, 208],
      ]
    : [
        [468, 51],
        [468, 162],
        [468, 273],
      ];
  const out: Point = m ? [192, 375] : [809, 162];
  const rad = m ? 36 : 46,
    ro = m ? 43 : 58;
  const backward = s === 3;
  const front = s === 0 || s === 1;
  const signal = hidden[0]! > 0 || !backward;
  const assignment = (v: string, c: Point, primary: boolean, negative: boolean) => {
    const fs = primary ? (m ? 17 : 23) : m ? 17 : 21;
    const w = m ? 39 + v.length * 6 : 46 + v.length * 10;
    const h = m ? 27 : 36;
    return (
      <g>
        {primary && pane(uid, c[0] - w / 2, c[1] - h / 2, w, h, 'amber', true)}
        {word(
          c[0],
          c[1],
          v,
          fs,
          primary ? '#ffe181' : negative ? '#ffaf57' : '#6ce8ff',
          760,
          !primary,
        )}
      </g>
    );
  };
  // Put labels close to the less crowded end of each edge.
  const interp = ([x, y]: Point, [X, Y]: Point, t: number): Point => [
    x + (X - x) * t,
    y + (Y - y) * t,
  ];
  return (
    <>
      {inp.map((a, i) =>
        mid.map((b, j) => {
          const top = i === 0 && j === 0;
          const live = top && signal;
          const value = top ? n : weights[j]![i]!;
          return (
            <g key={i + '-' + j} opacity={!top && backward ? 0.46 : 1}>
              {arrow(
                a,
                b,
                live ? 'amber' : value >= 0 ? 'aqua' : 'iris',
                live,
                rad,
                rad + 1,
                backward && top && signal,
                front || (live && backward),
              )}
            </g>
          );
        }),
      )}
      {mid.map((a, j) => (
        <g key={j} opacity={j && backward ? 0.46 : 1}>
          {arrow(
            a,
            out,
            !j ? 'amber' : links[j]! < 0 ? 'iris' : 'aqua',
            j === 0,
            rad,
            ro + 1,
            backward && j === 0,
            s === 2 || (!j && backward),
          )}
        </g>
      ))}
      {inp.map((a, i) =>
        mid.map((b, j) => {
          const top = i === 0 && j === 0,
            v = top ? n : weights[j]![i]!;
          const pos = interp(a, b, m ? (top ? 0.4 : j === 1 ? 0.39 : 0.29) : top ? 0.46 : 0.287);
          if (m) {
            if (top) pos[0] = 62;
            else if (j === 1) pos[1] += i ? 10 : 14;
            else if (i === 1 && j === 2) pos[0] += 13;
            else if (!i) pos[0] += 2;
            else pos[0] -= 10;
          } else if (top) pos[1] -= 30;
          return (
            <g key={'tag' + i + '-' + j}>
              {assignment((top ? 'w = ' : '') + r(v), pos, top, v < 0)}
            </g>
          );
        }),
      )}
      {mid.map((a, j) => {
        const pos = interp(a, out, m ? 0.41 : 0.47);
        if (!m) pos[1] += j === 2 ? 17 : -17;
        return <g key={j}>{assignment(r(links[j]!), pos, false, links[j]! < 0)}</g>;
      })}
      {inp.map((a, i) => (
        <g key={i}>{sphere(uid, a, rad, 'aqua', 'x' + '₁₂'[i], r(inputs[i]!), s === 0)}</g>
      ))}
      {mid.map((a, i) => (
        <g key={i}>
          {sphere(
            uid,
            a,
            rad,
            'iris',
            'h' + '₁₂₃'[i],
            r(hidden[i]!),
            s === 1 || (i === 0 && backward),
          )}
        </g>
      ))}
      {sphere(uid, out, ro, 'iris', 'p', r(p), s === 2 || s === 3)}
      {word(
        m ? (s === 3 ? 54 : 192) : 809,
        m ? 447 : 251,
        zh ? '目标 1' : 'Target 1',
        m ? 16 : 20,
        '#cde1fc',
        640,
      )}
      {s === 3 && (
        <>
          {word(
            m ? 246 : 812,
            m ? 447 : 47,
            `∂L/∂w = ${r(gradient, 4)}`,
            m ? 17 : 22,
            '#ffda80',
            775,
            true,
          )}
        </>
      )}
    </>
  );
}

function Geometry({ id, n, phase: s, zh, compact: m, uid }: DiagramProps & { uid: string }) {
  const size = m ? 18 : 22;
  if (id === 'overshoot') {
    const path = walkSlope(n, 3);
    const center = m ? 192 : 435;
    const bottom = m ? 276 : 279;
    const point = (w: number): Point => [center + w * (m ? 57 : 132), bottom - w * w * 30];
    const curve = range(121)
      .map((i) =>
        point((i - 60) / 21)
          .map(px)
          .join(','),
      )
      .join(' ');
    const [x, y] = point(path[s]!);
    const direction = x > center ? -1 : 1;
    const labels = m ? 360 : 264;
    return (
      <>
        {range(4).map((i) => (
          <g key={i}>
            <path
              d={`M${m ? 12 : 32} ${bottom - i * 60}H${m ? 372 : 832}`}
              stroke={i ? '#456292' : '#9fbbe8'}
              strokeWidth={i ? 1 : 2}
              strokeDasharray={i ? '4 5' : undefined}
            />
            {word(m ? 14 : 25, bottom - 11 - 60 * i, i * 2, m ? 15 : 17, '#b6cdff')}
          </g>
        ))}
        <path d={`M${center} 24V${bottom + 10}`} stroke="#87a3d2" strokeWidth={1.4} />
        {[-2, -1, 0, 1, 2].map((v) => (
          <g key={v}>{word(point(v)[0], bottom + 20, r(v), m ? 15 : 19, '#d9e9ff')}</g>
        ))}
        <polyline
          points={curve}
          stroke="#55d9ff"
          fill="none"
          strokeWidth={4}
          strokeLinecap="round"
          className="trace-lit"
          color={colors.aqua}
        />
        {word(center, 26, zh ? '损失 w²' : 'Loss w²', size, colors.aqua, 680, true)}
        {word(m ? 359 : 825, bottom + 22, 'w', size, '#d9e9ff')}
        {path.map((v, i) => {
          const b = point(v);
          const a = point(i ? path[i - 1]! : v);
          return (
            <g key={i} opacity={s >= i ? 1 : 0.42}>
              {i !== 0 &&
                Math.hypot(b[0] - a[0], b[1] - a[1]) > 22 &&
                arrow(a, b, 'amber', false, 7, 10, false, s === i)}
              <circle
                cx={b[0]}
                cy={b[1]}
                r={i === s ? 11 : 6}
                fill={i === s ? '#ffbc2a' : '#142650'}
                stroke="#ffdf8f"
                strokeWidth="2"
              />
            </g>
          );
        })}
        {word(
          x + direction * (m ? 34 : 39),
          Math.max(22, y - 24),
          r(path[s]!),
          size,
          colors.amber,
          750,
          true,
        )}
        {!m && (
          <g transform="translate(857,25)">
            {range(4).map((i) => (
              <g key={i}>
                {pane(uid, 0, i * 72, 95, 53, i === s ? 'amber' : 'slate', i === s)}
                {word(47, i * 72 + 26, r(path[i]!), 20)}
              </g>
            ))}
          </g>
        )}
        {m &&
          range(4).map((i) => (
            <g key={i}>
              {pane(uid, 5 + i * 95, labels - 32, 87, 46, s === i ? 'amber' : 'slate')}
              {word(48 + i * 95, labels - 9, r(path[i]!), 17)}
            </g>
          ))}
      </>
    );
  }
  if (id === 'matrix') {
    const base = m ? 177 : 611;
    const unit = m ? 58 : 100;
    const y0 = m ? 243 : 250,
      y1 = y0 - unit;
    const left = base + unit * n,
      right = left + unit;
    const interp = s === 0 ? 0 : 1;
    const activeX = base + unit + unit * n * interp;
    const x = m ? 12 : 46,
      y = m ? 20 : 64;
    const row = m ? 42 : 68;
    return (
      <>
        {range(6).map((i) => (
          <path
            key={i}
            d={`M${base + unit * (i - 2)} ${y1 - 17}V${y0 + 8}`}
            stroke="#5471a0"
            strokeDasharray="5 6"
          />
        ))}
        <path
          d={`M${base} ${y1 - 23}V${y0 + 10}M${base - unit * 2 - 24} ${y0}H${base + unit * 3 + 18}`}
          stroke="#8daee1"
          strokeWidth="2"
        />
        {[-2, -1, 0, 1, 2, 3].map((i) => (
          <g key={i}>{word(base + i * unit, y0 + 22, r(i), m ? 15 : 18, '#c4ddff')}</g>
        ))}
        <path
          d={`M${base} ${y0}V${y1}h${unit}V${y0}Z`}
          stroke={colors.slate}
          strokeDasharray="7 5"
          strokeWidth="2"
          fill="#b3ddff10"
        />
        <path
          d={`M${base} ${y0}L${left} ${y1}H${right}L${base + unit} ${y0}Z`}
          className="trace-lit"
          color={colors.aqua}
          strokeWidth="3.2"
          stroke={colors.aqua}
          fill="#26baff34"
        />
        {Math.abs(n) * unit > 18 &&
          arrow([base + unit, y1], [right, y1], 'amber', s === 1, 6, 7, false, s === 1)}
        <circle cx={activeX} cy={y1} r={9} fill="#ffd566" stroke="#fff" strokeWidth="2" />
        {word(
          Math.max(m ? 48 : 423, Math.min(m ? 329 : 900, activeX)),
          y1 - 26,
          `(${s ? r(n + 1) : 1}, 1)`,
          size,
          colors.amber,
          760,
          true,
        )}
        {[0, 1].map((i) => (
          <g key={i}>
            {pane(
              uid,
              x,
              y + i * (row + 6),
              m ? 148 : 258,
              row,
              s === i + 1 ? 'amber' : 'iris',
              s === i + 1,
            )}
            {word(x + (m ? 39 : 68), y + i * (row + 6) + row / 2, i ? 0 : 1, size)}
            {word(x + (m ? 109 : 189), y + i * (row + 6) + row / 2, i ? 1 : r(n), size)}
          </g>
        ))}
        {word(m ? 192 : 170, m ? 315 : 262, `[1, 1] → [${r(n + 1)}, 1]`, size, colors.aqua)}
        {m && word(265, 63, zh ? '横向错切' : 'x shear', 20, colors.iris)}
      </>
    );
  }
  const { lum, response } = edgeSignal(n);
  const side = m ? 43 : 69,
    gap = m ? 4 : 7;
  const dx = m ? 30 : 31,
    dy = m ? 30 : 55;
  return (
    <>
      {lum.map((v, i) =>
        range(3).map((j) => (
          <g key={i + '-' + j}>
            <rect
              x={dx + i * (side + gap)}
              y={dy + j * (side + gap)}
              width={side}
              height={side}
              rx="7"
              fill={v ? `url(#${uid}aqua-bar)` : '#e1edff'}
              opacity={i < n || i > n + 2 ? 0.58 : 1}
              stroke="#d9fcff"
              strokeWidth="1.7"
            />
            {word(
              dx + i * (side + gap) + side / 2,
              dy + j * (side + gap) + side / 2,
              v,
              size,
              '#061436',
              750,
            )}
          </g>
        )),
      )}
      <g transform={`translate(${dx + n * (side + gap) - gap * 0.76},${dy - gap * 0.76})`}>
        <rect
          width={side * 3 + gap * 3.52}
          height={side * 3 + gap * 3.52}
          rx="12"
          fill="none"
          stroke={colors.amber}
          strokeWidth={4}
          className="trace-lit"
          color={colors.amber}
        />
        {(s === 1 || s === 2) && (
          <rect
            x={gap * 0.48 + (s === 1 ? 0 : 2 * (side + gap))}
            y={gap * 0.45}
            width={side + gap * 0.55}
            height={side * 3 + gap * 2.62}
            fill="#ffb2004c"
            stroke="#ff8f20"
            strokeWidth="3"
            rx="5"
          />
        )}
      </g>
      <g transform={m ? 'translate(18,223)' : 'translate(621,72)'}>
        {word(m ? 71 : 78, -22, zh ? '滤波器' : 'Filter', size, '#e9eeff')}
        {range(3).map((i) =>
          range(3).map((j) => (
            <g key={i + '-' + j}>
              {pane(
                uid,
                52 * i,
                52 * j,
                46,
                46,
                (s === 1 && i === 0) || (s === 2 && i === 2) ? 'amber' : 'slate',
              )}
              {word(23 + 52 * i, 23 + 52 * j, ['−1', '0', '+1'][i], size)}
            </g>
          )),
        )}
        {word(191, 72, '=', 28, colors.aqua)}
        {pane(uid, 230, 17, 110, 110, s === 3 ? 'amber' : 'aqua', s === 3)}
        {word(285, 72, response, 40)}
        {word(285, -20, zh ? '响应' : 'Response', size, '#d5f1ff')}
      </g>
      {word(
        m ? 192 : 771,
        m ? 406 : 280,
        `3 × (${lum[n + 2]} − ${lum[n]}) = ${response}`,
        size,
        colors.amber,
      )}
    </>
  );
}

function Flow({ id, n, phase: s, zh, compact: m, uid }: DiagramProps & { uid: string }) {
  const size = m ? 18 : 23;
  if (id === 'tree') {
    const x = m ? 192 : 480;
    const side = m ? 96 : 243;
    const a: Point = [x, 76];
    const b: Point = [x - side, m ? 256 : 238],
      c: Point = [x + side, b[1]];
    return (
      <>
        {word(x, 24, zh ? '今天的气温' : 'Temperature today', size, colors.slate)}
        {arrow(a, b, n < 20 ? 'amber' : 'slate', n < 20, 28, 41, false, s === 2 && n < 20)}
        {arrow(a, c, n >= 20 ? 'amber' : 'slate', n >= 20, 28, 41, false, s === 2 && n >= 20)}
        {pane(
          uid,
          x - (m ? 104 : 147),
          42,
          m ? 208 : 294,
          70,
          s === 1 ? 'amber' : 'aqua',
          s === 0 || s === 1,
        )}
        {word(x, 77, `${n}°C < 20°C ?`, m ? 23 : 30)}
        {[true, false].map((yes, i) => {
          const pt = yes ? b : c;
          const active = n < 20 === yes;
          const w = m ? 157 : 261;
          return (
            <g key={i} opacity={active ? 1 : 0.62}>
              {word(
                (x + pt[0]) / 2,
                157,
                yes ? (zh ? '是' : 'Yes') : zh ? '否' : 'No',
                size,
                active ? colors.amber : '#e6edff',
                700,
                true,
              )}
              {pane(
                uid,
                pt[0] - w / 2,
                pt[1] - 37,
                w,
                74,
                active ? 'amber' : 'slate',
                s === 3 && active,
              )}
              {word(pt[0], pt[1], (yes ? '40' : '80') + (zh ? ' 杯' : ' cups'), m ? 23 : 32)}
            </g>
          );
        })}
      </>
    );
  }
  if (id === 'loop') {
    const dx = m ? 75 : 185;
    const center = m ? 192 : 480;
    const width = m ? 60 : 132;
    const last = Math.max(n - 1, 0);
    const current = totals[n]!,
      prev = totals[last]!;
    return (
      <>
        {items.map((v, i) => {
          const x = center + (i - 2) * dx;
          const active = i < n,
            end = i === n - 1;
          return (
            <g key={i} opacity={!active ? 0.55 : 1}>
              {word(x, 30, `[${i}]`, size, colors.slate)}
              {pane(
                uid,
                x - width / 2,
                57,
                width,
                72,
                end ? 'amber' : active ? 'aqua' : 'slate',
                s === 1 && end,
              )}
              {word(x, 93, v, m ? 25 : 35)}
              {active && (
                <>
                  {arrow(
                    [x, 137],
                    [x, 173],
                    end ? 'amber' : 'aqua',
                    false,
                    0,
                    2,
                    false,
                    (s === 1 || s === 2) && end,
                  )}
                  {word(x, 198, totals[i + 1], m ? 21 : 29, end ? colors.amber : colors.aqua)}
                </>
              )}
            </g>
          );
        })}
        {pane(
          uid,
          center - (m ? 167 : 254),
          239,
          m ? 334 : 508,
          64,
          s === 3 ? 'amber' : 'iris',
          s >= 2,
        )}
        {word(
          center,
          271,
          n ? `total = ${prev} + ${items[n - 1]} = ${current}` : 'total = 0',
          m ? 21 : 29,
        )}
      </>
    );
  }
  const { tp, fp, posterior } = flags(n);
  const area = m ? 192 : 480;
  const off = m ? 91 : 225;
  const top = m ? 35 : 46,
    middle = m ? 150 : 123,
    last = m ? 249 : 212,
    output = m ? 352 : 292;
  const width = m ? 163 : 296;
  return (
    <>
      {[-1, 1].map((k, i) => {
        const x = area + k * off;
        const c = i ? 'iris' : 'aqua';
        return (
          <g key={k}>
            {arrow([area, top + 17], [x, middle - 29], c, false, 0, 5, false, s === 0)}
            {arrow([x, middle + 24], [x, last - 27], c, false, 2, 3, false, s === i + 1)}
            {arrow([x, last + 23], [area, output - 25], 'amber', false, 0, 4, false, s === 3)}
            {pane(uid, x - width / 2, middle - 26, width, 52, c, s === 0)}
            {pane(uid, x - width / 2, last - 25, width, 50, c, s === i + 1)}
            {word(
              x,
              middle,
              (i ? (zh ? '其他 ' : 'Other ') : zh ? '匹配 ' : 'Match ') +
                (i ? 1000 - n * 10 : n * 10),
              size,
            )}
            {word(x + (m ? 34 : 58), (last + middle) / 2, i ? '10%' : '90%', size, colors[c])}
            {word(
              x,
              last,
              i ? (zh ? '误报 ' : 'False ') + fp : (zh ? '命中 ' : 'True ') + tp,
              size,
              colors[c],
            )}
          </g>
        );
      })}
      {pane(uid, area - 94, top - 27, 188, 54, 'slate')}
      {word(area, top, zh ? '1,000 份文件' : '1,000 files', size)}
      {pane(uid, area - (m ? 151 : 198), output - 26, m ? 302 : 396, 52, 'amber', s === 3)}
      {word(area, output, `${tp} ÷ ${tp + fp} = ${percent(posterior)}`, size, '#ffebac')}
    </>
  );
}
function Distribution({ id, n, phase: s, zh, compact: m, uid }: DiagramProps & { uid: string }) {
  const { scaled, scores, exp, words, probabilities, maximum } = distribution(
    id === 'attention' ? id : 'sample',
    n,
  );
  const att = id === 'attention';
  const w = m ? 360 : 833;
  const x = m ? 12 : 64;
  const row = m ? 77 : 63;
  const y = m ? 68 : 85;
  const shown =
    s === 0 ? scores : s === 1 ? scaled.map((v) => v - maximum) : s === 2 ? exp : probabilities;
  const max = Math.max(...shown, 0),
    min = Math.min(...shown, 0);
  const start = m ? x + 5 : x + 161;
  const available = m ? w - 10 : w - 341;
  const ratio = (v: number) =>
    px(start + ((v - min) * available) / Math.max(s >= 2 ? 1 : max - min, 1e-9));
  return (
    <>
      {word(
        m ? 192 : 480,
        m ? 20 : 26,
        [
          att ? (zh ? '从 here 看过去' : 'Query from “here”') : zh ? '原始得分' : 'Raw scores',
          att
            ? zh
              ? '减去最大值'
              : 'Subtract the maximum'
            : zh
              ? '先除以温度，再减最大值'
              : 'Scale and shift',
          zh ? '指数权重' : 'Exponential weights',
          zh ? '各项占比' : 'Share of the total',
        ][s],
        m ? 19 : 24,
        colors.slate,
      )}
      {words.map((name, i) => {
        const v = shown[i]!,
          cy = y + i * row;
        const chosen = att ? i === 1 : i === 0;
        const c = chosen ? 'amber' : 'aqua';
        const bar = m ? cy + 27 : cy;
        const width = px(Math.abs(ratio(v) - ratio(0)));
        const label =
          s === 3 ? percent(v) : s === 2 && v < 0.0001 ? v.toExponential(2) : r(v, s === 2 ? 4 : 3);
        return (
          <g key={name}>
            {pane(uid, x, cy - (m ? 18 : 23), m ? 104 : 128, m ? 36 : 46, c, chosen)}
            {word(x + (m ? 52 : 64), cy, name, m ? 19 : 23)}
            <rect
              x={start}
              y={bar - (m ? 6 : 10)}
              height={m ? 12 : 20}
              width={available}
              rx={5}
              fill="#263e65"
            />
            <rect
              x={Math.min(ratio(v), ratio(0))}
              y={bar - (m ? 6 : 10)}
              width={width}
              rx={4}
              height={m ? 12 : 20}
              fill={`url(#${uid}${c}-bar)`}
              className="trace-length"
            />
            <line
              x1={ratio(0)}
              x2={ratio(0)}
              y1={bar - (m ? 11 : 16)}
              y2={bar + (m ? 11 : 16)}
              stroke="#eef9ff"
              strokeWidth={1.6}
            />
            {word(m ? 298 : x + w - 78, cy, label, m ? 20 : 23, colors[c])}
          </g>
        );
      })}
    </>
  );
}
function Compare({ id, n, phase: s, zh, compact: m, uid }: DiagramProps & { uid: string }) {
  const w = m ? 356 : 845,
    left = m ? 14 : 54;
  if (id === 'reward') {
    return (
      <>
        {range(4).map((i) => {
          const x = left + (m ? 40 : 98) + i * (m ? 91 : 218),
            y = 181;
          const from = m ? 32 : 55;
          const active = s === i;
          return (
            <g key={i}>
              {i < 3 &&
                arrow(
                  [x, y],
                  [x + (m ? 91 : 218), y],
                  i < s ? 'amber' : 'aqua',
                  false,
                  from,
                  from + 3,
                  false,
                  s === i + 1,
                )}
              {word(
                x,
                43,
                i === 3 ? (zh ? '今天' : 'Today') : zh ? `+${3 - i} 步` : `t + ${3 - i}`,
                m ? 17 : 23,
                colors.slate,
              )}
              <rect
                x={x - from + 6}
                y={125 - 8 * n ** i * 7.6}
                width={(from - 6) * 2}
                height={8 * n ** i * 7.6}
                rx={7}
                fill={`url(#${uid}${active ? 'amber' : 'aqua'}-bar)`}
                opacity={s < i ? 0.55 : 1}
              />
              {pane(uid, x - from, 154, 2 * from, 54, active ? 'amber' : 'iris', active)}
              {word(x, y, r(8 * n ** i), m ? 16 : 25, active ? colors.amber : '#fff')}
            </g>
          );
        })}
        <path d={`M${left} 94.6h${w}`} stroke="#fef1da" strokeDasharray="5 4" opacity=".9" />
        {pane(uid, left + w / 2 - 149, 247, 298, 55, 'amber')}
        {word(
          left + w / 2,
          275,
          `4  ${8 * n ** 3 > 4 ? '<' : '>'}  8 × ${n}³ = ${r(8 * n ** 3)}`,
          m ? 19 : 23,
          colors.amber,
        )}
      </>
    );
  }
  if (id === 'cache') {
    const all = questionValue('cache', n);
    return (
      <>
        {word(left + w / 2, 30, formatNumber(2 ** n) + (zh ? ' 个词元' : ' tokens'), m ? 22 : 27)}
        {[8, 2, 1].map((heads, i) => {
          const y = m ? 70 + i * 99 : 97 + i * 85;
          const start = m ? left : left + 158;
          const width = (m ? w : w - 348) / 8;
          const bar = m ? y + 41 : y;
          return (
            <g key={i}>
              {word(left + 60, y, ['MHA · 8', 'GQA · 2', 'MQA · 1'][i], m ? 18 : 23)}
              {range(8).map((j) => (
                <g key={j} opacity={j < heads ? 1 : 0.28}>
                  {pane(
                    uid,
                    start + j * width + 2,
                    bar - 24,
                    width - 6,
                    22,
                    j < heads && s >= 1 ? 'aqua' : 'slate',
                    s === 1 && j < heads,
                  )}
                  {pane(
                    uid,
                    start + j * width + 2,
                    bar + 2,
                    width - 6,
                    22,
                    j < heads && s >= 2 ? 'iris' : 'slate',
                    s === 2 && j < heads,
                  )}
                  {j < heads && (
                    <>
                      {word(start + (j + 0.5) * width - 1, bar - 13, 'K', 14, colors.aqua)}
                      {word(start + (j + 0.5) * width - 1, bar + 13, 'V', 14, colors.iris)}
                    </>
                  )}
                </g>
              ))}
              {word(
                left + w - (m ? 59 : 88),
                y,
                formatBytes(all[i]!),
                m ? 18 : 23,
                s === 3 || i === 1 ? colors.amber : '#eef3ff',
              )}
            </g>
          );
        })}
      </>
    );
  }
  const { a, b } = mixedRate(n);
  const len = m ? 348 : 676,
    start = m ? 18 : 187;
  return (
    <>
      {word(left + w * 0.5, 26, zh ? '简单题与难题' : 'Easy and hard cases', m ? 20 : 25)}
      {[a, b].map((score, i) => {
        const share = i ? 1 - n / 100 : 0.6;
        const y = i ? (m ? 244 : 215) : 95;
        const easy = i ? 0.95 : 0.9,
          hard = i ? 0.55 : 0.5;
        const height = m ? 43 : 55;
        const at = m ? y + 44 : y;
        const total = s === 3;
        return (
          <g key={i}>
            {word(m ? 40 : 97, y, total || !m ? 'AB'[i] : i ? 'B' : 'A', m ? 22 : 29)}
            <rect x={start} y={at - height / 2} width={len} height={height} rx={8} fill="#283d61" />
            {total ? (
              <rect
                className="trace-length"
                x={start}
                y={at - height / 2}
                width={len * score}
                height={height}
                fill={`url(#${uid}aqua-bar)`}
                rx={7}
              />
            ) : (
              <>
                {[
                  [0, share, easy, 'aqua'],
                  [share, 1 - share, hard, 'iris'],
                ].map(([offset, part, rate, hue], j) => {
                  const width = px(len * Number(part));
                  return (
                    <g key={j} opacity={s === 2 || s === j ? 1 : 0.79}>
                      <rect
                        x={start + Number(offset) * len}
                        y={at - height / 2}
                        width={width}
                        height={height}
                        rx={5}
                        fill={`url(#${uid}${hue}-bar)`}
                        className="trace-length"
                      />
                      {width > 66 &&
                        word(
                          start + (Number(offset) + Number(part) / 2) * len,
                          at,
                          s === 2 ? percent(Number(part)) : percent(Number(rate)),
                          m ? 17 : 21,
                          '#071931',
                        )}
                    </g>
                  );
                })}
              </>
            )}
            {word(m ? 301 : 905, y, percent(score), m ? 23 : 22, colors.amber)}
            {word(
              m ? 190 : start + len / 2,
              at + 48,
              (zh ? '简单 ' : 'Easy ') +
                percent(easy) +
                '  ·  ' +
                (zh ? '难 ' : 'Hard ') +
                percent(hard) +
                '  ·  ' +
                (zh ? '难题占 ' : 'Hard mix ') +
                percent(1 - share),
              m ? 16 : 20,
              '#c5dbff',
            )}
          </g>
        );
      })}
    </>
  );
}
export function StudyDiagram(props: DiagramProps) {
  const uid = 'scene' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const { id, compact: m, phase: s, zh } = props;
  const Draw =
    id === 'network'
      ? Network
      : id === 'matrix' || id === 'edge' || id === 'overshoot'
        ? Geometry
        : id === 'loop' || id === 'base' || id === 'tree'
          ? Flow
          : id === 'sample' || id === 'attention'
            ? Distribution
            : Compare;
  const mobileHeight = {
    network: 468,
    edge: 440,
    overshoot: 389,
    matrix: 358,
    base: 398,
    loop: 332,
    tree: 328,
    cache: 354,
    attention: 363,
    sample: 363,
    reward: 332,
    confound: 365,
  };
  return (
    <Illustration
      label={
        zh
          ? `计算步骤 ${s + 1}，下方有本步详解`
          : `Calculation step ${s + 1}. Details follow the diagram.`
      }
      uid={uid}
      dim={m ? '384 ' + mobileHeight[id] : '960 332'}
    >
      <Draw {...props} uid={uid} />
    </Illustration>
  );
}
