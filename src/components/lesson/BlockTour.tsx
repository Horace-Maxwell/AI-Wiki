import { withReadyControls } from '../withReadyControls';
import Playback from './Playback';
import { useState } from 'react';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { traceBlock, tokens as WORDS } from '../../lib/block-trace';
import { Choice } from './kit';
import BlockDetail from './BlockDetail';

const examples = [traceBlock(false), traceBlock(true)];
/** Follow a 3 × 4 table through one block. Its size never changes. */
function BlockTour({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [step, setStep] = useState(0);
  const [example, load] = useState(0);
  const [revision, pause] = useState(0);
  const trace = examples[example]!,
    stages = trace.stages;
  const [[r, c], choose] = useState<[number, number]>([1, 0]);
  const names = zh
    ? ['进来', '注意力算出的改动', '加回去', '小网络算出的改动', '再加回去']
    : [
        'Coming in',
        'Change from attention',
        'Add it back',
        'Change from the small network',
        'Add it back again',
      ];
  const notes = zh
    ? [
        '3 个 token，每个 4 个数。一行是一个 token。',
        '先把每行的数调匀，再让各个 token 互相看。每行得到一份改动。',
        '把改动加到原来的数上。原来的内容还在。',
        '每行单独进同一个小网络，这一步不看别的 token。',
        '再加一次。出去的表还是 3 × 4，可以直接送进下一个块。',
      ]
    : [
        '3 tokens with 4 numbers each. One row is one token.',
        'Even out each row, then let the tokens look at each other. Each row gets a change.',
        'Add the change to the original numbers. The original is still in there.',
        'Each row goes through the same small network alone. No looking at other tokens here.',
        'Add once more. The table going out is still 3 × 4, ready for the next block.',
      ];
  return (
    <div className="knob block-tour">
      <div className="block-modes">
        <Choice
          name={zh ? '输入与参数' : 'Input and weights'}
          value={example}
          onChange={(v) => {
            load(v);
            pause((t) => t + 1);
          }}
          options={[
            [0, zh ? '手算版' : 'By hand'],
            [1, zh ? '与 Python 对照' : 'Match Python'],
          ]}
        />
        <span>
          {zh ? '行数 × 宽度' : 'Rows × width'} <b>3 × 4</b>
        </span>
      </div>
      <ol className="knob-steps">
        {names.map((n, i) => (
          <li key={i}>
            <button
              type="button"
              aria-pressed={i === step}
              onClick={() => {
                pause((t) => t + 1);
                setStep(i);
              }}
            >
              {i + 1}. {n}
            </button>
          </li>
        ))}
      </ol>
      <table className="knob-table">
        <tbody>
          {stages[step]!.map((row, i) => (
            <tr key={i}>
              <th scope="row">{WORDS[i]}</th>
              {row.map((v, j) => (
                <td
                  key={j}
                  style={{
                    backgroundColor: `rgb(${v < 0 ? '217 115 13' : '7 85 255'} / ${Math.min(0.6, Math.abs(v) / 5).toFixed(2)})`,
                  }}
                >
                  <button
                    type="button"
                    aria-label={`${WORDS[i]} · ${j + 1} → ${show(v)}`}
                    aria-pressed={i === r && j === c}
                    onClick={() => {
                      pause((t) => t + 1);
                      choose([i, j]);
                    }}
                  >
                    <span key={step}>
                      {step % 2 && v > 0 ? '+' : ''}
                      {show(v)}
                    </span>
                  </button>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="block-trace">
        <div>
          <small>{zh ? '选一个数' : 'Select a number'}</small>
          <b>
            {WORDS[r]} · {zh ? `第 ${c + 1} 列` : `column ${c + 1}`}
          </b>
        </div>
        {([0, 1, 2, 3, 4] as const).map((k) => (
          <div key={k} data-current={k === step} data-later={k > step}>
            <small>
              {
                (zh
                  ? ['输入', '注意力', '相加', '小网络', '再相加']
                  : ['Input', 'Attention', 'Sum', 'Network', 'Sum'])[k]
              }
            </small>
            <b>{k > step ? '·' : show(stages[k]![r]![c]!, 3)}</b>
          </div>
        ))}
      </div>
      <BlockDetail trace={trace} r={r} c={c} locale={locale} step={step} />
      <p className="knob-note" aria-live="polite">
        {notes[step]}{' '}
        {step > 0 && (zh ? '表中数值经过四舍五入。' : 'Values are rounded for display.')}
      </p>
      <Playback
        locale={locale}
        at={step}
        last={4}
        seek={setStep}
        names={names}
        revision={revision}
        delay={5000}
      />
      {trace.python && (
        <div className="cell-compare">
          {zh
            ? `在第一段 Python 末尾加上这行就能核对输出。`
            : `Append this line to the first Python cell to check the output.`}{' '}
          <code>
            print(round(out[{r}, {c}], 4))
          </code>
        </div>
      )}
    </div>
  );
}

export default withReadyControls(BlockTour);
