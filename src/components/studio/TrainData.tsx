import { MathLine, numberTex as num } from './MathLine';
import type { TrainingLens } from './training-lens';
import DataPairs from './DataPairs';
import { useMemo, useState } from 'react';
import { ArrowRight, Check, Database, Hash } from 'lucide-react';
import {
  corpora,
  countTargets,
  parameters,
  readData,
  row,
  WIDTH,
  type Corpus,
  type Data,
  type DataError,
  type Forward,
} from '../../lib/tiny-gpt';
import { fine, Switches } from './StudioSteps';
import { lineText } from './train-state';
import type { TrainProps } from './TrainChart';

const errors: Record<DataError, [string, string]> = {
  count: [
    'Use 2–16 training lines and 1–6 held-out lines.',
    '请输入 2 至 16 句训练文本，另留 1 至 6 句验证文本。',
  ],
  length: [
    'Put 2–8 words on each line. Use spaces, including in Chinese.',
    '每句 2 至 8 个词。中英文都要用空格分词。',
  ],
  word: [
    'Use up to 14 characters per word. Leave ↵ for sentence boundaries.',
    '每个词最多 14 个字符。↵ 留作句子边界。',
  ],
  vocab: ['Keep the training vocabulary to 32 different words.', '训练文本里的不同词最多 32 个。'],
  unknown: [
    'Use only words from the training vocabulary in your held-out set. Capitalization matters.',
    '验证文本只能用训练文本里出现过的词，注意大小写。',
  ],
  leak: [
    'Keep whole sentences apart. One of the held-out lines also appears in training.',
    '有一句验证文本也出现在训练集中。请保留没见过的组合。',
  ],
};
export function DataPanel({
  exp,
  zh,
  draft,
  setDraft,
  selection,
}: { selection: TrainingLens; draft: Corpus; setDraft: (x: Corpus) => void } & TrainProps) {
  const result = useMemo(() => readData(draft), [draft]);
  const { run, apply } = exp;
  const same = run.lines.train === draft.train && run.lines.test === draft.test;
  const preset = corpora.findIndex((c) => c.test === draft.test && c.train === draft.train);
  const data = typeof result === 'string' ? null : result;
  return (
    <>
      <div className="studio-tools">
        <Switches
          items={
            zh ? ['小球', '中文例句', '猫和狗'] : ['Rolling objects', 'Chinese', 'Cats & dogs']
          }
          index={preset}
          label={zh ? '选择语料' : 'Example sentences'}
          change={(i) => setDraft(corpora[i]!)}
        />
        <button
          className="studio-button main"
          disabled={!data || same}
          onClick={() => apply(draft)}
        >
          {same ? <Check size={18} /> : <Database size={18} />}
          {same
            ? zh
              ? '正在使用'
              : 'In use'
            : zh
              ? '使用新句子并重置权重'
              : 'Use data & reset weights'}
        </button>
        {!same && (
          <button className="studio-button quiet" onClick={() => setDraft(run.lines)}>
            {zh ? '撤销编辑' : 'Discard edits'}
          </button>
        )}
      </div>
      <div className="studio-split gpt-data">
        <label className="studio-field">
          <b>{zh ? '给模型读的句子' : 'Sentences the model learns from'}</b>
          <textarea
            maxLength={2500}
            rows={6}
            spellCheck="false"
            value={draft.train}
            onChange={(e) => setDraft({ ...draft, train: e.target.value })}
          />
          <small>
            {zh
              ? '每行一句，每句 2 至 8 个词。用空格分开，重复的句子会多算一次。'
              : 'One sentence per line, 2–8 space-separated words. Repeat a sentence to give it extra weight.'}
          </small>
        </label>
        <aside className="studio-stack">
          <label className="studio-field">
            <b>{zh ? '考它的新组合' : 'Unseen combinations'}</b>
            <textarea
              maxLength={1000}
              rows={3}
              spellCheck="false"
              value={draft.test}
              onChange={(e) => setDraft({ ...draft, test: e.target.value })}
            />
          </label>
          {data ? (
            <div className="gpt-counts">
              {[
                [data.train.length, zh ? '训练句' : 'training lines'],
                [countTargets(data.train), zh ? '预测目标' : 'predictions'],
                [data.vocab.length, zh ? '词元种类' : 'token types'],
              ].map(([n, label]) => (
                <span key={label}>
                  <strong>{n}</strong>
                  {label}
                </span>
              ))}
            </div>
          ) : (
            <p role="alert">{errors[result as DataError][zh ? 1 : 0]}</p>
          )}
          <small>
            {zh
              ? '这些句子只用来打分。参数更新只看左侧的训练句。'
              : 'We score these lines separately. Only the training lines contribute to an update.'}
          </small>
        </aside>
      </div>
      {data && <DataPairs data={data} zh={zh} selection={same ? selection : undefined} />}
      {data && (
        <MathLine
          zh={zh}
          label={
            zh
              ? '训练目标总数 · 每行还要预测一次结束符'
              : 'Training targets · include one end marker per line'
          }
          rule={String.raw`N=\sum_{s=1}^{${data.train.length}}(n_s+1)`}
          value={String.raw`N=${countTargets(data.train) - data.train.length}+${data.train.length}=${countTargets(data.train)}`}
        />
      )}
      {data && (
        <small>
          {zh
            ? '其中 nₛ 是第 s 行的词数。每次更新都用这 N 个目标。'
            : 'Here nₛ counts the words on line s. Each update uses all N targets.'}
        </small>
      )}
      <p className="studio-takeaway">
        {zh
          ? '先把第一行的最后一个词遮住。你靠哪个词猜到了结尾？试着交换两行的结尾，再用这组句子训练一次。'
          : 'Cover the last word on line one. Which earlier word gave away the ending? Swap the endings of two lines, apply your edits and train again.'}{' '}
        {zh
          ? '改动只保存在当前浏览器标签页的会话中。'
          : 'Your edits stay in this browser tab’s session when storage is available.'}
      </p>
    </>
  );
}

