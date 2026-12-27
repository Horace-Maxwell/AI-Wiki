import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { ArrowDownToLine, Check, Minus, RotateCcw, SendHorizontal } from 'lucide-react';
import { conversationWindow } from '../../lib/assistant-examples';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import Playback from './Playback';
import './conversation.css';

function PromptGrow({ locale, limit = false }: { locale: Locale; limit?: boolean }) {
  const zh = locale === 'zh';
  const max = zh ? 60 : 40;
  const [at, seek] = useState(limit ? 3 : 0);
  const [room, setRoom] = useState(max);
  const [revision, stop] = useState(0);
  const { turns, available, cut, used, full, priceFits, cupsFit, price, cups } = conversationWindow(
    locale,
    at + 1,
    room,
  );
  const current = available.length - 1;
  const latest = available[current]!;
  const start = limit ? 3 : 0;
  const unit = zh ? '个字' : 'words';
  const missing = zh
    ? [!price && '价格', !cups && '杯数'].filter(Boolean).join('和')
    : [!price && 'price', !cups && 'number of cups'].filter(Boolean).join(' and ');
  const reason =
    at < 3
      ? zh
        ? '再发一条消息。看上一轮的提问和回复怎样占掉窗口里的空间。'
        : 'Send another message. Watch the previous question and reply take up room in the window.'
      : price && cups
        ? zh
          ? '每杯 6 元，卖了 84 杯。销售额是 6 × 84 = 504 元。要算利润，还缺成本。'
          : 'Both numbers fit. At $6 each, 84 cups bring in $504 in sales. To calculate profit, we still need the costs.'
        : zh
          ? `缺少${missing}，没法算销售额。请对方补充${missing}。`
          : `We need the ${missing} to calculate sales. Ask the user for the missing information.`;
  const jump = (value: number, t = 3) => {
    setRoom(value);
    seek(t);
    stop((v) => v + 1);
  };
  const note = zh
    ? '这里按字计数，标点和数字各占一格。英文版按单词数。两版都略去角色名和回复预留空间。真实模型按词元计数。'
    : 'Each space-separated word counts once. We ignore role labels and any room reserved for the answer. Real models count tokens.';
  const status = zh
    ? ['已移出', '还没发送', '本次读到']
    : ['Dropped', 'Not yet sent', 'In context'];
  return (
    <div className="knob conversation">
      <div className="conv-prompt">
        <span>
          <SendHorizontal />
          {zh ? '你刚发出的' : 'What you just sent'}
        </span>
        <b>{latest.text}</b>
        <strong>
          {latest.size} {unit}
        </strong>
      </div>
      <div className="tape-chart">
        <div className="tape-key">
          <strong>{zh ? '模型这次读到的' : 'What the model reads this time'}</strong>
          <span>
            {used}
            {limit ? ' / ' + room : ''} {unit}
          </span>
        </div>
        <div className="tape-track" aria-hidden>
          {turns.map(({ size, who }, i) => (
            <i
              key={i}
              data-speaker={who}
              data-current={i === current}
              data-counted={i >= cut && i <= current}
              style={{
                width: (i >= cut && i <= current ? (100 * size) / (limit ? room : full) : 0) + '%',
              }}
            >
              {i >= cut && i <= current ? i + 1 : ''}
            </i>
          ))}
        </div>
        <ol className="tape-log">
          {turns.map(({ who, text, size }, i) => {
            const dropped = i < cut;
            const future = i > current;
            const state = dropped ? 0 : future ? 1 : 2;
            return (
              <li
                key={i}
                className="tape-row"
                data-current={i === current}
                data-status={state}
                data-speaker={who}
              >
                <i>{i + 1}</i>
                <b>{zh ? (who === 'User' ? '用户' : '助手') : who}</b>
                <span>
                  <span className="tape-mobile-role">
                    {zh ? (who === 'User' ? '用户' : '助手') : who} ·{' '}
                  </span>
                  {future ? '…' : text}
                </span>
                {!future && <small>{size}</small>}
                <span className="tape-state" aria-label={status[state]} title={status[state]}>
                  {future ? '' : dropped ? <Minus /> : <Check />}
                  <span>{status[state]}</span>
                </span>
              </li>
            );
          })}
          <li className="tape-next">
            {zh ? '助手' : 'Assistant'}
            <i /> <span>{zh ? '在这里接着写' : 'Continue here'}</span>
          </li>
        </ol>
      </div>
      {limit && (
        <>
          <Slider
            name={zh ? '上下文窗口（能读多少字）' : 'Context window (how many words fit)'}
            value={room}
            min={zh ? 10 : 5}
            max={max}
            step={1}
            onChange={(n) => jump(n, at)}
          />
          <div className="pycell-bar tape-cuts">
            <button
              type="button"
              aria-pressed={at === 3 && room === priceFits}
              onClick={() => jump(priceFits)}
            >
              {zh ? '刚好留下价格' : 'Just fits the price'} · {priceFits}
            </button>
            <button
              type="button"
              aria-pressed={at === 3 && room === priceFits - 1}
              onClick={() => jump(priceFits - 1)}
            >
              {zh ? '少一格' : 'One less'} · {priceFits - 1}
            </button>
            <button
              type="button"
              aria-pressed={at === 3 && room === cupsFit - 1}
              onClick={() => jump(cupsFit - 1)}
            >
              {zh ? '连杯数也放不下' : 'Lose both numbers'} · {cupsFit - 1}
            </button>
          </div>
        </>
      )}
      <div className="conv-reason" role="status">
        <b>
          {cut
            ? zh
              ? `移出最前面的 ${cut} 句。`
              : `${cut} ${cut === 1 ? 'line omitted' : 'lines omitted'}. `
            : zh
              ? '全部放得下。'
              : 'Everything fits. '}
        </b>
        {reason}
        {limit && at === 3 && (
          <div className="tape-boundary">
            <ArrowDownToLine />
            <span>
              {zh ? '从价格那句到最后一问，共' : 'From the price to the final question ·'}{' '}
              {turns
                .slice(2)
                .map((t) => t.size)
                .join(' + ')}{' '}
              = {priceFits} {unit}
            </span>
          </div>
        )}
      </div>
      <Playback
        locale={locale}
        at={at}
        seek={seek}
        last={3}
        delay={5900}
        revision={revision}
        nextLabel={zh ? '再发一条' : 'Send another message'}
        names={turns.filter((t) => t.who === 'User').map((t) => t.text)}
      />
      <div className="conv-foot">
        <span>
          {note}{' '}
          {limit
            ? zh
              ? '这里从最早的消息开始整条移除。有些应用会先将旧消息压缩成摘要。'
              : 'Here we drop whole messages, oldest first. Some apps summarize older turns.'
            : zh
              ? '这段对话由课程编写。'
              : 'This conversation was written for the lesson.'}
        </span>
        <button type="button" onClick={() => jump(max, start)}>
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
    </div>
  );
}

export default withReadyControls(PromptGrow);
