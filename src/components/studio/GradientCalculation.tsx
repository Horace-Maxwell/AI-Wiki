import {
  bends,
  lossOf,
  lossOfLogit,
  withWeight,
  type Mlp,
  type Pass,
  type Bend,
} from '../../lib/backprop-net';
import { Slider } from '../lesson/kit';
import { MathLine, numberTex as n, probTex } from './MathLine';
import { nodeName, short } from './GradientGraph';

/** Parameters and input values come from the local model, never the editable Python cell. */
interface Props {
  zh: boolean;
  net: Mlp;
  pass: Pass;
  side: number;
  stage: number;
  selected: string;
  edit: (l: number, j: number, i: number | undefined, value: number) => void;
}
const dx = 0.001;
const sigmoidTex = (p: number, z: number) => {
  if (p === 1) {
    const tail = Math.exp(-lossOfLogit(z, 0));
    return tail > 0 ? '1-' + n(tail, 5) : String.raw`1-e^{-${n(z, 4)}}`;
  }
  if (p === 0) return String.raw`e^{${n(z, 4)}}`;
  return probTex(p, 5);
};
const activation = (type: Bend) => {
  switch (type) {
    case 'relu':
      return { fn: String.raw`\operatorname{ReLU}`, gradient: String.raw`\mathbf 1_{\{z>0\}}` };
    case 'tanh':
      return { fn: String.raw`\tanh`, gradient: String.raw`1-\tanh^2 z` };
    case 'sigmoid':
      return { fn: String.raw`\sigma`, gradient: String.raw`\sigma(z)(1-\sigma(z))` };
  }
};
const variable = (l: number, j: number) =>
  l === 2 ? 'p' : (l === 0 ? 'h' : 'g') + '_{' + (j + 1) + '}';
const value = (x: number, d = 4) => n(x, d, true);

function Loss({ zh, pass, side }: Pick<Props, 'pass' | 'side' | 'zh'>) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const z = pass.z[2]![0]!;
  const target = Math.exp(-pass.loss);
  const flip = lossOfLogit(z, 1 - side);
  return (
    <>
      <div>
        <h3>{t('Which probability counts?', '要代入哪个概率？')}</h3>
        <p>
          {side
            ? t(
                'Blue is correct. The model assigns it probability p.',
                '目标是蓝色。模型给蓝色的概率是 p。',
              )
            : t(
                'Orange is correct. Take the remaining probability after blue.',
                '目标是橙色。从 1 中减去蓝色的概率，就得到橙色的概率。',
              )}
        </p>
        <MathLine
          compact
          zh={zh}
          label={t('Probability of the target', '正确类别的概率')}
          rule={String.raw`p_y=${side ? 'p' : '1-p'},\quad y=${side}`}
          value={
            target === 0
              ? String.raw`p_y<10^{-323}`
              : String.raw`p_y\approx ${sigmoidTex(target, side ? z : -z)}`
          }
        />
        <MathLine
          compact
          zh={zh}
          label={t('Loss in natural log units', '用自然对数计算损失')}
          rule={String.raw`L=-\ln p_y`}
          value={String.raw`L\approx ${n(pass.loss, 7)}`}
        />
        <p>
          {zh
            ? `换成${side ? '橙色' : '蓝色'}标签，损失就会变成 ${short(flip, 6)}。试着在上方切换标签，预测概率 p 会变吗？`
            : `With the ${side ? 'orange' : 'blue'} label the loss would be ${short(flip, 6)}. Try switching the label above. Does the prediction p change?`}
        </p>
      </div>
      <div>
        <h3>{t('Why calculate from the sum?', '为什么程序直接用加权和？')}</h3>
        <p>
          {t(
            'A probability very close to 1 can round to 1. Subtract it from 1 and the log sees zero. Start from the sum z before the sigmoid to keep the small term.',
            '概率很接近 1 时，电脑可能把它存成 1。用 1 去减就得到 0，没法再取对数。直接从 sigmoid 之前的加权和 z 算起，可以保留微小的差异。',
          )}
        </p>
        <MathLine
          compact
          zh={zh}
          label={t('Same loss, stable evaluation', '同一个损失的稳定算法')}
          rule={String.raw`\begin{aligned}L&=\max(0,z)-yz\\&\quad+\ln(1+e^{-|z|})\end{aligned}`}
          value={String.raw`\begin{aligned}z&\approx ${n(z, 5)},\quad y=${side}\\L&\approx ${n(pass.loss, 7)}\end{aligned}`}
        />
        <p>
          {t(
            'The exponent is never positive. The code uses log1p to compute the logarithm accurately when the exponential is tiny.',
            '指数里的数始终不大于零。指数项很小时，代码用 log1p 计算对数，减少舍入误差。',
          )}
        </p>
      </div>
    </>
  );
}

