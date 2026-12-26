import type { ReactNode } from 'react';
import type { Visual } from '../../lib/visual-library';

/** Cropping a full article figure to 200px makes its type illegible. The twelve
 * starting examples have a short visual summary of the actual calculation. */
function miniature(id: string) {
  const c = '#5be8ff',
    v = '#cb9aff',
    y = '#ffda69',
    r = '#ff8a80',
    m = '#65f2c7';
  function line(path: string, color = c) {
    return (
      <path
        d={path}
        stroke={color}
        strokeWidth="3"
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    );
  }
  function label(x: number, h: number, value: string, color = '#fff', size = 19) {
    return (
      <text x={x} y={h} textAnchor="middle" fill={color} fontSize={size}>
        {value}
      </text>
    );
  }
  function block(x: number, h: number, value: string, color = c, w = 44, height = 38) {
    return (
      <g>
        <rect
          x={x - w / 2}
          y={h - height / 2}
          width={w}
          height={height}
          fill="#0d2049"
          stroke={color}
          strokeWidth={2.4}
          rx={height * 0.36}
        />
        {label(x, h + 6, value, color)}
      </g>
    );
  }
  function node(x: number, h: number, value: string, color = c) {
    return (
      <g>
        <circle cx={x} cy={h} r={20} fill="#102251" stroke={color} strokeWidth={2.4} />
        {label(x, h + 7, value)}
      </g>
    );
  }
  function series(count: number, fn: (i: number) => ReactNode) {
    return Array.from({ length: count }, (_, i) => <g key={i}>{fn(i)}</g>);
  }
  switch (id) {
    case 'backpropagation-1':
      return (
        <>
          {line('M50 76H100C125 76 119 34 158 34S205 76 244 76', c)}
          {line('M100 76C125 76 119 117 158 117S205 76 244 76', v)}
          {node(30, 76, 'w')}
          {node(98, 76, 'u')}
          {block(157, 34, 'u²', c, 59)}
          {block(157, 117, '3u', v, 59)}
          {node(247, 76, 'L', m)}
          {label(65, 60, '× x', c, 15)}
          {label(207, 38, '+', m, 20)}
          {line('M77 76L68 69M77 76L68 83')}
        </>
      );
    case 'transformer-1':
      return (
        <>
          {series(3, (i) => block(51 + 89 * i, 27, 'v' + ['₁', '₂', '₃'][i], [c, v, y][i], 62, 29))}
          {line('M19 122H262', '#83a7dc')}
          {series(3, (i) => (
            <>
              <rect
                x={28 + 89 * i}
                y={i ? 119 : 64}
                width="46"
                height={i ? 3 : 58}
                rx={i ? 1 : 5}
                fill={i ? '#97bfff' : c}
              />
              {label(51 + 89 * i, i ? 106 : 58, i ? '0' : '1', i ? '#cee2ff' : c, 16)}
            </>
          ))}
          {line('M130 57l21 20M151 57l-21 20M219 57l21 20M240 57l-21 20', r)}
        </>
      );
    case 'matrix-multiplication-1':
      return (
        <>
          {series(6, (i) =>
            block(
              28 + (i % 3) * 30,
              49 + Math.floor(i / 3) * 31,
              String([2, 1, 0, 0, 3, 1][i]),
              i < 3 ? y : c,
              26,
              27,
            ),
          )}
          {label(117, 72, '×')}
          {series(6, (i) =>
            block(
              145 + (i % 2) * 30,
              34 + Math.floor(i / 2) * 31,
              String([4, 1, 2, 3, 5, 2][i]),
              i % 2 ? v : y,
              26,
              27,
            ),
          )}
          {label(202, 72, '=')}
          {series(4, (i) =>
            block(
              232 + 32 * (i % 2),
              49 + Math.floor(i / 2) * 31,
              String([10, 5, 11, 11][i]),
              i ? m : y,
              29,
              27,
            ),
          )}
          {label(108, 128, '2 × 4 + 1 × 2 + 0 × 5 = 10', y, 15)}
        </>
      );
    case 'gradient-descent-1':
      return (
        <>
          {series(5, (i) => (
            <ellipse
              cx="136"
              cy="74"
              rx={23 + i * 21}
              ry={10 + i * 10}
              fill="none"
              stroke={['#5dd3ff', '#4d92ef', '#326bd2', '#304895', '#2b417e'][i]}
              strokeWidth="2"
            />
          ))}
          {line('M223 47L195 74', m)}
          {line('M195 74L138 126', r)}
          {series(3, (i) => (
            <circle
              cx={[223, 195, 138][i]}
              cy={[47, 74, 126][i]}
              r="6"
              fill={[y, m, r][i]}
              stroke="white"
            />
          ))}
          {label(240, 33, '20', y)}
          {label(165, 72, '1.8', m)}
          {label(104, 130, '53', r)}
        </>
      );
    case 'bayes-theorem-1':
      return (
        <>
          {line('M139 42L67 91M139 42L214 91')}
          {block(139, 32, '10,000', c, 102)}
          {block(67, 92, '100', r, 82)}
          {block(214, 92, '9,900', m, 89)}
          {label(68, 133, '× 90%', r, 17)}
          {label(184, 133, '× 5%', m, 17)}
        </>
      );
    case 'a-star-1':
      return (
        <>
          {line('M36 75L146 28', '#87a1db')}
          {line('M36 75L138 116L146 28L245 75', y)}
          {node(36, 75, 'S')}
          {node(146, 28, 'A', v)}
          {node(138, 116, 'B', v)}
          {node(245, 75, 'G', m)}
          {label(87, 39, '3', c)}
          {label(79, 122, '1', y)}
          {label(123, 77, '1', y)}
          {label(202, 43, '3', y)}
        </>
      );
    case 'convolution-1':
      return (
        <>
          {series(5, (i) => block(45 + i * 47, 40, String(i + 1), i > 0 && i < 4 ? y : c, 40))}
          {line('M92 63L139 100L186 63', y)}
          {series(3, (i) => (
            <rect
              x={74 + 47 * i}
              y="98"
              width="38"
              height="24"
              rx="6"
              stroke={i === 1 ? y : m}
              strokeWidth="2.6"
              fill={i === 1 ? '#ffc65555' : '#45cfff33'}
            />
          ))}
        </>
      );
    case 'kv-cache-1':
      return (
        <>
          {series(2, (g) => (
            <>
              {series(6, (row) =>
                series(row + 1, (col) => (
                  <rect
                    x={24 + g * 139 + col * 15}
                    y={10 + row * 15}
                    width="12"
                    height="12"
                    rx="3"
                    fill={col === row ? y : g ? m : c}
                  />
                )),
              )}
              {label(63 + g * 130, 123, g ? '12' : '42', g ? m : c, 22)}
            </>
          ))}
          {line('M120 54H143L136 47M143 54L136 61', y)}
        </>
      );
    case 'word2vec-1':
      return (
        <>
          {line('M84 43L194 43M84 103L194 103', v)}
          {line('M84 43L194 103M84 103L194 43', c)}
          {block(58, 43, 'blue', c, 82)}
          {block(58, 103, 'red', r, 82)}
          {block(222, 43, 'bird', y, 81)}
          {block(222, 103, 'fish', y, 81)}
        </>
      );
    case 'rnn-1':
      return (
        <>
          {line('M13 80H267', '#9bb6fc')}
          <path d="M140 15V130" stroke={y} strokeDasharray="5 4" strokeWidth={2} />
          {series(4, (i) => {
            const h = [0.842, 0.338, -0.883, 1.224][i] * 46;
            return (
              <>
                <rect
                  x={23 + 65 * i}
                  y={80 - Math.max(h, 0)}
                  height={Math.abs(h)}
                  width="38"
                  rx="5"
                  fill={i < 2 ? c : v}
                />
                {label(42 + 65 * i, h < 0 ? 67 : 106, 't' + ['₁', '₂', '₃', '₄'][i])}
              </>
            );
          })}
        </>
      );
    case 'decision-trees-1':
      return (
        <>
          {line('M23 119H256', '#718fcd')}
          {line('M32 119Q140 -61 248 119', v)}
          {series(3, (i) => (
            <circle
              cx={[32, 140, 248][i]}
              cy={i === 1 ? 29 : 119}
              fill={i === 1 ? y : c}
              stroke="white"
              r="6"
            />
          ))}
          {label(140, 64, '0.5', y, 20)}
          {label(141, 95, '2p(1 − p)', v, 19)}
        </>
      );
    case 'q-learning-1':
      return (
        <>
          {label(140, 40, '1 + 0.9 × 2 = 2.8', y, 21)}
          {line('M32 82H247L237 74M247 82L237 90')}
          {node(32, 82, '0', c)}
          {block(140, 82, '1.4', m, 61)}
          {block(245, 82, '2.8', y, 58)}
          {label(141, 130, 'α = 0.5', c, 17)}
        </>
      );
  }
}
export default function DiagramCover({ item }: { item: Visual }) {
  const drawing = miniature(item.id);
  return drawing ? (
    <svg
      className="diagram-cover"
      viewBox="0 0 280 154"
      role="presentation"
      aria-hidden="true"
      width="280"
      height="154"
    >
      {drawing}
    </svg>
  ) : (
    <img src={item.image} loading="lazy" width={item.w} height={item.h} alt="" />
  );
}
