import { useEffect, useMemo, useState } from 'react';
import { dots, makeNet, netLoss, runNet, trainStep } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot } from './kit';

const grid = Array.from({ length: 22 }, (_, i) => -1 + (i + 0.5) / 11);

/** A real network learning to colour a square, in the browser. */
export default function NetTrainer({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [shape, setShape] = useState<'halves' | 'xor' | 'ring'>('xor');
  const [hidden, setHidden] = useState(8);
  const [net, setNet] = useState(() => makeNet(8));
  const [epoch, setEpoch] = useState(0);
  const [running, setRunning] = useState(false);
  const data = useMemo(() => dots(shape), [shape]);
  const reset = (count = hidden) => {
    setNet(makeNet(count));
    setEpoch(0);
    setRunning(false);
  };
  useEffect(() => {
    if (!running) return;
    if (epoch >= 3000) return setRunning(false);
    const timer = setTimeout(() => {
      let next = net;
      for (let i = 0; i < 20; i++) next = trainStep(next, data, 0.5);
      setNet(next);
      setEpoch(epoch + 20);
    }, 30);
    return () => clearTimeout(timer);
  }, [running, epoch, net, data]);
  const loss = netLoss(net, data);
  const right = data.filter((d) => runNet(net, d.x, d.y).out > 0.5 === (d.side === 1)).length;
  return (
    <div className="knob">
      <Choice
        name={zh ? '图案' : 'Pattern'}
        options={[
          ['halves', zh ? '两半' : 'Two halves'],
          ['xor', zh ? '对角' : 'Opposite corners'],
          ['ring', zh ? '圆圈' : 'Circle'],
        ]}
        value={shape}
        onChange={(s) => {
          setShape(s);
          reset();
        }}
      />
      <Choice
        name={zh ? '中间有几个神经元' : 'Neurons in the middle'}
        options={[1, 2, 4, 8].map(
          (n) => [n, zh ? `${n} 个神经元` : `${n} neuron${n > 1 ? 's' : ''}`] as const,
        )}
        value={hidden}
        onChange={(n) => {
          setHidden(n);
          reset(n);
        }}
      />
      <div className="knob-narrow">
        <Plot
          even
          x={[-1, 1]}
          y={[-1, 1]}
          xTicks={[-1, 0, 1]}
          yTicks={[-1, 0, 1]}
          xLabel={zh ? '输入 1' : 'input 1'}
          yLabel={zh ? '输入 2' : 'input 2'}
          label={
            zh
              ? `${data.length} 个点里分对 ${right} 个`
              : `${right} of ${data.length} dots are on the right side`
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
                      x={X(x - 1 / 22)}
                      y={Y(y + 1 / 22)}
                      width={X(1 / 11) - X(0)}
                      height={Y(0) - Y(1 / 11)}
                      className={p > 0.5 ? 'knob-side-1' : 'knob-side-0'}
                      fillOpacity={(Math.abs(p - 0.5) * 0.9).toFixed(2)}
                    />
                  );
                }),
              )}
              {data.map((d, i) =>
                d.side ? (
                  <circle key={i} cx={X(d.x)} cy={Y(d.y)} r="5" className="knob-dot-1" />
                ) : (
                  <rect
                    key={i}
                    x={X(d.x) - 4.5}
                    y={Y(d.y) - 4.5}
                    width="9"
                    height="9"
                    className="knob-dot-0"
                  />
                ),
              )}
            </>
          )}
        </Plot>
      </div>
      <p className="knob-score">
        {zh ? '第' : 'Epoch'} <b>{epoch}</b> {zh ? '遍，损失 ' : ', loss '}
        <b>{show(loss, 3)}</b>
        {zh ? '，分对 ' : ', correct '}
        <b>{right}</b> / {data.length}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={epoch >= 3000}
          onClick={() => setRunning(!running)}
        >
          {running ? (zh ? '暂停' : 'Pause') : zh ? '开始训练' : 'Start training'}
        </button>
        <button
          type="button"
          disabled={running}
          onClick={() => {
            setNet(trainStep(net, data, 0.5));
            setEpoch(epoch + 1);
          }}
        >
          {zh ? '只走一步' : 'One step'}
        </button>
        <button type="button" onClick={() => reset()}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
