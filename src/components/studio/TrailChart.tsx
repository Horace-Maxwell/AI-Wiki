import type { Scenario } from '../../data/trails';
import {
  bellman,
  fmt,
  mean,
  newVersion,
  pairs,
  prices,
  ranking,
  scaled,
  signed,
} from '../../lib/path-practice';

const c = '#4df1ff',
  v = '#c5a0ff',
  w = '#ffffff',
  y = '#ffda73',
  red = '#ff9d96',
  g = '#64efba',
  p = '#b5c8ef';
function label(x: number, h: number, value: string | number, color = w, size = 17, weight = 710) {
  return (
    <text x={x} y={h} textAnchor="middle" fontWeight={weight} fontSize={size} fill={color}>
      {value}
    </text>
  );
}
function box(x: number, h: number, width: number, height: number, color: string, fill = 0.13) {
  return (
    <rect
      x={x}
      y={h}
      width={width}
      height={height}
      rx={8}
      fill={color}
      fillOpacity={fill}
      stroke={color}
      strokeOpacity=".72"
      strokeWidth="1.35"
    />
  );
}
function line(d: string, color = p, dash?: string, width = 2) {
  return (
    <path
      d={d}
      stroke={color}
      fill="none"
      strokeWidth={width}
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeDasharray={dash}
    />
  );
}
function node(x: number, h: number, r: number, color: string) {
  return (
    <g className="trail-glow">
      <circle cx={x} cy={h} r={r} fill={color} stroke="#fff" strokeWidth={2.25} />
    </g>
  );
}
function card(x: number, h: number, width: number, top: string, value: string, color: string) {
  return (
    <g>
      {box(x, h, width, 78, color)}
      {label(x + width / 2, h + 24, top, color, 16)}
      {label(x + width / 2, h + 58, value, w, 24)}
    </g>
  );
}

