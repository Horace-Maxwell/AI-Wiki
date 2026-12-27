import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { mergePair, pairCounts } from '../../lib/lesson-llm';
import type { Locale } from '../../lib/types';
import { useMini } from './useMini';
import '../../styles/lessons.css';

const WORDS = ['low', 'lower', 'lowest'].map((w) => [...w]);

/** Merge the most common pair again and again; then cut real text with the site's tokenizer. */
function TokenCutter({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const { model, failed } = useMini();
  const [steps, setSteps] = useState<string[][][]>([WORDS]);
  const [text, setText] = useState('learning two strawberry tokenization');
  const words = steps.at(-1)!;
  const pairs = pairCounts(words);
  const best = pairs[0];
  const size = words.reduce((n, w) => n + w.length, 0);
  const pieces = model?.encode(text) ?? [];
  const reduced = pieces.map((id) => model!.token(id)).join('');
  const original = text.toLowerCase().replace(/\s+/g, ' ').trimEnd();
  const repeats = best && best[1] > 1;
  const highlighted = (row: string[], j: number) =>
    repeats && [j - 1, j].some((i) => i >= 0 && row[i] + ' ' + row[i + 1] === best[0]);
  return (
    <div className="knob token-demo">
      <div className="merge-stage">
        <div className="knob-tokens">
          {words.map((word, i) => (
            <span key={i}>
              {word.map((piece, j) => (
                <code
                  key={piece + j}
                  data-chosen={highlighted(word, j)}
                  className={piece.length > 1 ? 'is-merged' : ''}
                >
                  {piece}
                </code>
              ))}
            </span>
          ))}
        </div>
        <div className="merge-counts">
          <b>{zh ? '相邻组合与次数' : 'Neighbouring pairs and counts'}</b>
          {pairs.map(([pair, n], i) => (
            <div key={pair} data-selected={i === 0 && repeats}>
              <span>{pair.replace(' ', ' + ')}</span>
              <i style={{ width: (100 * n) / 3 + '%' }}></i>
              <b>{n}</b>
            </div>
          ))}
        </div>
      </div>
      <p className="knob-score" aria-live="polite">
        <span className="merge-ledger">
          {zh ? '本轮词块数' : 'Pieces this round'}{' '}
          <Formula tex={String.raw`${words.map((w) => w.length).join('+')}=${size}`} />
          {best && best[1] > 1 ? (
            <>
              {zh ? '合并后' : 'After merge'}{' '}
              <Formula tex={String.raw`${size}-${best[1]}=${size - best[1]}`} />
            </>
          ) : null}
        </span>
        {best && best[1] > 1
          ? zh
            ? `最常挨在一起的一对是 ${best[0].replace(' ', ' + ')}，出现 ${best[1]} 次。`
            : `The most common neighbours are ${best[0].replace(' ', ' + ')}, seen ${best[1]} times.`
          : zh
            ? '没有哪一对出现两次以上了，合并到此为止。'
            : 'No pair appears more than once now, so merging stops.'}
        {repeats && pairs[1]?.[1] === best[1] && (
          <span className="knob-line-break">
            {zh
              ? '次数相同时，选从左到右最先遇到的组合。'
              : 'There’s a tie. The first pair encountered from left to right wins.'}
          </span>
        )}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={!best || best[1] < 2}
          onClick={() => setSteps([...steps, mergePair(words, best![0])])}
        >
          {zh ? '合并这一对' : 'Merge this pair'}
        </button>
        <button
          type="button"
          disabled={steps.length === 1}
          onClick={() => setSteps(steps.slice(0, -1))}
        >
          {zh ? '撤销合并' : 'Undo merge'}
        </button>
        <button type="button" onClick={() => setSteps([WORDS])}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <label>
        <span>
          {zh
            ? '用本站的小模型切你写的英文'
            : 'Cut your own English text with this site’s small model'}
        </span>
        <textarea rows={2} value={text} maxLength={300} onChange={(e) => setText(e.target.value)} />
      </label>
      <div className="knob-tokens">
        <span>
          {pieces.map((id, i) => (
            <code key={i} className={i % 2 ? 'is-merged' : ''}>
              {model!.token(id).replace(/^ /, '␣')}
              <small>{id}</small>
            </code>
          ))}
        </span>
      </div>
      <p className="is-muted">
        {failed
          ? zh
            ? '未能加载英文模型。上方的手动合并仍可用。'
            : 'The English model could not load. You can still merge the three words above.'
          : model
            ? zh
              ? `${[...text].length} 个 Unicode 码位，切成 ${pieces.length} 个 token。␣ 表示空格。`
              : `${[...text].length} Unicode code points, ${pieces.length} tokens. ␣ stands for a space.`
            : zh
              ? '正在下载小模型……'
              : 'Downloading the small model…'}
      </p>
      <p className="knob-note">
        {zh
          ? '下方数字是词表中的 ID。模型先把英文改成小写，再把连续的空白合并成一个空格。'
          : 'The number below a piece is its vocabulary ID. This model lowercases English and collapses runs of whitespace.'}
      </p>
      {model && original !== reduced && (
        <p className="token-warning" role="status">
          {zh
            ? '词表不支持部分输入，模型会跳过它们。实际保留的文本为'
            : 'Some input is outside the vocabulary and is skipped. Text the model keeps'}{' '}
          <code>{reduced || '∅'}</code>
        </p>
      )}
    </div>
  );
}

export default withReadyControls(TokenCutter);