export type Inspection = TrainProps &
  TrainingLens & { trace: Forward; go: (i: number, scroll?: boolean) => void };
export function Sentence({ exp, zh, which, setWhich }: Inspection) {
  const { data } = exp.run;
  return (
    <label className="gpt-query">
      {zh ? '例句' : 'Sentence'}
      <select value={which} onChange={(e) => setWhich(+e.target.value)}>
        {[...data.train, ...data.test].map((line, i) => (
          <option key={i} value={i}>
            {i < data.train.length ? (zh ? '训练' : 'Train') : zh ? '验证' : 'Held out'} ·{' '}
            {lineText(data, line.slice(1, -1))}
          </option>
        ))}
      </select>
    </label>
  );
}

function TokenPair({
  data,
  sentence,
  pos,
  setPos,
  zh,
}: {
  data: Data;
  sentence: number[];
  pos: number;
  setPos: (p: number) => void;
  zh: boolean;
}) {
  return (
    <div
      className="gpt-pairs"
      role="group"
      aria-label={zh ? '选一个输入和目标' : 'Choose an input and its target'}
    >
      <span>
        <span>{zh ? '读到' : 'Read'}</span>
        <span>{zh ? '预测' : 'Guess'}</span>
      </span>
      {sentence.slice(0, -1).map((id, i) => (
        <button aria-pressed={pos === i} onClick={() => setPos(i)} key={i}>
          <b>{data.vocab[id]}</b>
          <ArrowRight size={16} />
          <b>{data.vocab[sentence[i + 1]!]}</b>
        </button>
      ))}
    </div>
  );
}

