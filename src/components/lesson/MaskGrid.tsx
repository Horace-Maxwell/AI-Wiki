import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber as num } from './Formula';
import { show } from '../../lib/lesson-math';
import { maskedRow } from '../../lib/block-trace';

import { LockKeyhole } from 'lucide-react';
import './mask-lab.css';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';

const WORDS = ['the', 'cat', 'sat', 'down'];
const SCORES = [
  [1, 2, 0, 1],
  [2, 1, 1, 0],
  [0, 2, 1, 2],
  [1, 1, 2, 1],
];

/** Who may look at whom. Hidden scores become −∞, so their share is 0. */
function MaskGrid({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [masked, setMasked] = useState(0);
  const [row, setRow] = useState(1);
  const [changed, edit] = useState<Record<number, number>>({});
  const original = SCORES.map((r, i) => r.map((s, j) => (j === i + 1 ? (changed[i] ?? s) : s)));
  const calculated = original.map((s, i) => maskedRow(s, i, !!masked));
  const scores = calculated.map((r) => r.visible);
  const shares = calculated.map((r) => r.weights);
  const current = scores[row]!;
  const blocked = shares[row]!.slice(row + 1).reduce((a, b) => a + b, 0);
  const total = current.reduce((s, v) => s + Math.exp(v), 0);
  const baseline = maskedRow(SCORES[row]!, row, !!masked).weights;
  const stamp = (p: number) => (p > 0 && p < 0.0005 ? '<0.001' : show(p, 3));
  const grid = (values: number[][], digits: number, caption: string) => (
    <table>
      <caption>{caption}</caption>
      <thead>
        <tr>
          <td />
          {WORDS.map((w) => (
            <th key={w} scope="col">
              {w}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {WORDS.map((w, i) => (
          <tr key={w} className={i === row ? 'is-on' : ''}>
            <th scope="row">{w}</th>
            {values[i]!.map((v, j) => (
              <td
                key={j}
                className={masked && j > i ? 'is-hidden' : ''}
                style={
                  digits
                    ? { backgroundColor: `rgb(7 85 255 / ${(v * 0.6).toFixed(2)})` }
                    : undefined
                }
              >
                {v === -Infinity ? '−∞' : digits ? stamp(v) : show(v, digits)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
  const allowed = WORDS.filter((_, j) => !masked || j <= row);
  return (
    <div className="knob mask-lab">
      <Choice
        name={zh ? '遮挡' : 'Mask'}
        options={[
          [0, zh ? '不遮' : 'No mask'],
          [1, zh ? '遮住后面的词' : 'Hide later words'],
        ]}
        value={masked}
        onChange={setMasked}
      />
      <Choice
        name={zh ? '轮到哪个词' : 'Whose turn'}
        options={WORDS.map((w, i) => [i, w] as const)}
        value={row}
        onChange={setRow}
      />
      <div
        className="mask-flow"
        aria-label={zh ? '所选词的注意力权重' : 'Attention from selected word'}
      >
        {WORDS.map((w, i) => (
          <div key={w} data-active={i === row} data-cut={!!masked && i > row}>
            <span>{w}</span>
            <div>
              {masked && i > row ? <LockKeyhole size={23} aria-hidden /> : null}
              <i style={{ height: `${100 * shares[row]![i]!}%` }} />
            </div>
            <b>
              {masked && i > row
                ? zh
                  ? '不可见'
                  : 'Hidden'
                : shares[row]![i]! < 0.0005
                  ? '<0.1%'
                  : show(shares[row]![i]! * 100, 1) + '%'}
            </b>
          </div>
        ))}
      </div>
      <div className="future-reading">
        <span>
          {zh ? '留给后面词的总权重' : 'Share going to later words'} <b>{stamp(blocked)}</b>
        </span>
        <Formula
          tex={String.raw`Z_{${row}}=\sum_j e^{S_{${row}j}+M_{${row}j}}\approx${num(total, 3)}`}
        />
      </div>
      <div className="knob-matrices">
        {grid(scores, 0, zh ? '得分' : 'Scores')}
        {grid(shares, 2, zh ? '权重（每行加起来是 1）' : 'Weights (each row adds up to 1)')}
      </div>
      <div className="future-change">
        {row + 1 < WORDS.length ? (
          <Slider
            name={
              zh
                ? '试改未来词 ' + WORDS[row + 1] + ' 的原始得分'
                : 'Original score for future word “' + WORDS[row + 1] + '”'
            }
            value={original[row]![row + 1]!}
            min={-3}
            max={7}
            step={1}
            onChange={(value) => edit((old) => ({ ...old, [row]: value }))}
          />
        ) : (
          <span>
            {zh
              ? '最后一个词后面没有可以遮挡的位置。'
              : 'No later positions follow the last token in this example.'}
          </span>
        )}
        <button
          type="button"
          onClick={() => {
            edit({});
            setRow(1);
            setMasked(0);
          }}
        >
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <div className="mask-proof">
        <span>{zh ? '本行原始概率' : 'Row before edit'}</span>
        <b>[{baseline.map(stamp).join(', ')}]</b>
        <span>{zh ? '改动后' : 'After edit'}</span>
        <b>[{shares[row]!.map(stamp).join(', ')}]</b>
      </div>
      <p className="knob-note" aria-live="polite">
        {zh
          ? `“${WORDS[row]}”能看到${allowed.join('、')}。它要猜的是后面的${row < 3 ? `“${WORDS[row + 1]}”` : '那个词'}。`
          : `“${WORDS[row]}” can attend to ${allowed.join(', ')}. It has to guess ${row < 3 ? `“${WORDS[row + 1]}”` : 'whatever comes next'}.`}
        {!masked &&
          row < 3 &&
          (zh
            ? '可答案就摆在眼前，这是作弊。'
            : ' But the answer is in plain sight. That is cheating.')}
      </p>
      <details className="mask-why">
        <summary>{zh ? '为什么要先遮再做 softmax？' : 'Why mask before softmax?'}</summary>
        <p>
          {zh
            ? '试着把后一个词的得分调到 7。打开遮挡，这个得分会被 −∞ 替换，取指数得到 0，分子分母都不受它影响。若先归一化再把后面几格擦掉，剩下的权重通常加不到 1，还要再归一化一次。'
            : 'Turn the next word’s score up to 7. With masking it is replaced by −∞. Its exponential is 0 and contributes nothing to either numerator or denominator. If we zeroed later probabilities after softmax, the remaining shares would generally sum to less than 1 and need another normalisation.'}
        </p>
        <b>
          {WORDS[row]} → {WORDS[0]}{' '}
          <Formula
            tex={String.raw`A_{${row},0}\approx\dfrac{e^{${current[0]}}}{${num(total, 3)}}`}
          />{' '}
          ≈ {stamp(shares[row]![0]!)}
        </b>
      </details>
    </div>
  );
}

export default withReadyControls(MaskGrid);
