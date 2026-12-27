import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { Calculator, Check, CircleAlert, RotateCcw } from 'lucide-react';
import { prepareSum } from '../../lib/assistant-examples';
import type { Locale } from '../../lib/types';
import Playback from './Playback';
import './conversation.css';

const initial = '32 43 62 74 91';
function ToolLoop({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [text, setText] = useState(initial);
  const [step, seek] = useState(0);
  const [revision, stop] = useState(0);
  const update = (s: string) => {
    setText(s);
    seek(0);
    stop((v) => v + 1);
  };
  const trace = prepareSum(text);
  const result = trace.kind === 'ok' ? trace : null;
  const errors = zh
    ? {
        empty: '请填至少一个数。',
        bad: '请用普通十进制数，最多六位小数。检查拼写后再试。',
        limit: '每个数的绝对值都不能超过一百万。',
        many: '每次最多 12 个数。',
      }
    : {
        empty: 'Enter at least one number.',
        bad: 'Use ordinary decimal numbers with up to six decimal places. Check the highlighted input.',
        limit: 'Each absolute value must be at most one million.',
        many: 'Enter at most 12 numbers.',
      };
  const normal = result?.numbers.every((n) => n >= 0 && Number.isInteger(n));
  const sequence = result?.numbers.join(zh ? '、' : ', ');
  const total = result?.running.at(-1);
  const request = zh
    ? normal
      ? '这几天一共卖了多少杯？'
      : '这组数的总和是多少？'
    : normal
      ? 'How many cups in total?'
      : 'What do these numbers add up to?';
  const answer = zh
    ? normal
      ? `一共卖了 ${total} 杯。`
      : `总和是 ${total}。`
    : normal
      ? `${total} ${total === 1 ? 'cup' : 'cups'} in total.`
      : `The sum is ${total}.`;
  const lines = result
    ? [`User: ${request} ${sequence}`, result.request, result.result, `Assistant: ${answer}`]
    : [];
  const next = zh
    ? ['模型写出请求', '程序执行加法', '模型写出回答']
    : ['Write a request', 'Run the sum', 'Write the answer'];
  const roles = zh ? ['用户', '模型', '程序', '模型'] : ['User', 'Model', 'Program', 'Model'];
  const moves = zh
    ? [
        '用户提供一组数。你能先估一下总和吗？',
        'CALL 只是文字。应用先检查工具名和每个数，再把请求交给 sum。',
        '程序逐项累加，把 RESULT 放进同一段对话。它负责计算，没有撰写最后的句子。',
        '模型读到程序返回的总和，再把它写进一句话里。核对 RESULT 和回答里的数字是否相同。',
      ]
    : [
        'The user supplies the numbers. Can you estimate the total before you run the tool?',
        'CALL is still text. The app checks the tool name and arguments before it runs the addition.',
        'The program adds each number and appends RESULT to this conversation. It stops there.',
        'The model reads the result and writes a sentence. Check its number against the RESULT line.',
      ];
  const names = roles.map((who, i) => `${who} · ${i === 0 ? request : next[i - 1]}`);
  return (
    <div className="knob conversation">
      <div className="tool-entry">
        <label>
          {zh ? '换几个数（用空格隔开）' : 'Other numbers (with spaces between)'}
          <input
            type="text"
            value={text}
            autoComplete="off"
            spellCheck={false}
            aria-invalid={!result}
            onChange={(e) => update(e.currentTarget.value)}
          />
        </label>
        <div className="pycell-bar">
          <button type="button" onClick={() => update('32 43 ? 74 91')}>
            {zh ? '试试缺失值' : 'Try a missing value'}
          </button>
          <button type="button" onClick={() => update(initial)}>
            {zh ? '恢复销量' : 'Restore sales'}
          </button>
        </div>
      </div>
      {trace.kind !== 'ok' && (
        <div className="tool-alert" role="alert">
          <CircleAlert />
          <span>
            <strong>{errors[trace.kind]}</strong>{' '}
            {zh ? '未发送请求，也没有丢弃任何数字。' : 'No request sent. No values discarded.'}
          </span>
        </div>
      )}
      <div className="tool-ribbon">
        <div className="tool-route">
          <div className="tool-station" data-active={step === 1 || step === 3}>
            <img alt="" width="88" height="88" src="/illustrations/guide.webp" />
            <div>
              <strong>{zh ? '模型' : 'The model'}</strong>
              <span>{zh ? '写出文字' : 'Writes text'}</span>
            </div>
          </div>
          <div className="tool-wires" aria-hidden>
            {[false, true].map((reverse, i) => (
              <div key={i} data-lit={step === i + 1} data-used={step > i}>
                {reverse ? 'RESULT' : 'CALL'}
                <svg viewBox="0 0 200 22" preserveAspectRatio="none">
                  <g transform={reverse ? 'translate(200 0) scale(-1 1)' : undefined}>
                    <path
                      d="M3 11H196 M185 3L196 11L185 19"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="3"
                      strokeLinecap="round"
                    />
                    {step === i + 1 && (
                      <path
                        className="tool-pulse"
                        pathLength="100"
                        d="M3 11H196"
                        fill="none"
                        strokeWidth="4"
                        stroke="white"
                        strokeDasharray="15 106"
                      />
                    )}
                  </g>
                </svg>
              </div>
            ))}
          </div>
          <div className="tool-station" data-active={step === 2}>
            <i>
              <Calculator />
            </i>
            <div>
              <strong>{zh ? '程序 sum' : 'Program sum'}</strong>
              <span>{zh ? '逐项相加' : 'Adds numbers'}</span>
            </div>
          </div>
        </div>
        {result && (
          <div
            className="tool-count"
            aria-label={zh ? '每次相加后的总数' : 'Running total after each addition'}
          >
            {result.numbers.map((v, i) => (
              <div
                data-visible={step >= 2}
                key={i}
                data-long={
                  Math.abs(v) > 99 || String(result.running[i]).length > 4 || !Number.isInteger(v)
                }
              >
                <span>{v === 0 ? '0' : v < 0 ? '− ' + Math.abs(v) : '+ ' + v}</span>
                <b key={step >= 2 ? 1 : 0} style={{ animationDelay: Math.min(i, 8) * 80 + 'ms' }}>
                  {step >= 2 ? result.running[i] : '?'}
                </b>
              </div>
            ))}
          </div>
        )}
      </div>
      {result && (
        <>
          <ol className="tool-lines" aria-label={zh ? '逐渐增长的提示词' : 'The growing prompt'}>
            {roles.map((role, i) => (
              <li key={i} data-visible={i <= step} data-current={i === step}>
                <b>
                  {i + 1}. {role}
                </b>
                <span>{i <= step ? lines[i] : '…'}</span>
                {i < step && <Check />}
              </li>
            ))}
          </ol>
          <div className="conv-reason" role="status">
            {moves[step]}
          </div>
          <Playback
            locale={locale}
            at={step}
            last={3}
            seek={seek}
            names={names}
            nextLabel={next[step]}
            delay={6100}
            revision={revision}
          />
        </>
      )}
      <div className="conv-foot">
        <span>
          {zh
            ? '这里用写好的模板模拟模型。程序按百万分之一为单位将数字转成整数再相加。输入负数或小数时，改成普通求和。'
            : 'The model’s lines use templates. The program adds real values as integer millionths. With fractions or negative numbers, we switch from cups to a plain sum.'}
        </span>
        <button type="button" onClick={() => update(initial)}>
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
    </div>
  );
}

export default withReadyControls(ToolLoop);
