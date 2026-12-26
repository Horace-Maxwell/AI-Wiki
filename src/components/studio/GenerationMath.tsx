import { useMemo } from 'react';
import { type Spot } from '../../lib/classic-ml';
import { type steered, type Sample } from '../../lib/generate-lab';
import { type encode, SIZE } from '../../lib/shape-vae';
import {
  cloudExample,
  forwardExample,
  pixelExample,
  priorExample,
} from '../../lib/generation-equations';
import { MathLine } from './MathLine';
import { Slider } from '../lesson/kit';
import Formula from '../lesson/Formula';
import { showFine } from '../../lib/lesson-math';

interface DotProps {
  zh: boolean;
  dot: Spot;
  k: number;
  m: Sample;
}
export function AddNoiseMath({ zh, k, dot, m, noise }: DotProps & { noise: Spot }) {
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const calc = forwardExample(k, m, noise, dot);
  return (
    <>
      <p>
        {tr(
          'Move the time slider. We reuse one noise draw for this dot, so only the two multipliers change.',
          '拖动时间滑块。同一个点始终用同一份噪声，变的只有两个系数。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={tr('Signal and noise', '信号与噪声的系数')}
        {...calc.weights}
      />
      <MathLine
        zh={zh}
        compact
        label={tr('Follow the horizontal coordinate', '沿水平方向算一次')}
        {...calc.move}
      />
      <p className="tx-note">
        {tr(
          'At step zero, the noise multiplier vanishes. These frames show separate noise levels of one input. Successive steps in a forward Markov chain would draw fresh noise.',
          '第 0 步的噪声系数为零。这里并排比较同一输入在不同噪声水平下的位置。若按正向马尔可夫链逐步前进，每步都要重新采样噪声。',
        )}
      </p>
    </>
  );
}

export function CloudMath({
  zh,
  k,
  m,
  dot,
  seen,
  index,
  strength,
}: DotProps & { seen: ReturnType<typeof steered>; index: number; strength: number }) {
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const calc = cloudExample(k, dot, seen, m, index, strength);
  return (
    <details className="gn-equation gn-cloud">
      <summary>{tr('Why did this cloud win?', '这团云的权重为什么最大？')}</summary>
      <p>
        {tr(
          'Take the first centre in the list. Each centre starts equally likely. Its cloud has a standard deviation of 0.05 on each axis. Shrink the cloud and add noise. The new variance is V and the gap to the observation is r.',
          '看列表里的第一个中心。各中心的初始机会相同，每团云沿两轴的标准差都是 0.05。把云缩小再加噪声，方差变成 V。观测点与新中心相差向量 r。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={tr('Gap to the noisy centre', '到加噪后中心的偏移')}
        {...calc.cloud}
      />
      <p>
        {tr(
          'A small gap earns a larger weight. The denominator counts every centre, even those below the list. We subtract the largest score before exponentiating to keep the sum in range.',
          '距离越小，权重越大。分母会算上没列出的所有中心。程序先减去最高分再取指数，避免数值超出范围。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={tr('First centre’s weight', '第一个中心的权重')}
        {...calc.weight}
      />
      <p>
        {tr(
          'Even a single cloud has width. Shift its clean centre a little along r, then average all the shifted estimates with their weights. This gives u, our estimate before choosing a colour.',
          '一团云也有宽度。先让干净中心沿 r 方向挪一点，再把各团云调整后的位置加权平均。结果 u 是选择颜色前的估计。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={tr('From one cloud to all of them', '从一团云到全部的云')}
        {...calc.adjust}
      />
      {calc.guide ? (
        <>
          <p>
            {tr(
              'Repeat with only the chosen colour to get h. Set strength g to 1 to land at h, or above 1 to go past it.',
              '只用选中颜色的点重算一次，得到 h。强度 g 取 1 时恰好落在 h，大于 1 就会越过去。',
            )}
          </p>
          <MathLine zh={zh} compact label={tr('Colour guidance', '颜色引导')} {...calc.guide} />
        </>
      ) : (
        <p>
          {tr(
            'Without colour guidance, use u directly as the clean estimate.',
            '没有指定颜色时，直接用 u 作为干净点估计。',
          )}
        </p>
      )}
      <p>
        {tr(
          'Solve the forward equation for the noise. This uses our estimate of the clean point, so it gives an estimate of the noise too.',
          '把正向加噪公式移项。代入的是估计的干净点，因此算出来的也是噪声估计。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={tr('Recover a noise estimate', '反推噪声')}
        {...calc.invert}
      />
    </details>
  );
}

function Tile({
  data,
  index,
  onPick,
  caption,
  zh,
}: {
  data: readonly number[];
  index: number;
  onPick: (index: number) => void;
  caption: string;
  zh: boolean;
}) {
  const row = Math.floor(index / SIZE),
    col = index % SIZE;
  return (
    <figure>
      <svg
        viewBox={`0 0 ${SIZE} ${SIZE}`}
        role="img"
        aria-label={
          zh
            ? `${caption}，第 ${row + 1} 行，第 ${col + 1} 列`
            : `${caption}, row ${row + 1}, column ${col + 1}`
        }
        onClick={(e) => {
          const box = e.currentTarget.getBoundingClientRect();
          const cell = (v: number) => Math.max(0, Math.min(SIZE - 1, Math.floor(v * SIZE)));
          onPick(
            cell((e.clientY - box.top) / box.height) * SIZE +
              cell((e.clientX - box.left) / box.width),
          );
        }}
      >
        {data.map((v, j) => (
          <rect
            key={j}
            x={j % SIZE}
            y={Math.floor(j / SIZE)}
            width={1}
            height={1}
            shapeRendering="crispEdges"
            fill="currentColor"
            opacity={v}
          />
        ))}
        <g fill="none">
          <rect
            x={col + 0.06}
            y={row + 0.06}
            width={0.88}
            height={0.88}
            stroke="white"
            strokeWidth={0.27}
          />
          <rect
            x={col + 0.06}
            y={row + 0.06}
            width={0.88}
            height={0.88}
            stroke="#d34812"
            strokeWidth={0.16}
          />
        </g>
      </svg>
      <figcaption>
        {caption}
        <b>{showFine(data[index]!, 4)}</b>
      </figcaption>
    </figure>
  );
}
interface PixelProps {
  input: number[];
  out: readonly number[];
  mean: readonly number[];
  code: ReturnType<typeof encode>;
  zh: boolean;
  pixel: number;
  pick: (n: number) => void;
}

export function PixelMath({ input, out, mean, code, zh, pixel, pick }: PixelProps) {
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const y = Math.floor(pixel / SIZE),
    x = pixel % SIZE;
  const difference = useMemo(() => out.map((v, i) => Math.abs(v - input[i]!)), [input, out]);
  const calc = pixelExample(input, out, mean, pixel);
  const prior = priorExample(code.middle, code.spread);
  return (
    <section className="gn-pixel-math" id="pixels">
      <div className="gn-pixel">
        <h3>{tr('How much did one pixel cost?', '这一个像素错了多少？')}</h3>
        <p>
          {tr(
            'Pick a square in any picture or use the sliders. Try a faint edge and a solid centre. The orange outline follows the same pixel in all three pictures.',
            '点任意图里的一格，或拖动滑块。比较半透明的边缘和实心的中心。三张图中的橙框始终指向同一个像素。',
          )}
        </p>
        <div className="gn-tiles">
          {[input, out, difference].map((data, i) => (
            <Tile
              key={i}
              zh={zh}
              data={data}
              index={pixel}
              onPick={pick}
              caption={[tr('Input', '输入'), tr('Decoded', '解码'), tr('Error', '绝对差')][i]!}
            />
          ))}
        </div>
        <div className="gn-select-pixel">
          <Slider
            name={tr('Row', '行')}
            value={y + 1}
            min={1}
            max={SIZE}
            step={1}
            digits={0}
            onChange={(r) => pick((r - 1) * SIZE + x)}
          />
          <Slider
            name={tr('Column', '列')}
            value={x + 1}
            min={1}
            max={SIZE}
            step={1}
            digits={0}
            onChange={(c) => pick(y * SIZE + c - 1)}
          />
        </div>
      </div>
      <div className="gn-scores">
        <p>
          {tr(
            'The picture on the right shows absolute errors. Their mean counts each pixel equally. Cross-entropy is less forgiving when the decoder is confident and wrong.',
            '最右图画的是绝对差，取平均时每个像素权重相同。换成交叉熵，解码器越是自信地猜错，代价越大。',
          )}
        </p>
        <MathLine
          zh={zh}
          compact
          label={tr('Absolute error at this cursor position', '当前解码位置的绝对差')}
          {...calc.difference}
        />
        <MathLine
          zh={zh}
          compact
          label={tr('Binary cross-entropy in nats', '二元交叉熵（纳特）')}
          {...calc.cross}
        />
        <p className="tx-note">
          {tr(
            'For the logarithms, we clip each decoder output to',
            '为计算对数，先把解码输出限制在',
          )}{' '}
          <Formula tex={String.raw`[10^{-12},1-10^{-12}]`} />
          {zh ? ' 范围内。' : '.'}
        </p>
      </div>
      <details className="gn-equation gn-mean">
        <summary>{tr('Why do the other two scores stay still?', '为什么另外两个数没变？')}</summary>
        <div className="gn-pair">
          <div>
            <p>
              {tr(
                'Slide along the line above. The encoder still sees the same drawing, so its centre μ stays put. Decode at that centre. Even a perfect copy of a soft edge has positive cross-entropy. Subtract the cost of copying the input to measure the excess.',
                '拖动上方连线的进度。编码器看到的图没变，均值 μ 就不动。让解码器在 μ 处重画一遍。半透明边缘即便复制得分毫不差，交叉熵也大于零。因此要扣掉输入与自身的交叉熵，才得到额外重建损失。',
              )}
            </p>
            <MathLine
              zh={zh}
              compact
              label={tr('Reconstruction at the mean', '均值处的重建')}
              {...calc.excess}
            />
          </div>
          <div>
            <p>
              {tr(
                'The encoder also returns a spread σ for each direction. KL measures how far the resulting cloud departs from a centred unit Gaussian. Give both axes mean zero and spread one, and each term becomes zero.',
                '编码器还给出两个方向的标准差 σ。KL 散度衡量这团云与标准正态分布的差异。若两轴的均值都是零、标准差都是一，两个分量都会归零。',
              )}
            </p>
            <MathLine
              zh={zh}
              compact
              label={tr('KL to the prior in nats', '与先验的 KL 散度（纳特）')}
              {...prior.divergence}
            />
          </div>
        </div>
        <p>
          {tr(
            'During training, the decoder gets a random point in the cloud. The trainer adds reconstruction loss at that sample to KL, then averages over the batch.',
            '训练时，解码器接收从云中随机抽取的点。训练程序把该点的重建损失与 KL 相加，再对整批样本取平均。',
          )}
        </p>
        <MathLine
          zh={zh}
          compact
          label={tr('One training example', '单个训练样本')}
          rule={String.raw`\begin{aligned}\epsilon&\sim\mathcal N(0,I)\\z&=\mu+\sigma\odot\epsilon\end{aligned}`}
          value={String.raw`\begin{aligned}L&=C(x,f(z))\\&\quad+D_{\rm KL}(q\|P)\end{aligned}`}
        />
      </details>
    </section>
  );
}
