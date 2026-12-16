import { useState } from 'react';
import { fitTurns } from '../../lib/lesson-code';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import '../../styles/lessons.css';

const chat = {
  en: [
    ['User', 'My stand sells cold tea.'],
    ['Assistant', 'Nice! How can I help?'],
    ['User', 'A cup costs 6 dollars.'],
    ['Assistant', 'Good to know.'],
    ['User', 'I sold 84 cups today.'],
    ['Assistant', 'That is a busy day.'],
    ['User', 'How much did I earn?'],
  ],
  zh: [
    ['User', '我的小摊卖冷饮。'],
    ['Assistant', '不错！要我帮什么？'],
    ['User', '一杯卖6元。'],
    ['Assistant', '好的，知道了。'],
    ['User', '今天卖了84杯。'],
    ['Assistant', '今天生意很好。'],
    ['User', '我一共收了多少钱？'],
  ],
} as const;

/** The whole conversation is sent again with every message; a small window cuts off the start. */
export default function PromptGrow({ locale, limit = false }: { locale: Locale; limit?: boolean }) {
  const zh = locale === 'zh';
  const turns = chat[locale].map(([who, text]) => ({
    who,
    text,
    size: zh ? [...text].length : text.split(' ').length,
  }));
  const [sent, setSent] = useState(limit ? 4 : 1);
  const [room, setRoom] = useState(zh ? 60 : 40);
  const now = turns.slice(0, sent * 2 - 1);
  const keep = fitTurns(
    now.map((t) => t.size),
    limit ? room : Infinity,
  );
  const kept = now.slice(keep);
  const size = kept.reduce((s, t) => s + t.size, 0);
  const unit = zh ? '个字' : 'words';
  const price = kept.some((t) => t.text.includes('6'));
  const cups = kept.some((t) => t.text.includes('84'));
  return (
    <div className="knob">
      <div className="knob-pair">
        <div>
          <p>
            <b>{zh ? '你刚发出的' : 'What you just sent'}</b>
          </p>
          <div className="knob-chat">
            <p className="is-user">{now.at(-1)!.text}</p>
          </div>
        </div>
        <div>
          <p>
            <b>{zh ? '模型这次读到的' : 'What the model reads this time'}</b>
          </p>
          <ol className="knob-prompt" aria-live="polite">
            {now.map((t, i) => (
              <li key={i} className={i < keep ? 'is-cut' : i === now.length - 1 ? 'is-on' : ''}>
                {t.who}: {t.text}
              </li>
            ))}
            <li>Assistant:</li>
          </ol>
        </div>
      </div>
      <p className="knob-score">
        {zh ? `这次一共要读 ${size} ${unit}。` : `The model reads ${size} ${unit} this time.`}{' '}
        {limit &&
          (keep
            ? zh
              ? `最前面 ${keep} 句放不下，被删掉了。`
              : `The first ${keep} ${keep === 1 ? 'line does' : 'lines do'} not fit and ${keep === 1 ? 'is' : 'are'} left out.`
            : zh
              ? '全都放得下。'
              : 'Everything fits.')}
        {limit && sent === 4 && (
          <>
            <br />
            {price && cups
              ? zh
                ? '6 元和 84 杯都在，所以能算出 6 × 84 = 504 元。'
                : 'Both 6 dollars and 84 cups are there, so 6 × 84 = 504 dollars can be worked out.'
              : zh
                ? `${[!price && '价格', !cups && '杯数'].filter(Boolean).join('和')}不在里面了。模型看不到${price || cups ? '它' : '它们'}，只能说不知道，或者乱猜。`
                : `The ${[!price && 'price', !cups && 'number of cups'].filter(Boolean).join(' and the ')} ${price || cups ? 'is' : 'are'} missing. The model cannot see ${price || cups ? 'it' : 'them'}, so it can only say so or guess.`}
          </>
        )}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={sent === 4}
          onClick={() => setSent(sent + 1)}
        >
          {zh ? '再发一条' : 'Send another message'}
        </button>
        <button type="button" disabled={sent === 1} onClick={() => setSent(1)}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      {limit && (
        <Slider
          name={zh ? '上下文窗口（能读多少字）' : 'Context window (how many words fit)'}
          value={room}
          min={zh ? 10 : 5}
          max={zh ? 60 : 40}
          step={1}
          onChange={setRoom}
        />
      )}
      <p className="is-muted">
        {zh
          ? '为了好数，这里数的是字；真正的模型数的是词元。冒号前的名字不算，标点和数字也各算一个字。对话是为这一课写的。'
          : 'This counts words to keep it easy; real models count tokens. The names before the colons are not counted. The chat was written for this lesson.'}
        {limit &&
          (zh
            ? '有的应用会先把旧内容缩写，而不是直接删掉。'
            : ' Some apps shorten old messages instead of dropping them.')}
      </p>
    </div>
  );
}