function Sum({ zh, net, pass, l, j }: { zh: boolean; net: Mlp; pass: Pass; l: number; j: number }) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const row = net.w[l]![j]!;
  const previous = pass.a[l]!;
  const b = net.b[l]![j]!;
  const z = pass.z[l]![j]!;
  const type = l === 2 ? 'sigmoid' : net.bend;
  const result = pass.a[l + 1]![j]!;
  return (
    <div>
      <h3>
        {t('Going forward', '前向计算')} · {nodeName(l, j)}
      </h3>
      <p>
        {t(
          'Multiply each incoming value u by the weight on its line. Add the bias b once.',
          '把每个输入 u 乘以连线上的权重，最后加一次偏置 b。',
        )}
      </p>
      <MathLine
        compact
        zh={zh}
        label={t('Sum before activation', '激活前的和')}
        rule={String.raw`z=b+\sum_{i=1}^{${row.length}}w_i u_i`}
        value={String.raw`\begin{aligned}z&\approx ${n(b)}${row.map((w, i) => String.raw`\\&\quad+${value(w, 3)}\cdot ${value(previous[i]!, 3)}`).join('')}\\&\approx ${n(z, 5)}\end{aligned}`}
      />
      <MathLine
        compact
        zh={zh}
        label={t('What the neuron sends on', '传给下一步的值')}
        rule={String.raw`${variable(l, j)}=${activation(type).fn}(z)`}
        value={String.raw`${variable(l, j)}\approx ${type === 'sigmoid' ? sigmoidTex(result, z) : n(result, 5)}`}
      />
      <p className="tx-note">
        {type === 'sigmoid' && t('Here σ means sigmoid. ', 'σ 表示 sigmoid。')}
        {t('All calculations use unrounded inputs.', '程序用舍入前的数计算。')}
      </p>
    </div>
  );
}

function OutputSlope({ pass, side, zh }: Pick<Props, 'pass' | 'side' | 'zh'>) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const dp = pass.da[2]![0]!;
  const dz = pass.dz[2]![0]!;
  const z = pass.z[2]![0]!;
  return (
    <>
      <p>
        {t(
          'The number under p describes a change in probability. The incoming lines change z first. We need both slopes.',
          'p 下方的数字描述概率变化对损失的影响。连线上的权重先改变 z，所以还要算概率如何随 z 变化。',
        )}
      </p>
      <MathLine
        compact
        zh={zh}
        label={t('Loss per unit of probability', '概率对损失的影响')}
        rule={String.raw`\frac{\partial L}{\partial p}=${side ? String.raw`-\frac{1}{p}` : String.raw`\frac{1}{1-p}`}`}
        value={
          Number.isFinite(dp)
            ? String.raw`\approx ${n(dp, 6)}`
            : String.raw`${side ? '-' : ''}(1+e^{${n(Math.abs(z), 3)}})`
        }
      />
      <MathLine
        compact
        zh={zh}
        label={t('Pass through the sigmoid', '穿过 sigmoid')}
        rule={String.raw`\dfrac{\partial L}{\partial z}=\dfrac{\partial L}{\partial p}\,p(1-p)`}
        value={String.raw`=p-${side}\approx ${n(dz, 6)}`}
      />
      <p>
        {side
          ? t(
              'The factor p cancels. Raising z would make blue more likely and reduce the loss.',
              '分子分母中的 p 约掉了。增大 z 会提高蓝色的预测概率，降低损失。',
            )
          : t(
              'The factor 1 − p cancels. Raising z would make orange less likely and increase the loss.',
              '分子分母中的 1 − p 约掉了。增大 z 会降低橙色的预测概率，提高损失。',
            )}
      </p>
      <details>
        <summary>{t('Why the shortcut works', '为什么能这样化简')}</summary>
        <MathLine
          compact
          zh={zh}
          label={t('Both labels', '两种标签')}
          rule={String.raw`\frac{\partial L}{\partial z}=\begin{cases}p-1&y=1\\p&y=0\end{cases}`}
          value={String.raw`=p-y`}
        />
        <p>
          {t(
            'For label 1 the code evaluates the slope as −σ(−z). Even if the displayed p rounds to 1, a small negative slope can remain.',
            '当标签为 1 时，代码用 −σ(−z) 求导数。即使屏幕上的 p 舍入成了 1，仍可能有很小的负梯度。',
          )}
        </p>
      </details>
    </>
  );
}

