import { useState } from 'react';
import { pythonNumber } from '../../lib/lesson-code';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import '../../styles/lessons.css';

type Sign = '+' | '-' | '*' | '/';

/** What print( ) shows, with and without quotation marks. */
export default function PrintMachine({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [a, setA] = useState(3);
  const [b, setB] = useState(28);
  const [sign, setSign] = useState<Sign>('*');
  const [quoted, setQuoted] = useState(false);
  const sum = `${a} ${sign} ${b}`;
  const answer = pythonNumber(
    { '+': a + b, '-': a - b, '*': a * b, '/': a / b }[sign],
    sign === '/',
  );
  return (
    <div className="knob">
      <ol className="knob-belt">
        <li>
          <small>{zh ? '你写的代码' : 'The code you write'}</small>
          <code>
            print(<mark>{quoted ? `"${sum}"` : sum}</mark>)
          </code>
        </li>
        <li>
          <small>{zh ? '电脑怎么做' : 'What the computer does'}</small>
          <span>
            {quoted
              ? zh
                ? '有引号，是文字：不计算'
                : 'Quotation marks mean text: no calculation'
              : zh
                ? `没有引号，先算出 ${answer}`
                : `No quotation marks: work out ${answer}`}
          </span>
        </li>
        <li className="is-screen">
          <small>{zh ? '屏幕上' : 'On screen'}</small>
          <b aria-live="polite">{quoted ? sum : answer}</b>
        </li>
      </ol>
      {!quoted && sign === '-' && a < b && (
        <p>
          {zh
            ? `${answer} 表示比 0 小 ${b - a}，后面的课会讲。`
            : `${answer} means ${b - a} below zero. A later lesson explains it.`}
        </p>
      )}
      <Choice
        name={zh ? '有没有引号' : 'Quotation marks or not'}
        options={[
          [0, zh ? '没有引号' : 'No quotation marks'],
          [1, zh ? '加上引号' : 'With quotation marks'],
        ]}
        value={quoted ? 1 : 0}
        onChange={(v) => setQuoted(v === 1)}
      />
      <Choice
        name={zh ? '算什么' : 'Which calculation'}
        options={(
          [
            ['*', zh ? '乘 *' : 'Multiply *'],
            ['/', zh ? '除 /' : 'Divide /'],
            ['+', zh ? '加 +' : 'Add +'],
            ['-', zh ? '减 -' : 'Subtract -'],
          ] as const
        ).map((o) => o)}
        value={sign}
        onChange={setSign}
      />
      <div className="knob-pair">
        <Slider
          name={zh ? '第一个数' : 'First number'}
          value={a}
          min={1}
          max={12}
          step={1}
          onChange={setA}
        />
        <Slider
          name={zh ? '第二个数' : 'Second number'}
          value={b}
          min={1}
          max={40}
          step={1}
          onChange={setB}
        />
      </div>
    </div>
  );
}
