import { withReadyControls } from '../withReadyControls';
import { useMemo, useState } from 'react';
import { Dices, RotateCcw, Undo2, ArrowUpRight } from 'lucide-react';
import { nextTokens } from '../../lib/mini-transformer';
import { intervals, selectInterval, probabilityLabel } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import { Choice, Slider, percent } from './kit';
import { useMini } from './useMini';
import './next-model.css';

const STARTS = ['a neural network', 'the model learns to', 'this example'];

type Added = { id: number; p: number; rank: number; source: 'draw' | 'pick' };
const display = (v: string) => v.replace(/^ /, '␣').replaceAll('\n', '↵');

/** Keep generated IDs intact even if two adjacent pieces could merge when
 * their decoded string is tokenised again. Only the opening is encoded. */
function MiniNext({
  locale,
  controls = false,
}: {
  locale: Locale;
  controls?: boolean;
}) {
  const zh = locale === 'zh';
  const { model, failed } = useMini();
  const [start, begin] = useState(STARTS[0]!);
  const [history, write] = useState<Added[]>([]);
  const [heat, setHeat] = useState(1);
  const [topK, setTopK] = useState(controls ? 5 : 50);
  const [all, reveal] = useState(false);
  const ids = useMemo(
    () => (model ? [...model.encode(start), ...history.map((s) => s.id)] : []),
    [model, start, history],
  );
  const context = useMemo(() => ids.slice(-(model?.manifest.config.context ?? 48)), [ids, model]);
  const logits = useMemo(
    () => (model && context.length ? model.run(context).logits : null),
    [model, context],
  );
  const choices = useMemo(
    () => (logits ? nextTokens(logits, heat, topK) : []),
    [logits, heat, topK],
  );
  const visible = choices.slice(0, all ? choices.length : 5);
  const shown = visible.reduce((s, c) => s + c.p, 0);
  const result = history.at(-1);
  const generated = history.map((s) => model!.token(s.id)).join('');
  const limit = generated.length + start.length >= 400;
  const press = (rank: number, source: Added['source']) => {
    const choice = choices[rank];
    if (choice && !limit) write((h) => [...h, { ...choice, source, rank: rank + 1 }]);
  };
  const reset = () => {
    write([]);
    setHeat(1);
    setTopK(controls ? 5 : 50);
    reveal(false);
  };
  const draw = () =>
    press(selectInterval(intervals(choices.map((c) => c.p)), Math.random()), 'draw');
  if (failed)
    return (
      <p className="knob" role="alert">
        {zh
          ? '小模型没有下载成功。刷新页面再试。'
          : 'The small model did not download. Reload the page to try again.'}
      </p>
    );
  return (
    <div className="knob next-model">
      <Choice
        name={zh ? '开头' : 'Opening'}
        options={STARTS.map((s) => [s, s] as const)}
        value={start}
        onChange={(s) => {
          begin(s);
          write([]);
        }}
      />
      <div className="model-tape">
        <div aria-live="polite">
          {start}
          <b>{generated}</b>
          <span className="last-caret" aria-hidden />
        </div>
        <div className="mini-piece-info">
          {result ? (
            <span>
              {result.source === 'draw'
                ? zh
                  ? '刚抽到'
                  : 'Last draw'
                : zh
                  ? '你选择了'
                  : 'You picked'}{' '}
              <b>{display(model!.token(result.id))}</b>
              {' · '}
              {zh ? '排名' : 'Rank'} {result.rank}
              {' · '}
              {zh ? '当时的概率' : 'Chance then'} {probabilityLabel(result.p)}
            </span>
          ) : (
            <span>
              {zh
                ? '选一个词块，或让模型随机抽。'
                : 'Pick a piece below or let the model draw one.'}
            </span>
          )}
          <span>
            {zh ? '窗口' : 'Context'} {context.length} / {model?.manifest.config.context ?? 48}
          </span>
        </div>
      </div>
      <div className="mini-controls">
        <button
          type="button"
          className="is-main"
          disabled={!choices.length || limit}
          onClick={draw}
        >
          <Dices />
          {model
            ? zh
              ? '抽下一块'
              : 'Draw the next piece'
            : zh
              ? '正在下载小模型'
              : 'Downloading the small model'}
        </button>
        <button
          type="button"
          disabled={!history.length}
          onClick={() => write(history.slice(0, -1))}
        >
          <Undo2 />
          {zh ? '撤回一步' : 'Undo'}
        </button>
        <button type="button" onClick={reset}>
          <RotateCcw />
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      {limit && (
        <div role="status">
          {zh
            ? '已达到本次演示的长度限制。可以撤回或重新开始。'
            : 'The demo reached its length limit. Undo a step or start over.'}
        </div>
      )}
      {controls && (
        <div className="model-sliders">
          <Slider
            name={zh ? '温度' : 'Temperature'}
            value={heat}
            min={0.2}
            max={2}
            step={0.1}
            onChange={setHeat}
          />
          <Slider
            name={zh ? '只从前几名里抽（top-k）' : 'Draw only from the top (top-k)'}
            value={topK}
            min={1}
            max={50}
            step={1}
            onChange={(v) => {
              if (v <= 5) reveal(false);
              setTopK(v);
            }}
          />
        </div>
      )}
      {choices.length > 0 && (
        <div className="mini-distribution">
          <span>
            {zh ? `前 ${visible.length} 名合计` : `Top ${visible.length} combined`}{' '}
            <b>{visible.length === choices.length ? '1' : probabilityLabel(shown)}</b>
          </span>
          <span>
            {zh ? '可抽的候选' : 'Eligible pieces'} <b>{choices.length}</b>
          </span>
          {choices.length > 5 && (
            <button type="button" aria-expanded={all} onClick={() => reveal(!all)}>
              {all
                ? zh
                  ? '只看前五'
                  : 'Show top 5'
                : zh
                  ? `看全部 ${choices.length} 个`
                  : `Show all ${choices.length}`}
            </button>
          )}
        </div>
      )}
      <table>
        <thead>
          <tr>
            <th>{zh ? '下一块文字' : 'Next piece of text'}</th>
            <th>{zh ? '概率' : 'Chance'}</th>
          </tr>
        </thead>
        <tbody>
          {visible.map((choice, i) => (
            <tr key={choice.id}>
              <td>
                <button type="button" disabled={limit} onClick={() => press(i, 'pick')}>
                  <span>{i + 1}</span> <b>{display(model!.token(choice.id))}</b>
                </button>
              </td>
              <td>
                <span className="knob-share">
                  <i style={{ width: percent(choice.p) }} />
                </span>
                {probabilityLabel(choice.p)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="mini-piece-info">
        <span>
          {zh
            ? '␣ 表示空格。候选概率按保留的词块重新归一化。'
            : '␣ marks a space. Chances are renormalised over the eligible pieces.'}
        </span>
        {!!model && (
          <a
            href={`/${locale}/explainers/transformer/?ids=${context.join('.')}&layer=3&k=${topK}&temperature=${heat}`}
          >
            {zh ? '用相同的词块拆看三层计算' : 'Trace these pieces through all three layers'}
            <ArrowUpRight />
          </a>
        )}
      </div>
      {model && (
        <details className="mini-details">
          <summary>{zh ? '查看词块与编号' : 'Inspect the pieces and IDs'}</summary>
          <div className="mini-id-tape">
            {context.map((id, i) => (
              <div key={i}>
                <b>{display(model.token(id))}</b>
                <span>{id}</span>
              </div>
            ))}
          </div>
          <div>
            {zh
              ? `模型用最近 ${context.length} 个词块做预测。之前的 ${ids.length - context.length} 个词块已经移出窗口。`
              : `The model reads these ${context.length} pieces. ${ids.length - context.length} earlier pieces have moved outside its window.`}
          </div>
        </details>
      )}
    </div>
  );
}

export default withReadyControls(MiniNext);
