import { useState } from 'react';
import { fade } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';

/** new memory = keep × old memory + input, one step per word. */
export default function MemoryFade({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [inputs, setInputs] = useState([1, 0, 0, 0, 0, 0, 0, 0]);
  const [keep, setKeep] = useState(0.5);
  const memory = fade(inputs, keep);
  const most = Math.max(1, ...memory);
  return (
    <div className="knob">
      <table>
        <thead>
          <tr>
            <th>{zh ? '第几步' : 'Step'}</th>
            <th>{zh ? '输入（可点）' : 'Input (press)'}</th>
            <th>{zh ? '新的记忆' : 'New memory'}</th>
          </tr>
        </thead>
        <tbody>
          {inputs.map((input, i) => (
            <tr key={i}>
              <td>{i + 1}</td>
              <td>
                <button
                  type="button"
                  aria-pressed={input === 1}
                  aria-label={
                    zh ? `第 ${i + 1} 步的输入 ${input}` : `Input at step ${i + 1}: ${input}`
                  }
                  onClick={() => setInputs(inputs.map((v, j) => (i === j ? 1 - v : v)))}
                >
                  {input}
                </button>
              </td>
              <td>
                <span className="knob-share">
                  <i
                    style={{ width: `${(memory[i]! / most) * 100}%`, background: 'var(--blue)' }}
                  />
                </span>
                {show(keep)} × {show(i ? memory[i - 1]! : 0, 3)} + {input} ={' '}
                <b>{show(memory[i]!, 3)}</b>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Slider
        name={zh ? '旧记忆留多少' : 'How much old memory to keep'}
        value={keep}
        min={0}
        max={1}
        step={0.1}
        onChange={setKeep}
      />
    </div>
  );
}
