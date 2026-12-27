import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber as num } from './Formula';
import { pythonNumber } from '../../lib/lesson-code';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import { PyLine } from './DrinkDays';
import { ArrowRight, Terminal, Calculator, TextCursorInput } from 'lucide-react';
import '../../styles/lessons.css';

type Sign = '+' | '-' | '*' | '/';

/** What print( ) shows, with and without quotation marks. */
function PrintMachine({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [a, setA] = useState(3);
  const [b, setB] = useState(28);
  const [sign, setSign] = useState<Sign>('*');
  const [quoted, setQuoted] = useState(false);
  useBoardState('print', { a, b, sign, quoted }, (s) => {
    if (
      integer(s.a, 12, 1) &&
      integer(s.b, 40, 1) &&
      (s.sign === '*' || s.sign === '/' || s.sign === '+' || s.sign === '-') &&
      typeof s.quoted === 'boolean'
    ) {
      setA(s.a);
      setB(s.b);
      setSign(s.sign);
      setQuoted(s.quoted);
    }
  });
  const sum = `${a} ${sign} ${b}`;
  const answer = pythonNumber(
    { '+': a + b, '-': a - b, '*': a * b, '/': a / b }[sign],
    sign === '/',
  );
  const exact = sign !== '/' || Number.isInteger((a * 10000) / b);
  const arithmetic =
    sign === '/'
      ? String.raw`\dfrac{${a}}{${b}} ${exact ? '=' : '\\approx'} ${num(a / b, 4)}`
      : String.raw`${a} ${sign === '*' ? '\\times' : sign} ${b} = ${answer}`;
  return (
    <div className="knob day-print">
      <div className="py-conveyor" data-quoted={quoted}>
        <div className="print-source">
          <small>{zh ? '你写的代码' : 'The code you write'}</small>
          <PyLine line={`print(${quoted ? '"' + sum + '"' : sum})`} />
        </div>
        <ArrowRight aria-hidden />
        <div className="print-meaning">
          {quoted ? <TextCursorInput aria-hidden /> : <Calculator aria-hidden />}
          <small>
            {quoted
              ? zh
                ? '带引号，读作文字'
                : 'Quotes make this text'
              : zh
                ? '没有引号，先计算'
                : 'Do the arithmetic'}
          </small>
          <strong>{quoted ? `"${sum}"` : <Formula tex={arithmetic} />}</strong>
        </div>
        <ArrowRight aria-hidden />
        <div className="is-screen">
          <small>
            <Terminal aria-hidden />
            {zh ? '屏幕上' : 'On screen'}
          </small>
          <b key={quoted ? sum : answer} aria-live="polite">
            {quoted ? sum : answer}
          </b>
        </div>
      </div>
      {!exact && !quoted && (
        <p className="print-rounding">
          {zh
            ? '中间的分数保留原值，近似数保留四位小数。屏幕区是 Python 打印的较长小数。'
            : 'The fraction is exact. Its decimal here is rounded to four places. The screen shows Python’s longer decimal.'}
        </p>
      )}
      <div className="print-compare">
        {zh ? '只改引号，屏幕上会变成' : 'Switch the quotes and you would see'}{' '}
        <code>{quoted ? answer : sum}</code>
      </div>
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

export default withReadyControls(PrintMachine);
