import { useState } from 'react';
import { sigmoid } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, Slider, curvePath } from './kit';

/** A score becomes a chance; the chance given to what happened becomes a loss. */
export default function SigmoidPlot({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [score, setScore] = useState(0);
  const [came, setCame] = useState(1);
  const chance = sigmoid(score);
  const given = came ? chance : 1 - chance;
  return (
    <div className="knob">
      <Plot
        x={[-6, 6]}
        y={[0, 1]}
        xTicks={[-6, -4, -2, 0, 2, 4, 6]}
        yTicks={[0, 0.5, 1]}
        xLabel={zh ? '得分' : 'score'}
        yLabel={zh ? '会再来的把握' : 'chance of coming back'}
        label={
          zh
            ? `得分 ${show(score)}，把握 ${show(chance, 3)}`
            : `Score ${show(score)}, chance ${show(chance, 3)}`
        }
      >
        {(X, Y) => (
          <>
            <path d={curvePath(sigmoid, [-6, 6], [0, 1], X, Y)} className="knob-line" />
            <path d={`M${X(score)} ${Y(0)}V${Y(chance)}H${X(-6)}`} className="knob-guide" />
            <circle cx={X(score)} cy={Y(chance)} r="8" />
          </>
        )}
      </Plot>
      <Slider
        name={zh ? '得分' : 'Score'}
        value={score}
        min={-6}
        max={6}
        step={0.1}
        onChange={setScore}
      />
      <p className="knob-score">
        {zh ? '会再来的把握' : 'Chance of coming back'} <b>{show(chance, 3)}</b>
      </p>
      <Choice
        name={zh ? '后来怎样' : 'What happened'}
        options={[
          [1, zh ? '后来：来了' : 'They came back'],
          [0, zh ? '后来：没来' : 'They did not'],
        ]}
        value={came}
        onChange={setCame}
      />
      <p className="knob-score">
        {zh ? '给真实结果的把握' : 'Chance given to what happened'} {show(given, 3)}
        {zh ? '，损失 ' : ', loss '}−log({show(given, 3)}) = <b>{show(-Math.log(given), 3)}</b>
      </p>
    </div>
  );
}
