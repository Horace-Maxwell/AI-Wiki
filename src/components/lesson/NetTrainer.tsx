import { withReadyControls } from '../withReadyControls';
import { useEffect, useMemo, useState } from 'react';
import { Pause, Play, RotateCcw, StepForward } from 'lucide-react';
import { runNet, type Pattern } from '../../lib/lesson-nets';
import { lastEpoch, trainingTrace, type Epoch } from '../../lib/training-trace';
import { show, showFine } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot } from './kit';
import './learning-traces.css';
import PointInspector from './PointInspector';

const grid = Array.from({ length: 30 }, (_, i) => -1 + (i + 0.5) / 15);
type Split = 'fit' | 'check';

function LossHistory({ history, at, zh }: { history: Epoch[]; at: number; zh: boolean }) {
  const first = history[0]!,
    last = history.at(-1)!,
    snap = history[at]!;
  const xmax = Math.max(20, last.epoch);
  const ymax = Math.max(
    1,
    Math.ceil(Math.max(...history.flatMap((s) => [s.fit.loss, s.check.loss]))),
  );
  const x = (epoch: number) => +(18 + (322 * epoch) / xmax).toFixed(2);
  const y = (loss: number) => +(112 - (98 * loss) / ymax).toFixed(2);
  const splits: Split[] = ['fit', 'check'];
  return (
    <div className="net-loss">
      <span>{zh ? '损失变化' : 'Loss over time'}</span>
      <svg
        viewBox="0 0 360 144"
        role="img"
        aria-label={
          zh
            ? `训练损失从 ${show(first.fit.loss, 3)} 到 ${show(snap.fit.loss, 3)}，验证损失从 ${show(first.check.loss, 3)} 到 ${show(snap.check.loss, 3)}。`
            : `Training loss from ${show(first.fit.loss, 3)} to ${show(snap.fit.loss, 3)}, validation loss from ${show(first.check.loss, 3)} to ${show(snap.check.loss, 3)}.`
        }
      >
        <path d="M18 14H340 M18 63H340 M18 112H340" stroke="#5570a2" strokeDasharray="3 4" />
        <path d={`M${x(snap.epoch)} 12V112`} stroke="#a2caff" strokeWidth="1.25" opacity=".75" />
        {splits.map((kind) => (
          <g key={kind} className={kind}>
            {history.length > 1 && (
              <path
                d={history
                  .map((s, i) => `${i ? 'L' : 'M'}${x(s.epoch)} ${y(s[kind].loss)}`)
                  .join('')}
                fill="none"
                stroke="currentColor"
                strokeWidth="2.4"
                strokeDasharray={kind === 'check' ? '6 3' : undefined}
              />
            )}
            <circle cx={x(snap.epoch)} cy={y(snap[kind].loss)} r="4" />
          </g>
        ))}
        <text x="18" y="134">
          0
        </text>
        <text x="178" y="134" textAnchor="middle">
          {zh ? '训练轮数' : 'Epoch'}
        </text>
        <text x="340" textAnchor="end" y="134">
          {xmax}
        </text>
        <text x="6" y="17" textAnchor="middle">
          {ymax}
        </text>
        <text x="6" y="117" textAnchor="middle">
          0
        </text>
      </svg>
    </div>
  );
}

