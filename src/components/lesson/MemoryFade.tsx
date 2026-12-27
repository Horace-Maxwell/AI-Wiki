import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber as num } from './Formula';
import { RotateCcw, ArrowRight } from 'lucide-react';
import { fade } from '../../lib/lesson-nets';
import { show, showFine } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import Playback from './Playback';
import './sequence.css';

const first = [1, 0, 0, 0, 0, 0, 0, 0];
const read = (v: number) => showFine(v, 4);

/** All eight inputs remain editable. The selected cell uses a scale shared
 * across time, with the exact old and new state available in the ledger. */
function MemoryFade({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [inputs, setInputs] = useState(first);
  const [keep, setKeep] = useState(0.5);
  const [at, seek] = useState(0);
  const [revision, invalidate] = useState(0);
  const stop = () => invalidate((v) => v + 1);
  const memory = fade(inputs, keep);
  const most = Math.max(1, Math.ceil(Math.max(...memory)));
  const old = at ? memory[at - 1]! : 0;
  const lost = (1 - keep) * old;
  const stepName = (i: number) => (zh ? `第 ${i + 1} 步` : `Step ${i + 1}`);
  const preset = (i: number) => {
    stop();
    setInputs(first.map((_, j) => +(j === i)));
    seek(3);
  };
  return (
    <div className="knob fade-lesson">
      <div className="fade-live" aria-live="polite">
        {[
          [zh ? '上一步的记忆' : 'Old memory', old],
          [zh ? '保留下来的量' : 'Kept', old * keep],
          [zh ? '新记忆' : 'New memory', memory[at]!],
        ].map(([name, value], i) => (
          <div key={name}>
            {i > 0 && (
              <span>
                <b>{i === 1 ? `× ${show(keep)}` : `+ ${inputs[at]}`}</b>
                <ArrowRight aria-hidden="true" size={20} />
              </span>
            )}
            <div>
              <small>{name}</small>
              <strong>{read(Number(value))}</strong>
            </div>
          </div>
        ))}
      </div>
      <div className="fade-plot">
        <div className="fade-legend">
          <span>{zh ? '记忆值' : 'Memory'}</span>
          <span>{zh ? '上一步留下的量' : 'Carried over'}</span>
          <span>{zh ? '本步输入' : 'New input'}</span>
        </div>
        <div className="fade-track">
          <b>{most}</b>
          <b>{show(most / 2)}</b>
          <b>0</b>
          {memory.map((v, i) => (
            <button
              key={i}
              type="button"
              aria-pressed={i === at}
              aria-label={`${stepName(i)}, ${zh ? '记忆' : 'memory'} ${read(v)}`}
              data-next={i > at}
              onClick={() => {
                seek(i);
                stop();
              }}
            >
              <span className="fade-total" style={{ height: `${(v * 100) / most}%` }}>
                <span style={{ height: `${v ? (100 * inputs[i]!) / v : 0}%` }} />
                <b>{v === 0 ? '0' : v < 0.01 ? '<.01' : show(v, 3)}</b>
              </span>
            </button>
          ))}
        </div>
        <div className="fade-inputs">
          {inputs.map((input, i) => (
            <button
              key={i}
              type="button"
              aria-pressed={input === 1}
              data-now={i === at}
              aria-label={zh ? `第 ${i + 1} 步的输入 ${input}` : `Input at step ${i + 1}: ${input}`}
              onClick={() => {
                stop();
                setInputs(inputs.map((v, j) => (i === j ? 1 - v : v)));
                seek(i);
              }}
            >
              {input}
            </button>
          ))}
        </div>
      </div>
      <p className="knob-score">
        <b>{stepName(at)}</b>
        {' · '}
        <Formula tex={String.raw`m_{${at + 1}}=${keep}\cdot${num(old, 8)}+${inputs[at]}`} /> ≈{' '}
        <b>{read(memory[at]!)}</b>
        {zh ? '。' : '. '}
        {zh
          ? `旧记忆减少了 ${read(lost)}。点柱子下面的 0 或 1 可以改输入。`
          : `Memory lost this step is ${read(lost)}. Press a 0 or 1 under the bars to change an input.`}
      </p>
      <Playback locale={locale} at={at} last={7} seek={seek} delay={1650} key={revision} />
      <Slider
        name={zh ? '旧记忆留多少' : 'How much old memory to keep'}
        value={keep}
        min={0}
        max={1}
        step={0.1}
        onChange={(v) => {
          stop();
          setKeep(v);
        }}
      />
      <div className="pycell-bar">
        <button type="button" onClick={() => preset(0)}>
          {zh ? '第 1 步输入 1' : '1 on step 1'}
        </button>
        <button type="button" onClick={() => preset(2)}>
          {zh ? '第 3 步输入 1' : '1 on step 3'}
        </button>
        <button
          type="button"
          onClick={() => {
            stop();
            seek(0);
            setKeep(0.5);
            setInputs(first);
          }}
        >
          <RotateCcw aria-hidden="true" size={15} /> {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <details className="fade-all">
        <summary>{zh ? '核对每一步的计算' : 'Check every multiplication'}</summary>
        <table>
          <thead>
            <tr>
              <th>{zh ? '步' : 'Step'}</th>
              <th>{zh ? '保留比例 × 旧记忆 + 输入' : 'Keep × old memory + input'}</th>
              <th>{zh ? '新记忆' : 'New memory'}</th>
            </tr>
          </thead>
          <tbody>
            {inputs.map((v, i) => (
              <tr key={i} className={at === i ? 'is-on' : ''}>
                <td>{i + 1}</td>
                <td>
                  <Formula tex={String.raw`${keep}\cdot${num(i ? memory[i - 1]! : 0, 8)}+${v}`} />
                </td>
                <td>{show(memory[i]!, 8)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}

export default withReadyControls(MemoryFade);
