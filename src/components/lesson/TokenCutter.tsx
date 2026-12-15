import { useState } from 'react';
import { mergePair, pairCounts } from '../../lib/lesson-llm';
import type { Locale } from '../../lib/types';
import { useMini } from './useMini';
import '../../styles/lessons.css';

const WORDS = ['low', 'lower', 'lowest'].map((w) => [...w]);

/** Merge the most common pair again and again; then cut real text with the site's tokenizer. */
export default function TokenCutter({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const { model } = useMini();
  const [steps, setSteps] = useState<string[][][]>([WORDS]);
  const [text, setText] = useState('learning two strawberry tokenization');
  const words = steps.at(-1)!;
  const pairs = pairCounts(words);
  const best = pairs[0];
  const pieces = model?.encode(text) ?? [];
  return (
    <div className="knob">
      <div className="knob-tokens">
        {words.map((word, i) => (
          <span key={i}>
            {word.map((piece, j) => (
              <code key={j} className={piece.length > 1 ? 'is-merged' : ''}>
                {piece}
              </code>
            ))}
          </span>
        ))}
      </div>
      <p className="knob-score" aria-live="polite">
        {best && best[1] > 1
          ? zh
            ? `最常挨在一起的一对是 ${best[0].replace(' ', ' + ')}，出现 ${best[1]} 次。`
            : `The most common neighbours are ${best[0].replace(' ', ' + ')}, seen ${best[1]} times.`
          : zh
            ? '没有哪一对出现两次以上了，合并到此为止。'
            : 'No pair appears more than once now, so merging stops.'}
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
            </code>
          ))}
        </span>
      </div>
      <p className="is-muted">
        {model
          ? zh
            ? `${text.length} 个字符，切成 ${pieces.length} 个 token。␣ 表示空格。`
            : `${text.length} characters, ${pieces.length} tokens. ␣ stands for a space.`
          : zh
            ? '正在下载小模型……'
            : 'Downloading the small model…'}
      </p>
    </div>
  );
}
