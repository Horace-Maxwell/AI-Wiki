import { lazy, Suspense, useState } from 'react';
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
}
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
}: GradientProps) {
  const [delta, change] = useState(0.001);
  const [answer, choose] = useState<{ key: string; choice: number }>();
  const [snapshot, freeze] = useState<{ code: string; desc: string; version: number }>();
  const [expanded, expand] = useState(false);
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
      desc: `${name} · y = ${side} · Δ = ${delta} · ∂L = ${fine(c.analytic)}`,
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
              <p>
                {short(w, 6)} − {rate} × ({fine(c.analytic)}) ≈ <b>{short(updated, 6)}</b>
              </p>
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
            <b>{label} h</b>
            <Choice
              name={label}
              value={delta}
              options={[0.1, 0.01, 0.001, 0.0001].map((v) => [v, String(v)] as const)}
              onChange={(h) => {
                pause();
                change(h);
              }}
            />
          </div>
          <div className="bp-pair">
            <span>
              L(θ − h)<b>{fine(c.lo)}</b>
            </span>
            <span>
              L(θ + h)<b>{fine(c.hi)}</b>
            </span>
          </div>
          <p className="bp-central">
            [L(θ + h) − L(θ − h)] / (2h) ≈ <b>{fine(c.center)}</b>
          </p>
          <p>
            {f('Absolute difference', '绝对误差')} <b>{c.error.toExponential(3)}</b>
          </p>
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
