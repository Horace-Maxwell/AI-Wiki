import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { Download, RotateCcw, Code2 } from 'lucide-react';
import {
  checkParameter,
  changeWeight,
  lossOf,
  readWeight,
  slopeAt,
  type slopes,
  type Mlp,
  type Parameter,
} from '../../lib/backprop-net';
import { paramName, short } from './GradientGraph';
import { gradientProgram } from '../../lib/gradient-program';
import { MathLine, numberTex as n } from './MathLine';
import Formula from '../lesson/Formula';
import { differenceSteps } from '../../lib/backprop-lab';
import { Choice } from '../lesson/kit';
const PythonCell = lazy(() => import('../PythonCell'));
interface GradientProps {
  net: Mlp;
  input: readonly number[];
  side: number;
  selected: Parameter;
  batch: ReturnType<typeof slopes>;
  rate: number;
  zh: boolean;
  code: string;
  inspect: (selection: string) => void;
  pause: () => void;
  delta: number;
  change: (x: number) => void;
}
const shortError = (x: number) => (x === 0 ? '0' : x.toExponential(2).replace('-', '−'));
const fine = (a: number) => short(a, 7);
export default function GradientAudit({
  net,
  input,
  side,
  selected: p,
  batch,
  rate,
  zh,
  code,
  inspect,
  pause,
  delta,
  change,
}: GradientProps) {
  const [answer, choose] = useState<{ key: string; choice: number }>();
  const [snapshot, freeze] = useState<{ code: string; desc: string; version: number }>();
  const [expanded, expand] = useState(false);
  const [compare, setCompare] = useState(false);
  const sweep = useRef<HTMLDetailsElement>(null);
  // A native disclosure can already be open before the island loads.
  // Read it once, then let the browser own its open state.
  useEffect(() => setCompare(!!sweep.current?.open), []);
  const alternatives = compare
    ? differenceSteps.map((h) => ({ h, ...checkParameter(net, input, side, p, h) }))
    : [];
  const c = checkParameter(net, input, side, p, delta);
  const w = readWeight(net, p),
    mean = slopeAt(batch, p);
  const name = paramName(p.l, p.j, p.i);
  const key = JSON.stringify([name, w, c.analytic, mean, side, input, rate]);
  const choice = answer?.key === key ? answer.choice : undefined;
  const target = -Math.sign(c.analytic);
  const f = (en: string, cn: string) => (zh ? cn : en);
  const step = rate * c.analytic;
  const after = lossOf(changeWeight(net, p, w - step), input, side);
  const updated = w - step;
  const capture = () => {
    pause();
    freeze({
      code: gradientProgram(code, net, input, side, p, delta, rate),
      version: (snapshot?.version ?? 0) + 1,
      desc: `${name} · y = ${side} · h = ${delta} · ∂L/∂θ = ${fine(c.analytic)}`,
    });
  };
  const label = f('Difference step', '差分步长');
  return (
    <section className="bp-audit" id="check-gradient">
      <header>
        <div>
          <h2>{f('Can you predict the update?', '你能猜中参数往哪边走吗？')}</h2>
          <p>
            {f(
              'Choose a parameter above or try one here. Select a neuron to check its bias.',
              '从上方选择参数，或点下面的按钮。选中神经元时，这里会核对它的偏置。',
            )}
          </p>
        </div>
        <div className="tx-examples">
          <button type="button" onClick={() => inspect('w-0-1-0')}>
            x₁ → h₂
          </button>
          <button type="button" onClick={() => inspect('b-0-1')}>
            {f('Bias', '偏置')} h₂
          </button>
          <button type="button" onClick={() => inspect('w-2-0-1')}>
            g₂ → p
          </button>
        </div>
      </header>
      <div className="bp-compare">
        <div>
          <h3>{f('One dot or all 60?', '一个点还是全部 60 个点？')}</h3>
          <p>
            {f('For', '参数')} <b>{name}</b>
            {f(', compare the two gradients.', '，比较两种梯度。')}
          </p>
          <div className="bp-pair">
            <span>
              {f('This dot', '这个点')} <b>{fine(c.analytic)}</b>
            </span>
            <span>
              {f('Mean of 60', '60 点平均')} <b>{fine(mean)}</b>
            </span>
          </div>
          <MathLine
            zh={zh}
            compact
            label={f('Each training dot counts equally', '每个训练点占相同的份额')}
            rule={String.raw`\overline g=\frac{1}{60}\sum_{i=1}^{60}\frac{\partial L_i}{\partial\theta}`}
            value={String.raw`\overline g\approx ${n(mean, 7)}`}
          />
          <p>
            {c.analytic * mean < 0
              ? f(
                  'The signs disagree. A step that helps this dot can hurt the average.',
                  '符号相反。对这个点有利的一步，可能使平均损失变大。',
                )
              : c.analytic * mean > 0
                ? f(
                    'Both point the same way. Their sizes determine how far each update goes.',
                    '两个梯度方向相同。更新幅度取决于各自的大小。',
                  )
                : f(
                    'At least one gradient is zero, so that update leaves this parameter fixed.',
                    '其中至少一个梯度为零。用它更新时，这个参数保持原值。',
                  )}
          </p>
          <p>
            {f(
              'With a positive learning rate, how does training on this dot change this parameter?',
              '学习率为正。如果只用这个点训练，参数会怎么变？',
            )}
          </p>
          <div className="knob-choice" role="group" aria-label={f('Predict the step', '预测变化')}>
            {[
              [-1, f('Decrease', '减小')],
              [0, f('Stay still', '不变')],
              [1, f('Increase', '增大')],
            ].map(([s, x]) => (
              <button
                key={x}
                type="button"
                aria-pressed={choice === s}
                onClick={() => {
                  pause();
                  choose({ key, choice: Number(s) });
                }}
              >
                {x}
              </button>
            ))}
          </div>
          {choice !== undefined && (
            <div className="bp-explain" role="status" data-match={choice === target}>
              <b>
                {choice === target
                  ? f('Correct.', '算对了。')
                  : f('Check the minus sign.', '再看一眼减号。')}
              </b>
              {f(
                ' Subtract the learning rate times this dot’s gradient.',
                ' 用原值减去学习率与该点梯度的乘积。',
              )}
              <MathLine
                zh={zh}
                compact
                label={f('One parameter, one dot', '只用一个点，更新一个参数')}
                rule={String.raw`\theta'=\theta-\eta\dfrac{\partial L}{\partial\theta}`}
                value={String.raw`\begin{aligned}\theta&\approx ${n(w, 6)}\\\eta g&\approx ${n(rate)}\cdot ${n(c.analytic, 7, true)}\\\theta'&\approx ${n(updated, 6)}\end{aligned}`}
              />
              <p>
                {f(
                  'Change only this parameter and the loss goes from',
                  '只按这个公式更新该参数，损失从',
                )}{' '}
                {fine(c.mid)} {f('to', '变为')} {fine(after)}.
              </p>
              <p>
                {f(
                  'The training buttons above move all 25 parameters together. A large step can overshoot.',
                  '上方训练按钮会同时更新 25 个参数。步子太大可能越过低点。',
                )}
              </p>
            </div>
          )}
        </div>
        <div>
          <h3>{f('Check the slope from both sides', '从两侧核对梯度')}</h3>
          <p>
            {f(
              'Change only this parameter by ±h. Two forward passes give an independent estimate.',
              '只把这个参数加上或减去 h，各算一遍前向传播，得到另一个斜率估计。',
            )}
          </p>
          <div className="bp-delta">
            <b>
              {label} <Formula tex={String.raw`h=${n(delta, 4)}`} />
            </b>
            <Choice
              name={label}
              value={delta}
              options={[...differenceSteps.slice(0, 4), ...(delta < 0.0001 ? [delta] : [])].map(
                (v) => [v, String(v)] as const,
              )}
              onChange={(h) => {
                pause();
                change(h);
              }}
            />
          </div>
          <div className="bp-pair">
            <span>
              <Formula tex={String.raw`L(\theta-h)`} />
              <b>{fine(c.lo)}</b>
            </span>
            <span>
              <Formula tex={String.raw`L(\theta+h)`} />
              <b>{fine(c.hi)}</b>
            </span>
          </div>
          <MathLine
            compact
            zh={zh}
            label={f('Central difference', '中心差分')}
            rule={String.raw`D_c=\frac{L(\theta+h)-L(\theta-h)}{2h}`}
            value={String.raw`\begin{aligned}D_c&\approx\frac{${n(c.hi - c.lo, 8)}}{${n(2 * delta, 5)}}\\&\approx ${n(c.center, 7)}\end{aligned}`}
          />
          <p className="bp-central">
            {f('Estimated slope', '斜率估计')} <b>{fine(c.center)}</b>
          </p>
          <MathLine
            zh={zh}
            compact
            label={f('Absolute difference', '绝对误差')}
            rule={String.raw`E_c=\left|D_c-\frac{\partial L}{\partial\theta}\right|`}
            value={String.raw`E_c\approx ${n(c.error, 7)}`}
          />
          <p className="tx-note">
            {c.atCorner
              ? f(
                  'A ReLU changes state inside this interval. At its corner the derivative is undefined. We use zero for backprop there. A two-sided check can disagree.',
                  '区间内有 ReLU 切换状态。折点处没有唯一导数，这里反传取零，双侧差分可能给出不同答案。',
                )
              : f(
                  'Try a smaller h. On a smooth curve this usually helps until rounding hides the difference. The displayed losses are rounded after the calculation.',
                  '试着缩小 h。曲线光滑时，结果通常更接近。h 过小时，舍入会淹没差值。表中数值在计算后才舍入。',
                )}
          </p>
          <details
            className="bp-sweep"
            ref={sweep}
            onToggle={(event) => setCompare(event.currentTarget.open)}
          >
            <summary>{f('Does a smaller step always help?', '步长越小，核对得越准吗？')}</summary>
            {compare && (
              <>
                <p>
                  {f(
                    'Compare errors on this exact parameter. Pick a row to use its step in the check and the next Python snapshot. At very small h the two losses can round to the same number.',
                    '比较同一个参数在各步长下的误差。选择一行，核对计算和下一份 Python 快照都会采用该步长。步长极小时，两次损失可能舍入为同一个数。',
                  )}
                </p>
                <MathLine
                  compact
                  zh={zh}
                  label={f('Forward difference versus central difference', '前向差分与中心差分')}
                  rule={String.raw`D_+=\frac{L(\theta+h)-L(\theta)}{h}`}
                  value={String.raw`D_+\approx ${n(c.oneSided, 7)}`}
                />
                <div
                  className="bp-h-list"
                  role="group"
                  aria-label={f('Select a difference step', '选择差分步长')}
                >
                  <div>
                    <span>h</span>
                    <span>{f('Forward error', '前向误差')}</span>
                    <span>{f('Central error', '中心误差')}</span>
                  </div>
                  {alternatives.map((a) => (
                    <button
                      type="button"
                      key={a.h}
                      onClick={() => {
                        pause();
                        change(a.h);
                      }}
                      aria-pressed={a.h === delta}
                    >
                      <span>
                        {a.h.toExponential(0).replace('-', '−')}
                        {a.atCorner ? ' *' : ''}
                      </span>
                      <span>{shortError(Math.abs(a.oneSided - a.analytic))}</span>
                      <span>{shortError(a.error)}</span>
                    </button>
                  ))}
                </div>
                {alternatives.some((a) => a.atCorner) && (
                  <p>
                    {f(
                      '* A ReLU changed state between the sampled points.',
                      '* 采样点之间有 ReLU 切换了状态。',
                    )}
                  </p>
                )}
                <p>
                  {f(
                    'On a smooth curve the central difference cancels the leading error. Halving h can cut that error by about four until rounding becomes important.',
                    '在足够光滑的曲线上，对称取点会消去一阶误差。在舍入影响较小的区间，步长减半，中心差分的误差通常会降到原来的四分之一左右。',
                  )}
                </p>
              </>
            )}
          </details>
        </div>
      </div>
      <div className="bp-snapshot">
        <button
          type="button"
          className="tx-add"
          aria-expanded={expanded}
          onClick={() => {
            if (!snapshot) capture();
            expand(!expanded);
          }}
        >
          <Code2 />
          {expanded ? f('Close Python', '收起 Python') : f('Reproduce in Python', '用 Python 复算')}
        </button>
        <a href="/examples/check-gradient.py" download>
          <Download size={18} />
          {f('Download starting example', '下载默认示例')}
        </a>
      </div>
      {snapshot && (
        <div className="bp-code" hidden={!expanded}>
          <div>
            <p>
              <b>{snapshot.desc}</b> ·{' '}
              {f(
                'This copy keeps your settings when the graph changes. Refreshing replaces edits in this cell.',
                '图变化时，这份代码保留抓取时的设置。刷新会替换编辑器里的改动。',
              )}
            </p>
            <button type="button" onClick={capture}>
              <RotateCcw size={17} />
              {f('Replace with current values', '换成当前参数')}
            </button>
          </div>
          <Suspense fallback={<p role="status">{f('Loading Python…', '正在加载 Python…')}</p>}>
            <PythonCell
              key={snapshot.version}
              standalone
              locale={zh ? 'zh' : 'en'}
              code={snapshot.code}
            />
          </Suspense>
        </div>
      )}
    </section>
  );
}
