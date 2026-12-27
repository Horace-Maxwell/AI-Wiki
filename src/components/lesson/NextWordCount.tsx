import { withReadyControls } from '../withReadyControls';
import { useMemo, useState } from 'react';
import Formula from './Formula';
import { Dices, ArrowRight, Undo2 } from 'lucide-react';
import { followers, pickFrom, wordsOf } from '../../lib/lesson-llm';
import { probabilityLabel } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import ChanceStrip from './ChanceStrip';
import { percent } from './kit';

const START = 'the cat sat on the mat the cat ran';
const limit = 40;

/** Click a word in the corpus to see all the transitions out of its row.
 * The same empirical distribution drives random and hand-picked draws. */
function NextWordCount({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [text, setText] = useState(START);
  const [written, setWritten] = useState(['the']);
  const [u, point] = useState(0.56);
  const table = useMemo(() => followers(text), [text]);
  const words = useMemo(() => wordsOf(text), [text]);
  const last = written.at(-1) ?? '';
  const row = table.get(last);
  const names = Array.from(row?.keys() ?? []);
  const counts = Array.from(row?.values() ?? []);
  const total = counts.reduce((a, b) => a + b, 0);
  const atEnd = written.length >= limit;
  const canDraw = !!row && !atEnd;
  const [lastDraw, setDraw] = useState('');
  const start = (word?: string) => {
    setWritten(word ? [word] : []);
    setDraw('');
    point(0.56);
  };
  const edit = (next: string) => {
    setText(next);
    start(wordsOf(next)[0]);
  };
  const append = (draw: number) => {
    if (!canDraw) return;
    const word = pickFrom(row, () => draw);
    const count = row.get(word)!;
    const mark = draw === u ? draw.toFixed(3) : '≈' + (Math.floor(draw * 1000) / 1000).toFixed(3);
    setDraw(
      zh
        ? `上一步，${mark} 落在「${word}」的区间。「${last}」后面 ${total} 次中有 ${count} 次接「${word}」。`
        : `Last draw ${mark} picked “${word}”. It followed “${last}” ${count} out of ${total} ${total === 1 ? 'time' : 'times'}.`,
    );
    setWritten((prev) => [...prev, word]);
  };
  return (
    <div className="knob word-view">
      <label>
        <span>
          {zh ? '它读过的全部文字（可以改）' : 'All the text it has read (you can edit it)'}
        </span>
        <textarea rows={2} value={text} onChange={(e) => edit(e.target.value)} />
      </label>
      <div className="word-tip">
        <span>
          {zh
            ? '点一个词，从它开始。空格拆词，忽略大小写，标点随词保留。'
            : 'Start from any word. Spaces split words. Case is ignored and punctuation stays attached.'}
        </span>
        <button type="button" onClick={() => edit(START)}>
          {zh ? '恢复原文' : 'Restore text'}
        </button>
      </div>
      {words.length > 0 && words.length <= 80 ? (
        <div
          className="source-pairs"
          role="group"
          aria-label={zh ? '选一个起始词' : 'Choose a starting word'}
        >
          {words.map((word, i) => {
            const follows = words[i - 1] === last;
            return (
              <button
                key={i}
                type="button"
                aria-pressed={word === last}
                data-follows={follows}
                data-swatch={names.indexOf(word) % 6}
                onClick={() => start(word)}
              >
                {follows && <ArrowRight size={14} aria-hidden />}
                {word}
              </button>
            );
          })}
        </div>
      ) : words.length > 80 ? (
        <label>
          {zh ? '起始词' : 'Start from'}
          <select value={last} onChange={(e) => start(e.target.value)}>
            {Array.from(new Set(words), (word) => (
              <option key={word} value={word}>
                {word}
              </option>
            ))}
          </select>
        </label>
      ) : null}
      <div className="knob-written" aria-live="polite">
        {written.slice(0, -1).join(' ')} <b key={written.length}>{last}</b> {canDraw && '…'}
      </div>
      {lastDraw && <div className="latest-pick">{lastDraw}</div>}
      {row && (
        <div className="word-match">
          <table>
            <thead>
              <tr>
                <th>{zh ? `「${last}」后面` : `After “${last}”`}</th>
                <th>{zh ? '次数' : 'Count'}</th>
                <th>{zh ? '占比' : 'Share'}</th>
              </tr>
            </thead>
            <tbody>
              {names.map((word, i) => {
                const count = counts[i]!,
                  p = count / total;
                return (
                  <tr key={word} data-swatch={i % 6}>
                    <td>
                      <span className="draw-key" /> {word}
                    </td>
                    <td>{count}</td>
                    <td>
                      <div className="knob-share">
                        <i style={{ width: percent(p) }} />
                      </div>
                      <Formula tex={String.raw`\frac{${count}}{${total}}`} />{' '}
                      {Number(p.toFixed(3)) === p ? '=' : '≈'} {probabilityLabel(p)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <ChanceStrip
            weights={counts}
            names={names}
            draw={u}
            change={point}
            locale={locale}
            caption={zh ? '拖动指针，试选下一个词' : 'Drag the pointer to try a word'}
          />
        </div>
      )}
      <div className="chance-controls">
        <button
          type="button"
          className="is-main"
          disabled={!canDraw}
          onClick={() => append(Math.random())}
        >
          <Dices />
          {zh ? '抽下一个词' : 'Draw the next word'}
        </button>
        <button type="button" disabled={!canDraw} onClick={() => append(u)}>
          <ArrowRight />
          {zh ? '采用指针选中的词' : 'Use the pointer'}
        </button>
        <button
          type="button"
          disabled={written.length < 2}
          onClick={() => {
            setWritten((prev) => prev.slice(0, -1));
            setDraw('');
          }}
        >
          <Undo2 />
          {zh ? '退回一个词' : 'Undo one word'}
        </button>
        <button type="button" onClick={() => start(written[0])}>
          {zh ? '重写一句' : 'Start a new sentence'}
        </button>
      </div>
      <div className="word-stop" role="status">
        {!last
          ? zh
            ? '输入至少两个词，用空格隔开。'
            : 'Enter two or more words separated by spaces.'
          : !row
            ? zh
              ? `它没见过「${last}」后面接什么，只好停下。`
              : `It has never seen anything after “${last}”, so it has to stop.`
            : atEnd
              ? zh
                ? `演示到 ${limit} 个词就停下。表里还有下一步的概率。`
                : `We stop the demo at ${limit} words. The table still shows what could come next.`
              : null}
      </div>
    </div>
  );
}

export default withReadyControls(NextWordCount);