export function TokenPanel(props: Inspection) {
  const { exp, zh, sentence, pos, setPos, trace } = props;
  const { model, data } = exp.run;
  const { component } = props.lens;
  const pick = (component: number) => props.patch({ component, cell: 0, matrix: undefined });
  const [table, show] = useState(false);
  const token = sentence[pos]!;
  const a = row(trace.token, pos),
    b = row(trace.position, pos),
    c = row(trace.x, pos);
  return (
    <>
      <div className="studio-tools">
        <Sentence {...props} />
        <button className="studio-button quiet" aria-expanded={table} onClick={() => show(!table)}>
          <Hash size={18} />
          {zh ? '词元编号' : 'Token IDs'}
        </button>
      </div>
      {table && (
        <div className="gpt-vocab">
          {data.vocab.map((w, i) => (
            <code key={w}>
              {w} = {i}
            </code>
          ))}
        </div>
      )}
      <div className="studio-split">
        <div className="studio-stack">
          <h2>{zh ? '把答案往左挪一格' : 'Shift the answers left'}</h2>
          <TokenPair {...{ data, sentence, pos, setPos, zh }} />
          <p>
            {zh
              ? `看到「${lineText(data, sentence.slice(0, pos + 1))}」，下一格的目标是「${data.vocab[sentence[pos + 1]!]}」。↵ 在开头让模型猜第一个词，在末尾教它停下。`
              : `Given “${lineText(data, sentence.slice(0, pos + 1))}”, the target is “${data.vocab[sentence[pos + 1]!]}”. The opening ↵ asks for the first word. The closing ↵ teaches the model to stop.`}
          </p>
        </div>
        <aside className="studio-stack">
          <h2>{zh ? '词向量加上位置向量' : 'Word plus position'}</h2>
          <div className="gpt-vectors">
            {[
              [data.vocab[token]!, a],
              ['+ ' + (zh ? '位置 ' : 'position ') + pos, b],
              ['= x', c],
            ].map(([label, value]) => (
              <div key={String(label)}>
                <span>{String(label)}</span>
                <div>
                  {Array.from(value as Float64Array, (n, i) => (
                    <button
                      type="button"
                      title={fine(n)}
                      key={i}
                      aria-label={label + ' ' + (i + 1) + ' · ' + fine(n)}
                      aria-pressed={i === component}
                      onClick={() => pick(i)}
                      style={{
                        background: `color-mix(in srgb, var(--${n < 0 ? 'orange' : 'blue'}) ${Math.min(96, 12 + Math.abs(n) * 125)}%, var(--paper))`,
                      }}
                    />
                  ))}
                </div>
              </div>
            ))}
          </div>
          <MathLine
            zh={zh}
            label={
              zh
                ? `第 ${component + 1} 列 · 词元 ${token}，位置 ${pos}`
                : `Column ${component + 1} · token ${token}, position ${pos}`
            }
            rule={String.raw`x_{${pos},${component}}=E_{${token},${component}}+P_{${pos},${component}}`}
            value={String.raw`${num(a[component]!, 5)}+${num(b[component]!, 5, true)}\approx ${num(c[component]!, 5)}`}
          />
          <small>
            {zh
              ? 'E 查词元表，P 查位置表。下标从 0 开始。'
              : 'E looks up the word, P the position. Indices start at zero.'}
          </small>
          <small>
            {zh
              ? '蓝色为正，橙色为负。点击色块读数。'
              : 'Blue is positive, orange negative. Select a square for its value.'}
          </small>
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? `词元是模型一次读写的单位。这里按空格切词。编号 ${token} 只用来查表，真正参与运算的是这一行的 ${WIDTH} 个数。表里每个数都会跟着训练改变。这台小模型一共有 ${parameters(model)} 个可调参数。`
          : `A token is one piece the model reads or writes. Here spaces separate words. ID ${token} looks up a row of ${WIDTH} numbers. Those numbers can change during training. This model has ${parameters(model)} adjustable numbers in all.`}
      </p>
    </>
  );
}
