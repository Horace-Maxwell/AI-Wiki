import { useMemo, useState } from 'react';
import { show } from '../../lib/lesson-math';
import { nextTokens } from '../../lib/mini-transformer';
import type { Locale } from '../../lib/types';
import { Choice, Slider, percent } from './kit';
import { useMini } from './useMini';

const STARTS = ['a neural network', 'the model learns to', 'this example'];

/** The site's own model choosing the next token. `controls` adds temperature and top-k. */
export default function MiniNext({
  locale,
  controls = false,
}: {
  locale: Locale;
  controls?: boolean;
}) {
  const zh = locale === 'zh';
  const { model, failed } = useMini();
  const [start, setStart] = useState(STARTS[0]!);
  const [text, setText] = useState(STARTS[0]!);
  const [heat, setHeat] = useState(1);
  const [topK, setTopK] = useState(controls ? 5 : 50);
  const choices = useMemo(() => {
    const ids = model?.encode(text).slice(-model.manifest.config.context);
    return model && ids?.length ? nextTokens(model.run(ids).logits, heat, topK) : [];
  }, [model, text, heat, topK]);
  if (failed)
    return (
      <p className="knob" role="alert">
        {zh
          ? '小模型没有下载成功。刷新页面再试。'
          : 'The small model did not download. Reload the page to try again.'}
      </p>
    );
  return (
    <div className="knob">
      <Choice
        name={zh ? '开头' : 'Opening'}
        options={STARTS.map((s) => [s, s] as const)}
        value={start}
        onChange={(s) => {
          setStart(s);
          setText(s);
        }}
      />
      <p className="knob-written" aria-live="polite">
        {text} …
      </p>
      {controls && (
        <>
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
            onChange={setTopK}
          />
        </>
      )}
      <table>
        <thead>
          <tr>
            <th>{zh ? '下一块文字' : 'Next piece of text'}</th>
            <th>{zh ? '把握' : 'Chance'}</th>
          </tr>
        </thead>
        <tbody>
          {choices.slice(0, 5).map((c) => (
            <tr key={c.id}>
              <td>
                <code>{model!.token(c.id).replace(/^ /, '␣')}</code>
              </td>
              <td>
                <span className="knob-share">
                  <i style={{ width: percent(c.p), background: 'var(--blue)' }} />
                </span>
                {show(c.p, 3)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="is-muted">
        {zh ? '只列出前 5 名。␣ 表示空格。' : 'Only the top 5 are listed. ␣ stands for a space.'}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={!choices.length || text.length > 400}
          onClick={() => {
            let left = Math.random() * choices.reduce((s, c) => s + c.p, 0);
            const pick = choices.find((c) => (left -= c.p) < 0) ?? choices[0]!;
            setText(text + model!.token(pick.id));
          }}
        >
          {model
            ? zh
              ? '抽下一块'
              : 'Draw the next piece'
            : zh
              ? '正在下载小模型'
              : 'Downloading the small model'}
        </button>
        <button type="button" onClick={() => setText(start)}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
