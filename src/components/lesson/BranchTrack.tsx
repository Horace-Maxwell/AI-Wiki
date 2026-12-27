import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import { PyLine } from './DrinkDays';
import '../../styles/lessons.css';

type Sign = '>' | '>=' | '<' | '==';
const X = (v: number) => 30 + v * 12.5;

/** One question, two paths: only the path that matches the answer runs. */
export function Branch({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [t, setT] = useState(28);
  const [line, setLine] = useState(25);
  const [sign, setSign] = useState<Sign>('>');
  useBoardState('branch', { t, line, sign }, (s) => {
    if (
      integer(s.t, 40) &&
      integer(s.line, 40) &&
      (s.sign === '>' || s.sign === '<' || s.sign === '>=' || s.sign === '==')
    ) {
      setT(s.t);
      setLine(s.line);
      setSign(s.sign);
    }
  });
  const yes = { '>': t > line, '>=': t >= line, '<': t < line, '==': t === line }[sign];
  const text = zh ? ['多放些冰', '正常放冰'] : ['Put out extra ice', 'Regular ice'];
  return (
    <div className="knob day-branch">
      <svg
        viewBox="0 -14 560 98"
        role="img"
        aria-label={
          zh
            ? `温度 ${t}，分界线 ${line}。深色的一段是答案为 True 的温度。`
            : `Temperature ${t}, dividing line ${line}. The dark part is where the answer is True.`
        }
      >
        <path d={`M${X(0)} 40H${X(40)}`} className="knob-range" />
        {sign === '==' ? (
          <path d={`M${X(line) - 4} 40H${X(line) + 4}`} className="knob-range is-true" />
        ) : (
          <path
            d={`M${X(line)} 40H${sign === '<' ? X(0) : X(40)}`}
            className="knob-range is-true"
          />
        )}
        <circle className="gate-sensor" data-result={yes} cx={X(t)} cy="40" r="12" />
        <circle
          className="threshold-end"
          data-includes={sign === '>=' || sign === '=='}
          cx={X(line)}
          cy="40"
          r="7"
        />
        <text className="gate-limit" x={X(line)} y="74" textAnchor="middle">
          {line}
        </text>
        <text x={X(t)} y="18" textAnchor="middle" className="knob-value">
          {t}
        </text>
      </svg>
      <div className="decision-gate">
        <div className="gate-test" data-test={yes}>
          <PyLine line={`if temperature ${sign} ${line}:`} />
          <span aria-live="polite">
            <Formula
              tex={String.raw`${t} ${sign === '==' ? '=' : sign === '>=' ? '\\ge' : sign} ${line}`}
            />{' '}
            → <b>{yes ? 'True' : 'False'}</b>
          </span>
        </div>
        <svg viewBox="0 0 600 38" preserveAspectRatio="none" aria-hidden>
          <path data-selected={yes} d="M300 0 Q300 16 282 16H171Q148 16 148 38" />
          <path data-selected={!yes} d="M300 0Q300 16 318 16H429Q452 16 452 38" />
        </svg>
        {[true, false].map((v, i) => (
          <div key={i} className="gate-option" data-selected={yes === v}>
            <small>{v ? 'if · True' : 'else · False'}</small>
            <PyLine line={`print("${text[i]}")`} />
            <span>{v === yes ? (zh ? '✓ 运行这一行' : '✓ Runs') : zh ? '跳过' : 'Skipped'}</span>
          </div>
        ))}
      </div>
      <div className="gate-equal">
        <button type="button" onClick={() => setT(line)}>
          {zh ? `试试刚好 ${line}°` : `Try exactly ${line}°`}
        </button>
        {t === line ? (
          <span>
            {sign === '>='
              ? zh
                ? '气温正好压在分界线上。≥ 包括这个点。'
                : 'The temperature is on the boundary. ≥ includes this point.'
              : sign === '=='
                ? zh
                  ? '两个数相同，== 成立。'
                  : 'Both numbers match. The equality test passes.'
                : zh
                  ? '两数相等，既不大于也不小于。'
                  : 'Equal numbers pass neither a strict greater-than nor a strict less-than test.'}
          </span>
        ) : null}
      </div>
      <Slider
        name={zh ? '温度 temperature' : 'temperature'}
        value={t}
        min={0}
        max={40}
        step={1}
        onChange={setT}
      />
      <Slider
        name={zh ? '分界线' : 'Dividing line'}
        value={line}
        min={0}
        max={40}
        step={1}
        onChange={setLine}
      />
      <Choice
        name={zh ? '问什么' : 'Which question'}
        options={[
          ['>', zh ? '> 大于' : '> bigger than'],
          ['>=', zh ? '>= 大于等于' : '>= at least'],
          ['<', zh ? '< 小于' : '< smaller than'],
          ['==', zh ? '== 相等' : '== equal to'],
        ]}
        value={sign}
        onChange={setSign}
      />
    </div>
  );
}

const M = (v: number) => 61 + v * 4.38;

/** The miss as a distance between two marks, whichever is bigger. */
export function Miss({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [guess, setGuess] = useState(30);
  const [sold, setSold] = useState(32);
  useBoardState('miss', { guess, sold }, (s) => {
    if (integer(s.guess, 100) && integer(s.sold, 100)) {
      setSold(s.sold);
      setGuess(s.guess);
    }
  });
  const gap = guess - sold;
  return (
    <div className="knob day-branch">
      <svg
        viewBox="0 0 560 120"
        role="img"
        aria-label={
          zh
            ? `猜 ${guess}，卖出 ${sold}，相差 ${Math.abs(gap)}`
            : `Guess ${guess}, sold ${sold}, ${Math.abs(gap)} apart`
        }
      >
        <path d={`M${M(0)} 60H${M(100)}`} className="knob-axis" />
        <path d={`M${M(guess)} 60H${M(sold)}`} className="knob-miss" />
        <path d={`M${M(guess)} 42V66`} className="knob-sum" />
        <path d={`M${M(sold)} 54V78`} className="knob-sum" />
        <text className="gate-guess" x={M(guess)} y="34" textAnchor="middle">
          guess {guess}
        </text>
        <text className="gate-actual" x={M(sold)} y="98" textAnchor="middle">
          sold {sold}
        </text>
      </svg>
      <p className="knob-score" aria-live="polite">
        <code>guess - sold</code> <Formula tex={String.raw`${guess}-${sold}=${gap}`} />
        <br />
        <code>abs(guess - sold)</code>{' '}
        <Formula tex={String.raw`\lvert ${gap}\rvert=${Math.abs(gap)}`} />
        {zh ? '，也就是橙色线的长度' : ', the length of the orange line'}
      </p>
      <div className="knob-pair">
        <Slider
          name={zh ? '猜的杯数 guess' : 'guess'}
          value={guess}
          min={0}
          max={100}
          step={1}
          onChange={setGuess}
        />
        <Slider
          name={zh ? '卖出的杯数 sold' : 'sold'}
          value={sold}
          min={0}
          max={100}
          step={1}
          onChange={setSold}
        />
      </div>
    </div>
  );
}

function BranchTrack({
  locale,
  mode = 'branch',
}: {
  locale: Locale;
  mode?: 'branch' | 'miss';
}) {
  return mode === 'miss' ? <Miss locale={locale} /> : <Branch locale={locale} />;
}

export default withReadyControls(BranchTrack);
