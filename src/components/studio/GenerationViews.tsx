import { memo, useMemo } from 'react';
import { MathLine } from './MathLine';
import { contestExample, reverseExample, travelExample } from '../../lib/generation-equations';
import { SlidersHorizontal } from 'lucide-react';
import { type Mark, type Spot } from '../../lib/classic-ml';
import { encode, decode, filled, SIZE, type Filled } from '../../lib/shape-vae';
import { showFine } from '../../lib/lesson-math';
import { noiseIn, type Contest } from '../../lib/generate-lab';
import {
  pathPlot,
  progressFrames,
  reverseParts,
  traceGAN,
  type Way,
} from '../../lib/generation-study';
import { Slider, Choice } from '../lesson/kit';
export const tint = ['#ff9f22', '#2acbff', '#4ff3b0'] as const;
const n = (x: number) => showFine(x, 3);
const pair = (p: Spot) => '(' + p.map(n).join(', ') + ')';
export const planeX = (v: number) => Number((240 + 100 * v).toFixed(2)),
  planeY = (v: number) => Number((240 - 100 * v).toFixed(2));
export const ScatterGrid = memo(function ScatterGrid() {
  return (
    <g>
      <path d="M240 0V480M0 240H480" stroke="#7196c5" strokeOpacity=".5" strokeDasharray="5 5" />
      {Array.from(
        { length: 9 },
        (_, i) =>
          i !== 4 && (
            <path
              key={i}
              stroke="#79d8ff"
              opacity=".35"
              strokeDasharray="1 6"
              d={`M${i * 50 + 40} 0V480M0 ${i * 50 + 40}H480`}
            />
          ),
      )}
      {[-2, -1, 0, 1, 2].map((v) => (
        <g key={v} className="gn-label">
          <text x={planeX(v)} y="468" textAnchor="middle">
            {v}
          </text>
          <text y={planeY(v)} x="9" dy="5">
            {v}
          </text>
        </g>
      ))}
      <text className="gn-label" x="457" y="231">
        x
      </text>
      <text className="gn-label" x="253" y="20">
        y
      </text>
    </g>
  );
});
export const DataPoints = memo(function DataPoints({ marks }: { marks: Mark[] }) {
  return (
    <g>
      {marks.map((m, i) => (
        <circle
          key={i}
          cx={planeX(m.x)}
          cy={planeY(m.y)}
          r="5.7"
          fill={tint[m.side]}
          stroke={m.side ? '#75eeff' : '#ffdd73'}
          strokeWidth="1.4"
          className="gn-data"
        />
      ))}
    </g>
  );
});
export function FocusTrace({
  trail,
  dot,
  guess,
  limit,
}: {
  trail: Spot[];
  dot: Spot;
  guess?: Spot;
  limit: number;
}) {
  const x = planeX(dot[0]),
    y = planeY(dot[1]);
  const outside = Math.max(Math.abs(dot[0]), Math.abs(dot[1])) > limit;
  const project = (a: number) =>
    Math.max(240 - limit * 100 + 17, Math.min(240 + limit * 100 - 17, a));
  const ix = project(x),
    iy = project(y);
  return (
    <g>
      <path
        d={pathPlot(trail, planeX, planeY)}
        stroke="#a8e9ff"
        strokeWidth="2.2"
        fill="none"
        strokeLinejoin="round"
      />
      {trail.map((p, i) => (
        <circle key={i} fill="#eff9ff" cx={planeX(p[0])} cy={planeY(p[1])} r="2.1" />
      ))}
      {guess && (
        <>
          <path
            stroke="#ffd4ea"
            strokeWidth="2.6"
            strokeDasharray="4 3"
            fill="none"
            d={pathPlot([dot, guess], planeX, planeY)}
          />
          <path
            className="gn-guess"
            transform={`translate(${planeX(guess[0])} ${planeY(guess[1])})`}
            d="M0 -10L10 0 0 10 -10 0Z"
            fill="#fe2887"
            stroke="white"
            strokeWidth="2.5"
          />
        </>
      )}
      {outside ? (
        <path
          fill="white"
          transform={`translate(${ix} ${iy}) rotate(${(Math.atan2(y - iy, x - ix) * 180) / Math.PI})`}
          d="M-10 -7L10 0 -10 7Z"
        />
      ) : (
        <>
          <circle
            className="gn-track"
            cx={x}
            cy={y}
            r="10.5"
            fill="#05245299"
            stroke="white"
            strokeWidth="3.2"
          />
          <circle cx={x} cy={y} fill="white" r="3.4" />
        </>
      )}
    </g>
  );
}
const Story = memo(function Story({ sample, index }: { sample: Spot[]; index: number }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 480 480">
      {sample.map(([x, y], i) => (
        <circle key={i} cx={planeX(x)} cy={planeY(y)} r="6.8" fill="#42dfff" />
      ))}
      {sample[index] && (
        <circle
          cx={planeX(sample[index]![0])}
          cy={planeY(sample[index]![1])}
          r="18"
          fill="none"
          stroke="#ffba3a"
          strokeWidth="7"
        />
      )}
    </svg>
  );
});
interface StripProps {
  frames: Spot[][];
  own: number;
  left: number;
  way: Way;
  seek: (v: number) => void;
  zh: boolean;
}
export function Strip({ frames, own, left, way, seek, zh }: StripProps) {
  return (
    <section className="gn-strip">
      <h3>
        {way === 'back'
          ? zh
            ? '从噪声生成样本'
            : 'From noise to a sample'
          : zh
            ? '从样本加到噪声'
            : 'From data to noise'}
      </h3>
      <div>
        {progressFrames(frames.length - 1, way).map((i) => (
          <button type="button" key={i} aria-pressed={left === i} onClick={() => seek(i)}>
            <Story sample={frames[i]!} index={own} />
            <b>t = {i}</b>
          </button>
        ))}
      </div>
    </section>
  );
}
interface MathProps {
  step: number;
  dot: Spot;
  guess: Spot;
  next: Spot;
  keep: number[];
  seed: number;
  own: number;
  fresh: boolean;
  zh: boolean;
}
export function ReverseMath({ step, dot, guess, next, keep, seed, own, fresh, zh }: MathProps) {
  const pieces = useMemo(
    () => reverseParts(step, own, keep, fresh, seed),
    [step, own, keep, fresh, seed],
  );
  if (!pieces) return null;
  const e = noiseIn(dot, guess, keep[step]!);
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const calc = reverseExample(keep[step]!, keep[step - 1]!, pieces, fresh, next);
  return (
    <details className="gn-equation">
      <summary>
        {tr('Rebuild this exact step', '按分量重算这一步')} · t = {step} → {step - 1}
      </summary>
      <p>
        {tr(
          'A belongs to this frame, B to the next cleaner one. Set η to 1 for fresh noise or 0 to reuse the estimate.',
          'A 对应当前帧，B 对应下一帧更干净的点。η 取 1 时加入新噪声，取 0 时只用已有估计。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={tr('How much fresh noise?', '加入多少新噪声？')}
        {...calc.fresh}
      />
      <p>
        {tr(
          'The squared coefficients on estimated and fresh noise add to 1 − B. The new draw z is an independent standard Gaussian.',
          '估计噪声与新噪声的系数平方之和是 1 − B。新噪声 z 独立采自标准正态分布。',
        )}
      </p>
      <MathLine zh={zh} compact label={tr('One reverse step', '反向走一步')} {...calc.move} />
      <p>
        {tr(
          'Each row is a scalar times a pair of coordinates. Add down each column. Rounding can change the final digit.',
          '每行用一个系数乘一对坐标。分别把两列加起来。四舍五入会影响末位。',
        )}
      </p>
      <div className="gn-add">
        {[
          [tr('Clean estimate', '干净点估计'), pieces.clean, guess],
          [tr('Estimated noise', '估计的噪声'), pieces.direction, e],
          [tr('Fresh noise', '新噪声'), pieces.sigma, pieces.noise],
        ].map(([name, k, p]) => {
          const v = p as Spot,
            a = k as number;
          return (
            <div key={String(name)}>
              <span>
                {String(name)}
                <small>
                  {n(a)} × {pair(v)}
                </small>
              </span>
              <b>{n(a * v[0])}</b>
              <b>{n(a * v[1])}</b>
            </div>
          );
        })}
        <div>
          <strong>
            x<sub>t−1</sub>
          </strong>
          <strong>{n(next[0])}</strong>
          <strong>{n(next[1])}</strong>
        </div>
      </div>
      {fresh && step === 1 && (
        <p>
          {tr('At the last step the extra noise has zero weight.', '最后一步的新噪声权重为零。')}
        </p>
      )}
    </details>
  );
}
export function GeneratorPath({ c, z, zh }: { c: Contest; z: Spot; zh: boolean }) {
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const { fake, logit, loss } = traceGAN(c, z);
  const calc = contestExample(logit, loss);
  return (
    <section className="gn-route">
      <h3>{tr('One fixed input, two networks', '一个固定输入，两个网络')}</h3>
      <div className="gn-model-flow">
        <span>
          {tr('Noise z', '噪声 z')}
          <strong>{pair(z)}</strong>
        </span>
        <i>→</i>
        <span>
          G(z)<strong>{pair(fake)}</strong>
        </span>
        <i>→</i>
        <span>
          {tr('Judge logit', '判别器原始分')}
          <strong>{n(logit)}</strong>
        </span>
      </div>
      <MathLine
        zh={zh}
        compact
        label={tr('Judge’s probability of real', '判别器给出的真实概率')}
        {...calc.score}
      />
      <MathLine
        zh={zh}
        compact
        label={tr('Single-point generator loss', '生成器单点损失')}
        {...calc.loss}
      />
      <p>
        {tr(
          'At a score of zero the judge is split evenly. The slope is then −½. Raising the score a little lowers the generator’s loss.',
          '原始分为零时，判别器给真假的概率各一半，斜率是 −½。原始分稍微提高，生成器损失就会下降。',
        )}
      </p>
      <p className="tx-note">
        {tr(
          'The arrow shows the local direction of rising log score. Training averages over a different batch of 32 inputs. This dot can move another way.',
          '箭头是对数分数局部上升的方向。训练用另一批 32 个输入取平均，所以这个点未必沿箭头走。',
        )}
      </p>
    </section>
  );
}

export function Pixels({ p }: { p: number[] }) {
  return (
    <svg aria-hidden="true" viewBox={`0 0 ${SIZE} ${SIZE}`} shapeRendering="crispEdges">
      {p.map((v, i) => (
        <rect
          key={i}
          x={i % SIZE}
          y={Math.floor(i / SIZE)}
          width="1"
          height="1"
          fill="#5bedff"
          opacity={v.toFixed(3)}
        />
      ))}
    </svg>
  );
}
export function LatentTravel({
  to,
  setTo,
  size,
  start,
  time,
  seek,
  zh,
  names,
}: {
  to: Filled;
  setTo: (v: Filled) => void;
  size: number;
  start: Spot;
  time: number;
  seek: (v: number) => void;
  zh: boolean;
  names: Record<Filled, string>;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const target = useMemo(() => encode(filled(to, size)).middle, [to, size]);
  return (
    <section className="gn-journey">
      <h3>
        <SlidersHorizontal size={20} />
        {t('Travel between two encodings', '在两个编码之间移动')}
      </h3>
      <p>
        {t(
          'Choose a destination. Each intermediate image comes from decoding a point on the straight line between two means.',
          '选择终点。中间的每张图，都由解码器根据两个均值连线上的一个点重新画出。',
        )}
      </p>
      <Choice
        name={t('Destination', '终点')}
        value={to}
        onChange={setTo}
        options={(Object.keys(names) as Filled[]).map(
          (k) => [k, (zh ? '终点为' : 'To ') + names[k]] as const,
        )}
      />
      <div className="gn-panels">
        {[0, 25, 50, 75, 100].map((k) => (
          <button key={k} aria-pressed={k === time} type="button" onClick={() => seek(k)}>
            <Pixels p={decode(start.map((v, j) => v + ((target[j]! - v) * k) / 100))} />
            {k}%
          </button>
        ))}
      </div>
      <Slider
        name={t('Distance along the line (%)', '沿线进度 (%)')}
        value={Math.max(time, 0)}
        min={0}
        max={100}
        step={1}
        digits={0}
        onChange={seek}
      />
      <p className="tx-note">
        {pair(start)} → {pair(target)} ·{' '}
        {time >= 0 ? time + '%' : t('Choose a stop to join the line.', '选一站，回到连线上。')}
      </p>
      {time >= 0 && (
        <MathLine
          zh={zh}
          compact
          label={t('From a to b in latent space', '在潜空间里从 a 走向 b')}
          {...travelExample(start, target, time)}
        />
      )}
    </section>
  );
}
