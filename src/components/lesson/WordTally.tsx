import { useState } from 'react';
import { tally } from '../../lib/lesson-code';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import '../../styles/lessons.css';

const TEXT = 'the cat sat on the mat the cat ran';

/** Fill a dictionary one word at a time, from any text. */
export default function WordTally({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [text, setText] = useState(TEXT);
  const [after, setAfter] = useState(0);
  const [at, setAt] = useState(0);
  const words = text.split(/\s+/).filter(Boolean);
  const target = after ? words[0] : undefined;
  const { counts, key, fresh } = tally(words, at, target);
  const most = Math.max(...counts.map(([, n]) => n), 1);
  const end = at >= words.length;
  const reset = () => setAt(0);
  return (
    <div className="knob">
      <label>
        <span>
          {zh ? '文字（可以改，词之间要有空格）' : 'Text (change it; put a space between words)'}
        </span>
        <textarea
          rows={2}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            reset();
          }}
        />
      </label>
      <Choice
        name={zh ? '数什么' : 'What to count'}
        options={[
          [0, zh ? '数每个词' : 'Count every word'],
          [1, zh ? `数“${words[0] ?? '…'}”后面的词` : `Count what follows “${words[0] ?? '…'}”`],
        ]}
        value={after}
        onChange={(v) => {
          setAfter(v);
          reset();
        }}
      />
      <p className="knob-words">
        {words.map((w, i) => (
          <span key={i} className={i === at - 1 ? 'is-on' : i < at ? 'is-done' : ''}>
            {w}
          </span>
        ))}
      </p>
      <table className="knob-dict">
        <thead>
          <tr>
            <th>{zh ? '键：词' : 'Key: the word'}</th>
            <th>{zh ? '值：次数' : 'Value: the count'}</th>
          </tr>
        </thead>
        <tbody>
          {counts.map(([word, n]) => (
            <tr key={word} className={word === key ? 'is-on' : ''}>
              <td>"{word}"</td>
              <td>
                <span className="knob-bar">
                  <i style={{ width: `${((n / most) * 70).toFixed(1)}%` }} /> {n}
                </span>
              </td>
            </tr>
          ))}
          {!counts.length && (
            <tr>
              <td colSpan={2}>{zh ? '空字典 { }' : 'an empty dictionary { }'}</td>
            </tr>
          )}
        </tbody>
      </table>
      <p className="knob-score" aria-live="polite">
        {!words.length
          ? zh
            ? '先输入几个词。'
            : 'Type some words first.'
          : !at
            ? zh
              ? '按“下一个词”开始。'
              : 'Press “Next word” to begin.'
            : key === undefined
              ? zh
                ? at === 1
                  ? '第一个词前面没有词，所以不数。'
                  : `紧挨在“${words[at - 1]}”前面的不是“${target}”，所以不数。`
                : at === 1
                  ? 'Nothing comes before the first word, so it is not counted.'
                  : `The word right before “${words[at - 1]}” is not “${target}”, so it is not counted.`
              : fresh
                ? zh
                  ? `“${key}”还不在字典里：新建一个键，次数从 1 开始。`
                  : `“${key}” is not in the dictionary yet: add the key and start its count at 1.`
                : zh
                  ? `“${key}”已经在字典里：次数加 1。`
                  : `“${key}” is already in the dictionary: add 1 to its count.`}
      </p>
      <div className="pycell-bar">
        <button type="button" className="is-main" disabled={end} onClick={() => setAt(at + 1)}>
          {zh ? '下一个词' : 'Next word'}
        </button>
        <button type="button" disabled={end} onClick={() => setAt(words.length)}>
          {zh ? '直接数完' : 'Count them all'}
        </button>
        <button type="button" disabled={!at} onClick={reset}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