export default function TrailChart({
  scene,
  x,
  zh,
  show,
}: {
  scene: Scenario;
  x: number;
  zh: boolean;
  show: boolean;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const canvas = () => {
    switch (scene) {
      case 'proposal':
        return (
          <>
            <g className="trail-glow">
              {line('M36 118 H354', c, undefined, 3.2)}
              {line('M228 118 H354', v, undefined, 3.2)}
            </g>
            {Array.from({ length: 11 }, (_, i) => (
              <path key={i} d={`M${44 + i * 30} 112v12`} stroke="#fefeff" strokeOpacity=".7" />
            ))}
            {node(74, 118, 8, c)}
            {node(314, 118, 8, v)}
            <g
              transform="rotate(-9 78 60)"
              className="trail-document"
              opacity={show && x === 1 ? 0.38 : 1}
            >
              {[2, 1, 0].map((i) => (
                <rect
                  key={i}
                  x={46 - i * 3}
                  y={14 + i * 4}
                  rx="5"
                  width="61"
                  height="73"
                  fill={['#fdfdff', '#90cafe', '#4166e9'][i]}
                  stroke="#d2edff"
                  strokeWidth="1.6"
                />
              ))}
              {label(76, 46, 'AI', '#40288c', 25, 820)}
              {line('M57 56H96 M57 65H96 M57 74H80', '#809eef', undefined, 3)}
            </g>
            <g transform="translate(146 0)">
              {label(
                44,
                51,
                show && x === 2 ? t('Outcome', '研究成果') : t('Proposal', '提案'),
                show && x === 2 ? y : c,
                19,
              )}
              {line('M5 66h78l-7 -6m7 6 -7 6', w)}
              {label(44, 94, show && x === 2 ? '?' : t('Study', '项目'), v, 19)}
            </g>
            <g
              transform="translate(276 21) rotate(6 40 30)"
              className="trail-calendar"
              opacity={show && x === 0 ? 0.38 : 1}
            >
              <rect
                x="0"
                y="4"
                width="75"
                height="63"
                rx="8"
                fill="#e5eaff"
                stroke="#f5f5ff"
                strokeWidth="2"
              />
              <path d="M0 23V12q0 -8 8 -8H67q8 0 8 8V23Z" fill="#804bf8" />
              {line('M17 0v11M58 0v11', '#dbeaff', undefined, 5)}
              {Array.from({ length: 10 }, (_, i) => (
                <rect
                  key={i}
                  x={8 + (i % 5) * 12.5}
                  y={29 + Math.floor(i / 5) * 15}
                  width={9}
                  height={10}
                  fill={i === 6 ? '#ff7357' : '#8987e7'}
                  rx={2.5}
                />
              ))}
            </g>
            {label(79, 152, t('Aug 1955', '1955 年 8 月'), c, 19)}
            {label(301, 152, t('Summer 1956', '1956 年夏'), v, 19)}
          </>
        );
      case 'validation':
        return (
          <>
            {label(157, 24, t('Selection', '选拔题'), c)}
            {label(307, 24, t('Fresh test', '新题'), y)}
            {[88, 90, 87].map((a, i) => {
              const h = 37 + i * 43,
                b = [86, 84, 83][i]!,
                seen = show && [2, 1, 3][i]! <= x;
              return (
                <g key={i}>
                  {label(34, h + 23, ['A', 'B', 'C'][i]!, i === 1 ? y : w, 21)}
                  {box(84, h, 148, 33, i === 1 ? y : c)}
                  <rect
                    x="85"
                    y={h + 1}
                    width={a * 1.46}
                    height={31}
                    rx={7}
                    fill={i === 1 ? y : c}
                    opacity=".25"
                  />
                  {label(157, h + 23, a + '%', w, 19)}
                  {box(252, h, 112, 33, seen ? y : p)}
                  {label(308, h + 23, seen ? b + '%' : '?', seen ? w : p, 19)}
                </g>
              );
            })}
          </>
        );
      case 'hours':
        return (
          <>
            {label(194, 24, t('Branch A  ·  Tonight', 'A 分馆  ·  今晚'), p)}
            <g transform="translate(69 91)">
              <circle r="49" fill="#0b2451" stroke={c} strokeWidth="2.5" className="trail-glow" />
              {Array.from({ length: 12 }, (_, i) => (
                <path
                  key={i}
                  d="M0 -41v6"
                  stroke="#deebff"
                  strokeWidth="2.5"
                  transform={`rotate(${i * 30})`}
                />
              ))}
              {line('M0 -26V0', w, undefined, 4)}
              {line(x === 2 ? 'M0 0v25' : 'M0 0l-21 12', y, undefined, 5)}
              {node(0, 0, 3, y)}
            </g>
            {[
              t('Bot', '机器人'),
              t('Usual hours', '正常闭馆'),
              t('Today’s notice', '今日公告'),
            ].map((b, i) => (
              <g key={i}>
                {label(211, 61 + i * 40, b, i === x ? c : p, 16)}
                {box(286, 38 + i * 40, 88, 32, i <= x ? c : p)}
                {label(
                  330,
                  61 + i * 40,
                  i <= x ? (i === 2 ? '18:00' : '20:00') : '?',
                  i === x ? y : w,
                  20,
                )}
              </g>
            ))}
          </>
        );
      case 'prices':
        return (
          <>
            {label(94, 22, t('Orders', '订单'), c, 16)}
            {label(277, 22, t('Prices ($)', '单价（美元）'), v, 16)}
            {label(80, 49, t('Pens', '笔'), p, 15)}
            {label(140, 49, t('Pads', '便笺'), p, 15)}
            {label(267, 49, 'X', p)}
            {label(335, 49, 'Y', v)}
            {box(48, 57, 124, 33, c, 0.25)}
            {box(304, 57, 61, 72, v, 0.27)}
            {['A', 'B'].map((order, i) => (
              <g key={order}>
                {label(24, 80 + i * 39, order, i === 0 ? c : p)}
                {label(80, 80 + i * 39, i === 0 ? x : 1, i === 0 ? w : p, 21)}
                {label(140, 80 + i * 39, i === 0 ? 3 : 4, i === 0 ? w : p, 21)}
                {label(217, 80 + i * 39, i === 0 ? t('Pen', '笔') : t('Pad', '便笺'), p, 15)}
                {label(267, 80 + i * 39, i === 0 ? 2 : 3, p, 21)}
                {label(335, 80 + i * 39, i === 0 ? 4 : 2, w, 21)}
              </g>
            ))}
            {line('M183 14V129', '#5681ae', '4 6', 1)}
            {label(
              194,
              155,
              `A × Y  →  ${x} × 4 + 3 × 2 = ${show ? '$' + prices(x)[1] : '?'}`,
              y,
              18,
            )}
          </>
        );
      case 'slope':
        return (
          <>
            {line('M84 84C108 84 101 42 138 42M84 84C108 84 101 125 138 125', c)}
            {line('M250 42C286 42 266 84 303 84M250 125C286 125 266 84 303 84', v)}
            {box(9, 62, 78, 44, c)}
            {label(48, 91, 'w = ' + fmt(x), c, 16)}
            {box(138, 21, 112, 42, v)}
            {box(138, 103, 112, 42, v)}
            {label(194, 49, '(w − 3)²', w, 20)}
            {label(194, 131, '3w', w, 21)}
            {box(303, 62, 74, 44, y)}
            {label(340, 91, 'L', y, 22)}
            {label(
              194,
              91,
              show
                ? signed(2 * (x - 3)) + ' + 3 = ' + fmt(2 * x - 3)
                : t('Add both slopes', '两路斜率相加'),
              y,
              16,
            )}
          </>
        );
      case 'reward':
        return (
          <>
            {line('M113 78h129M218 78Q233 78 248 41H270M218 78Q233 78 248 114H270', p)}
            {label(191, 56, t('Reward +1', '奖励 +1'), y)}
            {box(15, 50, 101, 56, c)}
            {label(66, 85, 'Q = 2', w, 22)}
            {[6, 3].map((a, i) => (
              <g key={a}>
                {box(271, 14 + i * 72, 96, 51, i === 0 ? g : v)}
                {label(319, 47 + i * 72, 'Q = ' + a, w, 21)}
              </g>
            ))}
            {node(219, 78, 5, y)}
            {label(
              192,
              157,
              `γ = ½   ·   α = ${x}   ·   Q′ = ${show ? fmt(bellman(x)) : '?'}`,
              c,
              19,
            )}
          </>
        );
      case 'center':
        return (
          <>
            {label(131, 33, t('Train', '训练集'), c, 20)}
            {label(318, 33, t('Test', '测试集'), y, 20)}
            {line('M256 13V152', p, '4 6', 1.5)}
            {[2, 4, 6, x].map((a, i) => (
              <g key={i}>
                {box([16, 96, 176, 281][i]!, 49, i === 3 ? 76 : 68, 55, i === 3 ? y : c)}
                {label([50, 130, 210, 319][i]!, 85, a, w, 27)}
              </g>
            ))}
            {label(131, 140, t('Mean = ', '均值 = ') + (show ? mean() : '?'), c, 20)}
            {label(318, 140, x + ' − ' + (show ? '4' : '?') + ' = ' + (show ? x - 4 : '?'), y, 18)}
          </>
        );
      case 'rank':
        return (
          <>
            {label(194, 29, t('All eight results, in order', '全部八篇，按排名排列'), p)}
            {ranking.map((a, i) => (
              <g key={i} opacity={i < x ? 1 : 0.52}>
                {label(40 + 44 * i, 60, i + 1, i < x ? w : p, 17)}
                {box(22 + 44 * i, 70, 36, 44, a ? g : red, i < x ? 0.22 : 0)}
                {a
                  ? line(`M${31 + 44 * i} 92l7 8 12 -16`, g, undefined, 3)
                  : line(`M${33 + 44 * i} 85l14 14m0 -14 -14 14`, red, undefined, 3)}
              </g>
            ))}
            <path
              d={`M20 122v7h${40 + 44 * (x - 1)}v-7`}
              stroke={y}
              fill="none"
              strokeWidth="2.4"
            />
            {label(105, 155, t('✓ relevant', '✓ 相关'), g, 16)}
            {label(279, 155, t(`First ${x} returned`, `取前 ${x} 篇`), y, 16)}
          </>
        );
      case 'canary': {
        const { requests, failed } = newVersion(x);
        return (
          <>
            {label(193, 27, t('Requests split by version', '按版本分配请求'), p)}
            <rect x="27" y="41" width="332" height="16" rx="5" fill={c} className="trail-glow" />
            <rect x={359 - 3.32 * x} y="41" width={3.32 * x} height="16" rx="2" fill={y} />
            {card(16, 75, 169, t('Old · errors', '旧版 · 失败数'), '0 / ' + (10000 - requests), c)}
            {card(201, 75, 169, t('New · errors', '新版 · 失败数'), failed + ' / ' + requests, y)}
          </>
        );
      }
      case 'scale':
        return (
          <>
            {card(12, 15, 118, t('Dot', '点积'), '8', c)}
            {card(256, 15, 118, t('Key width', '键维度'), String(x * x), v)}
            {line('M71 93v32h57 M315 93v32h-57', p)}
            {label(193, 49, 'q · k', w, 20)}
            {line('M151 59H235', w)}
            {label(193, 81, '√dₖ', w, 19)}
            {box(129, 106, 128, 46, y, 0.18)}
            {label(193, 137, show ? fmt(scaled(x), 3) : '?', y, 24)}
          </>
        );
      case 'seeds':
        return (
          <>
            {label(53, 25, t('Seed', '种子'), p, 16)}
            {label(174, 25, t('Base', '基线'), c, 16)}
            {label(306, 25, t('Added', '加组件'), v, 16)}
            {pairs.map(([a, b], i) => (
              <g key={i} opacity={i < x ? 1 : 0.38}>
                {label(53, 60 + i * 42, i + 1, p, 19)}
                {box(113, 36 + i * 42, 120, 34, c)}
                {box(247, 36 + i * 42, 120, 34, v)}
                {label(173, 60 + i * 42, a + '%', w, 20)}
                {label(307, 60 + i * 42, b + '%', w, 20)}
                {show && i < x && label(90, 60 + i * 42, signed(b - a), b > a ? g : red, 14)}
              </g>
            ))}
          </>
        );
      case 'shift':
        return (
          <>
            {label(78, 25, t('Train', '训练集'), p)}
            {label(223, 25, t('Held out', '封存集'), y)}
            {label(327, 25, t('Target', '目标'), v)}
            {line('M164 12v140', p, '3 6', 1.4)}
            {[38, 113, 223].map((u, i) => (
              <g key={i}>
                {box(u - 30, 48, 60, 43, i === 2 ? y : c)}
                {box(u - 15, 40, 30, 9, i === 2 ? y : c)}
                <circle
                  cx={u}
                  cy={70}
                  r="13"
                  fill="#0b1640"
                  stroke={i === 2 ? y : c}
                  strokeWidth={2}
                />
                {label(u, 76, ['A', 'B', 'C'][i]!, w, 15)}
              </g>
            ))}
            {label(78, 135, '96%', p, 22)}
            {label(223, 135, x + '%', y, 23)}
            {label(327, 135, '≥ 90%', v, 21)}
            {line(
              show
                ? x >= 90
                  ? 'M306 75l15 14 23 -33'
                  : 'M313 58l30 30m0 -30 -30 30'
                : 'M326 51v39m-14 -25 14 -14 14 14',
              show ? (x >= 90 ? g : red) : v,
              undefined,
              4,
            )}
          </>
        );
    }
  };
  return (
    <svg className="trail-chart" viewBox="0 0 386 170" width="386" height="170" aria-hidden="true">
      {canvas()}
    </svg>
  );
}