function NetworkRun({ locale, shape, hidden }: { locale: Locale; shape: Pattern; hidden: number }) {
  const zh = locale === 'zh';
  const trace = useMemo(() => trainingTrace(shape, hidden), [shape, hidden]);
  const [history, record] = useState([trace.start]);
  const [at, seek] = useState(0);
  const [running, play] = useState(false);
  const [split, choose] = useState<Split>('fit');
  const [point, select] = useState<number | null>(null);
  function inspect(i: number | null) {
    play(false);
    select(i);
  }
  const [previous, keep] = useState<{ name: string; snapshot: Epoch }>();
  const snap = history[at]!;
  const { net, epoch } = snap;
  const points = trace[split];
  function advance(count: number) {
    if (epoch === lastEpoch) return;
    const next = trace.advance(snap, count);
    record([...history.slice(0, at + 1), next]);
    seek(at + 1);
    if (next.epoch === lastEpoch) play(false);
  }
  useEffect(() => {
    if (!running) return;
    const id = window.setTimeout(() => advance(20), 38);
    const pause = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', pause);
    return () => {
      window.clearTimeout(id);
      document.removeEventListener('visibilitychange', pause);
    };
  });
  const reset = () => {
    play(false);
    record([trace.start]);
    seek(0);
    choose('fit');
    select(null);
    keep(undefined);
  };
  const fitName = zh ? '训练集' : 'Training',
    checkName = zh ? '验证集' : 'Validation';
  const remember = () => {
    play(false);
    keep({ name: zh ? `第 ${epoch} 轮` : `Epoch ${epoch}`, snapshot: snap });
  };
  return (
    <>
      <div className="net-split">
        <div className="knob-narrow net-map">
          <Plot
            even
            x={[-1, 1]}
            y={[-1, 1]}
            xTicks={[-1, 0, 1]}
            yTicks={[-1, 0, 1]}
            xLabel={zh ? '输入 1' : 'Input 1'}
            yLabel={zh ? '输入 2' : 'Input 2'}
            label={
              zh
                ? `${split === 'fit' ? fitName : checkName}中 ${points.length} 个点，分对 ${snap[split].correct} 个。`
                : `${split === 'fit' ? fitName : checkName} points, ${snap[split].correct} of ${points.length} classified correctly.`
            }
          >
            {(X, Y) => (
              <>
                {grid.flatMap((x) =>
                  grid.map((y) => {
                    const p = runNet(net, x, y).out;
                    return (
                      <rect
                        key={`${x},${y}`}
                        x={X(x - 1 / 30)}
                        y={Y(y + 1 / 30)}
                        width={X(1 / 15) - X(0)}
                        height={Y(0) - Y(1 / 15)}
                        className={p > 0.5 ? 'knob-side-1' : 'knob-side-0'}
                        fillOpacity={(Math.abs(p - 0.5) * 0.95 + 0.04).toFixed(2)}
                      />
                    );
                  }),
                )}
                {points.map((d, i) => {
                  const wrong = runNet(net, d.x, d.y).out > 0.5 !== (d.side === 1);
                  return (
                    <g key={i} className="net-pick-dot" onClick={() => inspect(i)}>
                      <circle className="net-hit" cx={X(d.x)} cy={Y(d.y)} r={10} />
                      {wrong && <circle cx={X(d.x)} cy={Y(d.y)} r="10" className="net-miss" />}
                      {d.side ? (
                        <circle cx={X(d.x)} cy={Y(d.y)} r="5.2" className="knob-dot-1" />
                      ) : (
                        <rect
                          x={X(d.x) - 5}
                          y={Y(d.y) - 5}
                          width="10"
                          height="10"
                          className="knob-dot-0"
                        />
                      )}
                    </g>
                  );
                })}
                {point !== null && (
                  <g
                    transform={`translate(${X(points[point]!.x)} ${Y(points[point]!.y)})`}
                    className="point-ring"
                    aria-hidden
                  >
                    <circle r="15" />
                    <path d="M-22 0h12M22 0H10M0-22v12M0 22V10" />
                  </g>
                )}
              </>
            )}
          </Plot>
        </div>
        <div className="net-panel">
          <p className="net-epoch">
            {zh ? '训练轮数' : 'Epoch'} <b>{epoch}</b>
            <span>/ {lastEpoch}</span>
          </p>
          <LossHistory history={history} at={at} zh={zh} />
          <div className="net-choice">
            {(['fit', 'check'] as const).map((kind) => (
              <button
                className={kind}
                key={kind}
                type="button"
                onClick={() => {
                  if (kind !== split) select(null);
                  choose(kind);
                }}
                aria-pressed={split === kind}
              >
                <span>{kind === 'fit' ? fitName : checkName}</span>
                <strong>
                  {snap[kind].correct} / {trace[kind].length}
                </strong>
                <span>
                  {zh ? '损失' : 'Loss'} {showFine(snap[kind].loss, 3)}
                </span>
              </button>
            ))}
          </div>
          <p className="knob-note">
            {split === 'fit'
              ? zh
                ? '色块表示模型的预测，白圈标出分错的点。切换到验证集，看看新点分得怎么样。'
                : 'The background shows the model’s guess. White rings mark mistakes. Switch to validation to see fresh points.'
              : zh
                ? '这 120 个点只用于检查，更新权重时没有用过。'
                : 'These 120 points never update the weights. They check how the rule transfers to new examples.'}
          </p>
        </div>
      </div>
      <div className="pycell-bar net-buttons">
        <button
          type="button"
          className="is-main"
          disabled={epoch >= lastEpoch}
          onClick={() => play(!running)}
        >
          {running ? <Pause size={16} /> : <Play size={16} fill="currentColor" />}
          {running ? (zh ? '暂停' : 'Pause') : zh ? '开始训练' : 'Start training'}
        </button>
        <button type="button" disabled={running || epoch >= lastEpoch} onClick={() => advance(1)}>
          <StepForward size={16} />
          {zh ? '只走一步' : 'One step'}
        </button>
        <button type="button" onClick={remember}>
          {zh ? '记住此刻' : 'Pin this step'}
        </button>
        <button type="button" onClick={reset}>
          <RotateCcw size={15} />
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <label>
        <span>
          {zh ? '回看训练' : 'Replay training'} <b>{epoch}</b>
        </span>
        <input
          type="range"
          min="0"
          max={history.length - 1}
          value={at}
          disabled={history.length === 1}
          aria-valuetext={zh ? `第 ${epoch} 轮` : `Epoch ${epoch}`}
          onChange={(e) => {
            play(false);
            seek(+e.target.value);
          }}
        />
      </label>
      {previous && (
        <p className="knob-score" role="status">
          {previous.name} → {epoch}
          {' · '}
          {zh ? '训练损失' : 'Training loss'} {showFine(previous.snapshot.fit.loss, 3)} →{' '}
          {showFine(snap.fit.loss, 3)}
          {' · '}
          {zh ? '验证损失' : 'Validation loss'} {showFine(previous.snapshot.check.loss, 3)} →{' '}
          {showFine(snap.check.loss, 3)}
          <button type="button" onClick={() => keep(undefined)}>
            {zh ? '取消对比' : 'Unpin'}
          </button>
        </p>
      )}
      <PointInspector
        locale={locale}
        net={net}
        points={points}
        name={split === 'fit' ? fitName : checkName}
        current={point}
        onPoint={inspect}
      />
      <details className="net-setup">
        <summary>{zh ? '查看训练设置与符号' : 'Training settings and symbols'}</summary>
        <p>
          {zh
            ? '蓝圆点属于第 1 类，橙方块属于第 0 类。图中 30 × 30 块底色取决于每个格子中心的预测，颜色越深浅分明，预测概率离 0.5 越远。白圈按样本的真实位置判定。'
            : 'Blue circles are class 1 and orange squares are class 0. Each tile in the 30 × 30 grid samples its centre. Stronger colour means the probability is farther from 0.5. Rings use the exact point locations.'}
        </p>
        <p>
          {zh
            ? `两维输入，隐藏层有 ${hidden} 个 ReLU 单元，输出层使用 sigmoid。每轮对训练集的 120 个点做一次梯度下降，学习率为 0.5。损失是平均二元交叉熵。训练集、验证集和初始权重的随机种子分别为 7、83、3。`
            : `Two inputs feed ${hidden} hidden ReLU units and a sigmoid output. Each epoch takes one gradient step on all 120 training examples at a learning rate of 0.5. Loss is mean binary cross-entropy. The training, validation and weight seeds are 7, 83 and 3.`}
        </p>
        <p>
          {zh
            ? '自动播放每 20 轮保留一个记录。回到早先的轮次继续训练，会从那里重新记录。反复按验证结果调参会让验证分数偏乐观。'
            : 'Playback records every 20 epochs. Resuming from an earlier point replaces the later recording. Repeated tuning against validation scores can make them optimistic.'}
        </p>
      </details>
    </>
  );
}

function NetTrainer({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [shape, pick] = useState<Pattern>('xor');
  const [hidden, size] = useState(8);
  return (
    <div className="knob net-demo">
      <Choice
        name={zh ? '图案' : 'Pattern'}
        options={[
          ['halves', zh ? '两半' : 'Two halves'],
          ['xor', zh ? '对角' : 'Opposite corners'],
          ['ring', zh ? '圆圈' : 'Circle'],
        ]}
        value={shape}
        onChange={pick}
      />
      <Choice
        name={zh ? '中间有几个神经元' : 'Neurons in the middle'}
        options={[1, 2, 4, 8].map(
          (n) => [n, zh ? `${n} 个神经元` : `${n} neuron${n > 1 ? 's' : ''}`] as const,
        )}
        value={hidden}
        onChange={size}
      />
      <NetworkRun key={shape + hidden} locale={locale} shape={shape} hidden={hidden} />
    </div>
  );
}

export default withReadyControls(NetTrainer);
