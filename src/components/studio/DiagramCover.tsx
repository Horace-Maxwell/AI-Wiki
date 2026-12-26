import type { ReactNode } from 'react';
import { coverColumns } from '../../lib/cover-grid';
import type { Visual } from '../../lib/visual-library';

/** Cropping a full article figure to 200px makes its type illegible. The twelve
 * starting examples and selected topics have custom pictograms. The rest
 * use a compact per-volume sheet built from the diagram geometry. */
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
    case 'ai-origins-1':
      return (
        <>
          {line('M14 80H266', c)}
          {series(3, (i) => (
            <>
              {line(`M${[39, 203, 239][i]} 80V${i === 1 ? 106 : 55}`, [c, v, y][i])}
              <circle
                cx={[39, 203, 239][i]}
                cy={80}
                r={8}
                fill={[c, v, y][i]}
                stroke="white"
                strokeWidth={2}
              />
              {label(
                [39, 201, 236][i],
                i === 1 ? 128 : 43,
                ['1950', '1955', '1956'][i],
                [c, v, y][i],
                23,
              )}
            </>
          ))}
          {series(4, (i) => (
            <path d={`M${71 + i * 33} 73v14`} stroke={c} strokeWidth="2" />
          ))}
        </>
      );
    case 'ancient-logic-1':
      return (
        <>
          {series(3, (i) => (
            <ellipse
              cx={140 - i * 24}
              cy={78}
              rx={115 - 39 * i}
              ry={65 - 19 * i}
              stroke={[m, c, v][i]}
              fill={['#113b58', '#18356a', '#53358b'][i]}
              strokeWidth={3}
            />
          ))}
          {label(91, 84, 'A')}
          {label(164, 84, 'B')}
          {label(222, 84, 'C')}
          <circle cx="205" cy="50" r="7" fill={y} />
        </>
      );
    case 'leibniz-calculus-1':
      return (
        <>
          {line('M45 35H78Q91 35 91 57V75M45 114H78Q91 114 91 90V75H220', v)}
          {node(38, 35, '1')}
          {node(38, 114, '1')}
          {block(133, 75, '∧', v, 50, 49)}
          {node(228, 75, '1', m)}
          {line('M197 68L205 75L197 82', m)}
        </>
      );
    case 'boolean-logic-history-1':
      return (
        <>
          {series(2, (i) => (
            <circle
              cx={94 + 83 * i}
              cy={78}
              r={63}
              stroke={[c, v][i]}
              fill={['#23dfff42', '#b359ff4d'][i]}
              strokeWidth={3}
            />
          ))}
          {label(74, 84, 'A', c, 27)}
          {label(196, 84, 'B', v, 27)}
          <circle cx="136" cy="77" r="9" fill={y} />
        </>
      );
    case 'babbage-lovelace-1':
      return (
        <>
          {line('M22 118H260', c)}
          {series(5, (i) => (
            <>
              {line(`M${24 + i * 57} 118V${118 - [0, 2, 6, 12, 20][i] * 3.6}`, v)}
              <circle cx={24 + i * 57} cy={118 - [0, 2, 6, 12, 20][i] * 3.6} r="6" fill={y} />
              {label(
                24 + i * 57,
                102 - [0, 2, 6, 12, 20][i] * 3.6,
                String([0, 2, 6, 12, 20][i]),
                '#edfaff',
                22,
              )}
            </>
          ))}
        </>
      );
    case 'hilbert-program-1':
      return (
        <>
          {line('M47 76H102L94 68M102 76L94 84')}
          {node(36, 76, 'P', c)}
          {node(129, 76, 'Q', m)}
          {block(228, 76, '¬ Q', r, 62, 44)}
          {line('M169 66L188 85M188 66L169 85', r)}
        </>
      );
    case 'godel-incompleteness-1':
      return (
        <>
          {series(2, (i) => (
            <rect
              x={19 + 26 * i}
              y={15 + 23 * i}
              width={239 - i * 109}
              height={125 - 46 * i}
              rx={22}
              stroke={[c, v][i]}
              strokeWidth={2.5}
              fill={['#0e2e51', '#301c61'][i]}
            />
          ))}
          {label(104, 83, 'F', v, 30)}
          {label(214, 83, 'G', y, 31)}
          {line('M134 75H191L183 66M191 75L183 85', y)}
        </>
      );
    case 'turing-computability-1':
      return (
        <>
          {series(5, (i) => block(39 + i * 50, 75, i < 3 ? '1' : '', i === 3 ? y : c, 45, 44))}
          {line('M189 16V45L179 35M189 45L199 35', y)}
          {label(189, 129, '+ 1', y, 22)}
        </>
      );
    case 'artificial-neuron-1':
    case 'sigmoid-tanh-1':
      return (
        <>
          {line('M17 125H266M140 136V12', '#6382bf')}
          {line(
            Array.from(
              { length: 101 },
              (_, i) =>
                `${i ? 'L' : 'M'}${20 + 2.4 * i} ${125 - 104 / (1 + Math.exp((50 - i) / 11))}`,
            ).join(' '),
            c,
          )}
          <circle cx="140" cy="73" r="8" fill={y} stroke="#fff" />
        </>
      );
    case 'perceptron-1':
      return (
        <>
          {line('M168 21L247 100', y)}
          {series(4, (i) =>
            node(i % 2 ? 218 : 67, i < 2 ? 119 : 34, i === 3 ? '+' : '−', i === 3 ? m : v),
          )}
        </>
      );
    case 'multilayer-perceptron-1':
      return (
        <>
          {series(6, (i) =>
            line(`M46 ${i % 2 ? 42 : 111}L140 ${27 + 50 * (i % 3)}L238 76`, i % 2 ? v : c),
          )}
          {series(2, (i) => node(46, i ? 42 : 111, i ? 'x₁' : 'x₂'))}
          {series(3, (i) => node(140, 27 + 50 * i, 'h', v))}
          {node(238, 76, 'y', m)}
        </>
      );
    case 'relu-1':
    case 'gelu-silu-1':
    case 'activation-functions-1':
    case 'universal-approximation-1':
    case 'inner-products-1': {
      if (id === 'relu-1')
        return (
          <>
            {line('M20 121H256M139 137V12', '#5978b2')}
            {line('M20 121H139L244 16', m)}
          </>
        );
      if (id === 'activation-functions-1' || id === 'gelu-silu-1')
        return (
          <>
            {line('M19 108H256M140 138V8', '#6f8dc2')}
            {line('M18 110C83 111 97 143 140 108S201 55 249 10', v)}
          </>
        );
      if (id === 'universal-approximation-1')
        return (
          <>
            {line('M21 129Q131 129 258 16', c)}
            {line('M21 129L135 101L258 16', y)}
          </>
        );
      return (
        <>
          {line('M44 9V121H264', '#7e95cb')}
          {line('M44 121L200 27L174 27M200 27L193 50', c)}
          {line('M44 121L243 85L225 79M243 85L230 100', v)}
          {label(125, 41, 'u', c, 25)}
          {label(175, 126, 'v', v, 23)}
        </>
      );
    }
    case 'self-attention-1':
    case 'causal-masking-1': {
      const n = id === 'self-attention-1' ? 3 : 5,
        span = 134 / n;
      return (
        <>
          {series(n * n, (i) => {
            const row = Math.floor(i / n),
              col = i % n;
            return (
              <rect
                x={75 + col * span}
                y={13 + row * span}
                width={span - 6}
                height={span - 6}
                rx={6}
                fill={col > row ? '#152c53' : c}
                stroke={col > row ? '#5574a3' : c}
              />
            );
          })}
        </>
      );
    }
    case 'multihead-attention-1':
      return (
        <>
          {line('M45 75H95Q117 75 117 40H226', c)}
          {line('M45 75H95Q117 75 117 110H226', v)}
          {node(43, 75, 'x')}
          {block(184, 40, 'h₁', c, 76)}
          {block(184, 110, 'h₂', v, 76)}
        </>
      );
    case 'scalars-vectors-1':
      return (
        <>
          {line('M56 10V132H244', '#80a0db')}
          {line('M56 132L143 98L128 96M143 98L136 110', c)}
          {line('M143 98L172 30L158 40M172 30L174 46', v)}
          {line('M56 132L172 30L154 33M172 30L166 49', y)}
          {label(115, 131, 'x', c)}
          {label(178, 72, 'y', v)}
          {label(89, 56, 'x + y', y)}
        </>
      );
    case 'norms-1':
      return (
        <>
          {line('M42 20V122H250', '#86a8df')}
          {line('M42 122L131 32L113 36M131 32L127 50', c)}
          {line('M42 122H191L177 112M191 122L177 132', v)}
          {label(216, 110, '5', v)}
          {label(180, 43, '(3, 3)', c)}
        </>
      );
    case 'rotary-embeddings-1':
      return (
        <>
          <circle cx="140" cy="76" r="63" stroke="#6a99cf" strokeWidth={2} fill="none" />
          {line('M140 76L195 45L182 44M195 45L187 58', c)}
          {line('M140 76L150 14L138 24M150 14L159 28', v)}
          {line('M146 45A31 31 0 0 1 167 61', y)}
          {label(168, 32, 'θ', y, 16)}
        </>
      );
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
export default function DiagramCover({ item }: { item: Pick<Visual, 'id' | 'cover'> }) {
  const drawing = miniature(item.id);
  const { volume, index, length } = item.cover,
    rows = Math.ceil(length / coverColumns);
  const x = ((index % coverColumns) * 100) / (coverColumns - 1),
    y = (Math.floor(index / coverColumns) * 100) / Math.max(1, rows - 1);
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
    <span
      className="diagram-tile"
      aria-hidden="true"
      style={{
        backgroundImage: `url(/covers/${volume}.svg)`,
        backgroundSize: `${coverColumns * 100}% ${rows * 100}%`,
        backgroundPosition: `${x}% ${y}%`,
      }}
    />
  );
}
