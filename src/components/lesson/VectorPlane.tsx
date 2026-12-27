import { withReadyControls } from '../withReadyControls';
import { useId, useRef, useState, type PointerEvent } from 'react';
import { add, dot, length, show, type Pair } from '../../lib/lesson-math';
import { vectorExtent, px } from '../../lib/plot-geometry';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import './graph-paper.css';
import Formula, { texNumber as num } from './Formula';

type Directions = [Pair, Pair];
const recipes: Directions = [
  [2, 3],
  [5, 1],
];
const start: Directions = [
  [2, 3],
  [4, 1],
];
const clamp = (v: number) => Math.min(5, Math.max(-5, Math.round(v)));
const text = (v: Pair) => `[${show(v[0])}, ${show(v[1])}]`;

/** Equal units keep right angles meaningful. Freeze the transform during
 * a drag. At rest the view can zoom out for a long sum in any direction. */
function VectorPlane({
  locale,
  mode = 'add',
  names,
}: {
  locale: Locale;
  mode?: 'add' | 'dot';
  names?: [string, string];
}) {
  const zh = locale === 'zh',
    plus = mode === 'add';
  const [vectors, setVectors] = useState<Directions>(plus ? start : recipes);
  const [a, b] = vectors,
    sum = add(a, b),
    score = dot(a, b);
  const [heldExtent, hold] = useState<number>();
  const held = useRef<{ index: 0 | 1; pointer: number; matrix: DOMMatrix; unit: number } | null>(
    null,
  );
  const size = vectorExtent(a, b, plus),
    extent = heldExtent ?? size;
  const unit = 169 / extent;
  const center = 203;
  const X = (v: number) => px(center + v * unit),
    Y = (v: number) => px(center - v * unit);
  const id = useId();
  const move = (i: 0 | 1, value: Pair) =>
    setVectors((old) => (i === 0 ? [value, old[1]] : [old[0], value]));
  const down = (e: PointerEvent<SVGGElement>, i: 0 | 1) => {
    const matrix = e.currentTarget.ownerSVGElement?.getScreenCTM()?.inverse();
    if (!matrix || !e.isPrimary || e.button !== 0) return;
    held.current = { index: i, pointer: e.pointerId, matrix, unit };
    hold(extent);
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  const end = () => {
    held.current = null;
    hold(undefined);
  };
  const drag = (e: PointerEvent<SVGGElement>) => {
    const saved = held.current;
    if (!saved || e.pointerId !== saved.pointer) return;
    const { x, y } = new DOMPoint(e.clientX, e.clientY).matrixTransform(saved.matrix);
    move(saved.index, [clamp((x - center) / saved.unit), clamp((center - y) / saved.unit)]);
  };
  const ticks = Array.from({ length: extent + 1 }, (_, i) => 2 * i - extent);
  const angle =
    length(a) && length(b)
      ? (Math.acos(Math.max(-1, Math.min(1, score / (length(a) * length(b))))) * 180) / Math.PI
      : null;
  const cls = (k: number) => ['ocean', 'mango', 'ice'][k];
  const label = names ?? (zh ? ['箭头 a', '箭头 b'] : ['Arrow a', 'Arrow b']);
  const lines = [...(plus ? [sum] : []), a, b];
  const xName = zh ? '第一个数' : 'First',
    yName = zh ? '第二个数' : 'Second';
  const explain = plus
    ? zh
      ? `从蓝色箭头的终点出发，再走 ${text(b)}，到达 ${text(sum)}。`
      : `Start at the blue tip. Walk ${text(b)} from there to reach ${text(sum)}.`
    : angle === null
      ? zh
        ? '长度为 0 的箭头没有方向。点积为 0，夹角没有定义。'
        : 'A zero vector has no direction. Its dot product is 0 and its angle is undefined.'
      : score === 0
        ? zh
          ? '两支非零箭头互相垂直，点积为 0。'
          : 'The two nonzero arrows are perpendicular. Their dot product is zero.'
        : score > 0
          ? zh
            ? '夹角小于 90°，点积为正。'
            : 'The angle is less than 90°, giving a positive dot product.'
          : zh
            ? '夹角大于 90°，点积为负。'
            : 'The angle is greater than 90°, giving a negative dot product.';
  const options: [string, Directions][] = plus
    ? [
        [zh ? '初始位置' : 'Start over', start],
        [
          zh ? '相互抵消' : 'Cancel out',
          [
            [2, 3],
            [-2, -3],
          ],
        ],
        [
          zh ? '沿同一方向' : 'Same direction',
          [
            [2, 1],
            [4, 2],
          ],
        ],
        [
          zh ? '三四五三角形' : '3–4–5 triangle',
          [
            [3, 0],
            [0, 4],
          ],
        ],
      ]
    : [
        [zh ? '柠檬水' : 'Lemonade', recipes],
        [
          zh ? '可乐' : 'Cola',
          [
            [4, 1],
            [5, 1],
          ],
        ],
        [
          zh ? '直角' : 'Right angle',
          [
            [1, 0],
            [0, 1],
          ],
        ],
        [
          zh ? '反向' : 'Opposite',
          [
            [2, 1],
            [-2, -1],
          ],
        ],
      ];
  const fixed = plus
    ? label
    : [
        a[0] === 4 && a[1] === 1
          ? zh
            ? '可乐'
            : 'Cola'
          : a[0] === 2 && a[1] === 3
            ? label[0]
            : zh
              ? '饮料'
              : 'Drink',
        label[1],
      ];
  const aria = `${fixed[0]} ${text(a)}, ${fixed[1]} ${text(b)}. ${explain}`;
  return (
    <div className="knob math-view vector-lab">
      <div className="pycell-bar vector-presets">
        {options.map(([name, value]) => (
          <button
            key={name}
            type="button"
            aria-pressed={value.every((v, i) => text(v) === text(vectors[i]!))}
            onClick={() => setVectors(value)}
          >
            {name}
          </button>
        ))}
      </div>
      <div className="math-split">
        <svg className="vector-grid" role="img" aria-label={aria} viewBox="-16 0 438 412">
          <defs>
            {[0, 1, 2].map((k) => (
              <marker
                key={k}
                id={id + k}
                viewBox="0 0 16 14"
                refX="14"
                refY="7"
                markerWidth="16"
                markerHeight="14"
                markerUnits="userSpaceOnUse"
                orient="auto"
              >
                <path d="M0 0L15 7 0 14 3 7Z" fill={['#56dfff', '#ffb145', '#e2dcff'][k]} />
              </marker>
            ))}
            <clipPath id={id + 'crop'}>
              <rect x="7" y="7" width="392" height="392" />
            </clipPath>
          </defs>
          {ticks.map((t) => (
            <g key={t}>
              <path
                className={t ? 'paper-grid' : 'paper-axis'}
                d={`M${X(t)} 27V379M27 ${Y(t)}H379`}
              />
              <text x={X(t)} y={398} textAnchor="middle">
                {show(t)}
              </text>
              <text x={24} y={Y(t) + 5} textAnchor="end">
                {show(t)}
              </text>
            </g>
          ))}
          {plus && (
            <path
              className="vector-fill"
              clipPath={`url(#${id}crop)`}
              d={`M${center} ${center}L${X(a[0])} ${Y(a[1])}L${X(sum[0])} ${Y(sum[1])}L${X(b[0])} ${Y(b[1])}Z`}
            />
          )}
          {lines.map((v, k) => {
            const index = (k + (plus ? 2 : 0)) % 3;
            const isSum = index === 2;
            const zero = length(v) === 0;
            const equal = text(a) === text(b);
            return (
              <g
                key={index}
                className={'vector-stroke ' + cls(index)}
                clipPath={`url(#${id}crop)`}
                onPointerDown={isSum ? undefined : (e) => down(e, index as 0 | 1)}
                onPointerMove={drag}
                onPointerUp={end}
                onPointerCancel={end}
                onLostPointerCapture={end}
              >
                {!zero && (
                  <path
                    className="vector-path"
                    markerEnd={`url(#${id}${index})`}
                    d={`M${center} ${center}L${X(v[0])} ${Y(v[1])}`}
                  />
                )}
                <circle
                  cx={X(v[0])}
                  cy={Y(v[1])}
                  className="vector-tip"
                  r={equal && index === 0 ? 13 : 8}
                />
                {!isSum && <circle cx={X(v[0])} cy={Y(v[1])} r="21" className="vector-touch" />}
              </g>
            );
          })}
          <text x={center - 6} y={16} className="axis-label">
            {yName} ↑
          </text>
          <text x="395" y="16" textAnchor="end" className="axis-label">
            {xName} →
          </text>
        </svg>
        <div className="math-inspect">
          {vectors.map((v, i) => (
            <fieldset key={i} className={'vector-input ' + cls(i)}>
              <legend>
                {fixed[i]} <b>{text(v)}</b>
              </legend>
              {([0, 1] as const).map((k) => (
                <Slider
                  key={k}
                  name={k === 0 ? xName : yName}
                  value={v[k]}
                  min={-5}
                  max={5}
                  step={1}
                  onChange={(n) => move(i as 0 | 1, k === 0 ? [n, v[1]] : [v[0], n])}
                />
              ))}
              <small>
                <Formula
                  tex={String.raw`\|\mathbf ${i === 0 ? 'a' : 'b'}\|_2=\sqrt{${num(v[0] ** 2)}+${num(v[1] ** 2)}}${length(v) === Number(length(v).toFixed(2)) ? '=' : '\\approx '}${num(length(v), 2)}`}
                />
              </small>
            </fieldset>
          ))}
          <div className="vector-result">
            <span>{plus ? (zh ? '合向量' : 'Sum') : zh ? '夹角' : 'Angle'}</span>
            <b>
              {plus
                ? text(sum)
                : angle === null
                  ? zh
                    ? '无方向'
                    : 'Undefined'
                  : show(angle, 1) + '°'}
            </b>
          </div>
        </div>
      </div>
      <p className="knob-score" aria-live="polite">
        {plus ? (
          <>
            {zh ? '相加' : 'Sum'} = [{show(a[0])} + {show(b[0])}, {show(a[1])} + {show(b[1])}] ={' '}
            <b>{text(sum)}</b> · {zh ? '长度' : 'Length'} ≈ {show(length(sum))}
          </>
        ) : (
          <>
            {zh ? '得分' : 'Score'} = {show(a[0])} × {show(b[0])} + {show(a[1])} × {show(b[1])} ={' '}
            <b>{show(score)}</b>
          </>
        )}
        <br />
        {explain}
      </p>
    </div>
  );
}

export default withReadyControls(VectorPlane);
