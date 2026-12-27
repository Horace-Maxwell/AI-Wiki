import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { tally } from '../../lib/lesson-code';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import Playback from './Playback';
import './drink-days.css';
import '../../styles/lessons.css';

const TEXT = 'the cat sat on the mat the cat ran';

/** Fill a dictionary one word at a time, from any text. */
function WordTally({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [text, setText] = useState(TEXT);
  const [after, setAfter] = useState(0);
  const [at, setAt] = useState(0);
  useBoardState('tally', { text, after, at }, (s) => {
    if (
      typeof s.text === 'string' &&
      s.text.length <= 12000 &&
      integer(s.after, 1) &&
      integer(s.at, s.text.split(/\s+/).filter(Boolean).length)
    ) {
      setText(s.text);
      setAfter(s.after);
      setAt(s.at);
    }
  });
  const words = text.split(/\s+/).filter(Boolean);
  const target = after ? words[0] : undefined;
  const { counts, key, fresh } = tally(words, at, target);
  const most = counts.reduce((max, [, n]) => Math.max(max, n), 1);
  const sum = counts.reduce((a, [, n]) => a + n, 0);
  const last = words[at - 1];
  const prev = words[at - 2];
  const number = counts.find(([name]) => name === key)?.[1] ?? 0;
  const end = at >= words.length;
  const [revision, revise] = useState(0);
  const reset = () => {
    revise((r) => r + 1);
    setAt(0);
  };
  return (
    <div className="knob day-tally">
      <label>
        <span>
          {zh ? '文字（可以改，词之间要有空格）' : 'Edit the text. Separate words with spaces.'}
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
      <div
        className="tally-tokens"
        role="group"
        aria-label={zh ? '数到哪个词？' : 'Count up to a word'}
      >
        {words.map((w, i) => (
          <button
            key={i}
            type="button"
            data-after={target !== undefined && i === at - 2}
            aria-label={zh ? `数到第 ${i + 1} 个词，${w}` : `Through word ${i + 1}, “${w}”`}
            onClick={() => {
              revise((r) => r + 1);
              setAt(i + 1);
            }}
            aria-pressed={i === at - 1}
            data-counted={i < at && (target === undefined || words[i - 1] === target)}
          >
            {w}
          </button>
        ))}
      </div>
      <div className="tally-explain">
        <span>
          {at ? (target ? `${prev ?? '∅'} → ${last}` : last) : zh ? '下一个词' : 'Next word'}
        </span>
        <strong>
          {key === undefined
            ? at
              ? zh
                ? '跳过'
                : 'Skip'
              : '…'
            : `${number - 1} + 1 = ${number}`}
        </strong>
        <span>
          {zh ? '总计' : 'Counted'} <b>{sum}</b> / {at}
        </span>
      </div>
      <table className="knob-dict">
        <thead>
          <tr>
            <th>{zh ? '键：词' : 'Key: the word'}</th>
            <th>{zh ? '值：次数' : 'Count'}</th>
            <th>{zh ? '占比' : 'Share'}</th>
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
              <td>
                <Formula tex={String.raw`\dfrac{${n}}{${sum}}`} />
              </td>
            </tr>
          ))}
          {!counts.length && (
            <tr>
              <td colSpan={3}>{zh ? '空字典 { }' : 'an empty dictionary { }'}</td>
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
      <div className="tally-dock">
        <Playback
          reset
          locale={locale}
          revision={revision}
          at={at}
          seek={setAt}
          last={words.length}
          delay={1650}
          counter={`${at} / ${words.length}`}
          nextLabel={zh ? '下一个词' : 'Next word'}
        />
        <button
          type="button"
          disabled={end}
          onClick={() => {
            revise((r) => r + 1);
            setAt(words.length);
          }}
        >
          {zh ? '直接数完' : 'Count them all'}
        </button>
      </div>
    </div>
  );
}

export default withReadyControls(WordTally);