function HiddenSlope({
  zh,
  net,
  pass,
  l,
  j,
}: {
  zh: boolean;
  net: Mlp;
  pass: Pass;
  l: number;
  j: number;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const type = net.bend,
    z = pass.z[l]![j]!,
    phi = activation(type);
  const name = variable(l, j);
  const parts = pass.dz[l + 1]!;
  const pre = pass.dz[l]![j]!;
  const post = pass.da[l]![j]!;
  const isKink = type === 'relu' && z === 0;
  const dz = String.raw`\frac{\partial L}{\partial z}`;
  const da = String.raw`\frac{\partial L}{\partial ${name}}`;
  return (
    <>
      <p>
        {l === 0
          ? t(
              'Three outgoing lines reach the loss. Each line brings back a slope at the next sum, multiplied by the connecting weight.',
              '三条出线都会影响损失。沿每条线返回时，把下一层加权和处的梯度乘以连接权重。',
            )
          : t(
              'One line goes to the output. Multiply the slope at its sum by the weight on that line.',
              '这里只有一条出线。把输出层加权和处的梯度乘以这条线上的权重。',
            )}
      </p>
      <MathLine
        compact
        zh={zh}
        label={t('1 · At the output, under the circle', '1 · 圆圈下方，输出处的梯度')}
        rule={String.raw`${da}=\sum_{k=1}^{${parts.length}} \frac{\partial L}{\partial z'_k}w'_k`}
        value={String.raw`\begin{aligned}${parts.map((d, k) => String.raw`${k ? '&\\quad+' : '&\\approx '}${value(d, 4)}\cdot ${value(net.w[l + 1]![k]![j]!)}`).join(String.raw`\\`)}\\&\approx ${n(post, 6)}\end{aligned}`}
      />
      <MathLine
        compact
        zh={zh}
        label={t('2 · Local slope of the activation', '2 · 激活函数在这里的斜率')}
        rule={
          isKink
            ? String.raw`\operatorname{ReLU}'(0)\gets0`
            : String.raw`${phi.fn}'(z)=${phi.gradient}`
        }
        value={
          isKink
            ? undefined
            : String.raw`${phi.fn}'(${n(z, 4)})\approx ${n(bends[type].slope(z), 6)}`
        }
      />
      <MathLine
        compact
        zh={zh}
        label={t('3 · At the sum, before activation', '3 · 激活前，加权和处的梯度')}
        rule={String.raw`${dz}=${da}\,${phi.fn}'(z)`}
        value={String.raw`${n(post, 5)}\cdot ${n(bends[type].slope(z), 5)}\approx ${n(pre, 6)}`}
      />
      <p className="tx-note">
        {type === 'relu' && z <= 0
          ? isKink
            ? t(
                'At zero ReLU has no unique derivative. This network chooses zero, so this route passes back no gradient.',
                'ReLU 在零点不可导。这里约定反传取零，这条路径不再传回梯度。',
              )
            : t(
                'ReLU is flat for negative inputs. Its zero slope blocks this path, even when there is a signal at the output.',
                '负半轴上 ReLU 是平的，斜率为零。即使输出处有梯度，也无法沿这条路径继续传递。',
              )
          : t(
              'Primes on z and w refer to the next layer. The bias adds directly to z, so it gets the entire slope in step 3.',
              'z 和 w 右上角的撇号表示下一层。偏置直接加在 z 上，它的梯度就是第 3 步的结果。',
            )}
      </p>
    </>
  );
}

export default function GradientCalculation({ zh, net, pass, side, stage, selected, edit }: Props) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const [kind, ...indices] = selected.split('-');
  const [l, j, i] = indices.map(Number) as [number, number, number];
  if (kind === 'loss') return <Loss zh={zh} pass={pass} side={side} />;
  const arrival = stage >= 6 - l;
  const wait = (
    <p>
      {t(
        'Press Next until the backward pass reaches this layer.',
        '点击“下一步”，等梯度传回这一层。',
      )}
    </p>
  );
  if (kind === 'n')
    return (
      <>
        <Sum zh={zh} net={net} pass={pass} l={l} j={j} />
        <div>
          <h3>
            {t('Going backward', '反向传播')} · {nodeName(l, j)}
          </h3>
          {!arrival ? (
            wait
          ) : l === 2 ? (
            <OutputSlope pass={pass} side={side} zh={zh} />
          ) : (
            <HiddenSlope zh={zh} pass={pass} net={net} l={l} j={j} />
          )}
        </div>
      </>
    );
  const bias = kind === 'b';
  const w = bias ? net.b[l]![j]! : net.w[l]![j]![i]!;
  const input = bias ? 1 : pass.a[l]![i]!;
  const gradient = bias ? pass.dz[l]![j]! : pass.dw[l]![j]![i]!;
  const next = bias ? undefined : lossOf(withWeight(net, l, j, i, w + dx), pass.a[0]!, side);
  const dir = next === undefined ? 0 : (next - pass.loss) / dx;
  const z = pass.z[l]![j]!;
  return (
    <>
      <div>
        <h3>
          {bias
            ? t('Where does the bias enter?', '偏置加在哪里？')
            : t('Going forward', '前向计算')}
        </h3>
        <p>
          {bias
            ? t(
                'The bias is added once. It remains even when every incoming value is zero.',
                '加权求和后加一次偏置。哪怕输入全为零，这一项仍然存在。',
              )
            : t(
                'Multiply the incoming value u by this weight. This is one term in the receiving neuron’s sum.',
                '把输入 u 乘以这个权重，得到接收端神经元加权和中的一项。',
              )}
        </p>
        <MathLine
          zh={zh}
          compact
          label={
            bias
              ? t('Weighted sum plus bias', '加权输入与偏置')
              : t('One contribution', '一条连线的贡献')
          }
          rule={bias ? String.raw`z=\sum_i w_i u_i+b` : String.raw`\text{term}_i=w_i u_i`}
          value={
            bias
              ? String.raw`${n(z - w, 4)}+${value(w)}\approx ${n(z, 6)}`
              : String.raw`${n(w, 4)}\cdot ${value(input)}\approx ${n(w * input, 6)}`
          }
        />
        <Slider
          name={bias ? t('Change this bias', '调整偏置') : t('Change this weight', '改变这个权重')}
          value={w}
          min={Math.min(-4, Math.floor(w))}
          max={Math.max(4, Math.ceil(w))}
          step={bias ? 0.005 : 0.01}
          digits={3}
          onChange={(v) => edit(l, j, bias ? undefined : i, v)}
        />
      </div>
      <div>
        <h3>{t('Going backward', '反向传播')}</h3>
        {!arrival ? (
          wait
        ) : (
          <>
            <p>
              {bias
                ? t(
                    'Increase b by one unit and z rises by one. The two slopes are equal.',
                    '把 b 增大 1，z 也增大 1。损失对这两个量的导数相等。',
                  )
                : t(
                    'The incoming value tells us how strongly changing this weight moves z. Multiply it by the gradient at z, before activation.',
                    '输入值决定权重的变化会让加权和 z 变化多少。把它乘以激活前 z 处的梯度。',
                  )}
            </p>
            <MathLine
              zh={zh}
              compact
              label={t('Chain rule', '链式法则')}
              rule={String.raw`\frac{\partial L}{\partial ${bias ? 'b' : 'w_i'}}=\frac{\partial L}{\partial z}\,${bias ? '1' : 'u_i'}`}
              value={String.raw`\begin{aligned}&${n(pass.dz[l]![j]!, 5)}\cdot ${value(input, 5)}\\&\approx ${n(gradient, 7)}\end{aligned}`}
            />
            <p className="bp-answer">
              {t('Gradient', '梯度')} <b>{short(gradient, 7)}</b>
            </p>
            {next !== undefined && (
              <>
                <p>
                  {t(
                    'Increase the weight by 0.001. Run the network again and divide the change in loss by that step.',
                    '给权重加 0.001，再跑一次前向传播，用损失的变化量除以步长。',
                  )}
                </p>
                <MathLine
                  zh={zh}
                  compact
                  label={t('Forward difference', '前向差分')}
                  rule={String.raw`D_+=\frac{L(w+h)-L(w)}{h}`}
                  value={String.raw`\begin{aligned}L(w)&\approx ${n(pass.loss, 8)}\\L(w+h)&\approx ${n(next, 8)}\\D_+&\approx ${n(dir, 7)}\end{aligned}`}
                />
                <p className="bp-answer">
                  {t('Estimated slope', '斜率估计')} <b>{short(dir, 7)}</b>
                </p>
              </>
            )}
            <a href="#check-gradient">
              {t('Check both sides of this parameter ↓', '从两侧核对这个参数的梯度 ↓')}
            </a>
          </>
        )}
      </div>
    </>
  );
}
