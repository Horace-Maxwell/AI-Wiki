import { withReadyControls } from '../withReadyControls';
import Formula, { texNumber as num } from './Formula';
import { useState } from 'react';
import { sigmoid } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Slider, percent } from './kit';
import { GraphPaper, PlotHandle } from './GraphPaper';
import { useMotionValue } from './useMotionValue';
import './chance.css';

function SigmoidPlot({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [score, setScore] = useState(0);
  const [came, setCame] = useState(1);
  const x = useMotionValue(score, 220);
  const chance = sigmoid(x);
  const given = came ? chance : 1 - chance;
  const loss = -Math.log(given);
  const slope = chance - came;
  const answer =
    score === 0
      ? zh
        ? '各一半。换个结果，损失会变吗？'
        : 'Even odds. Does switching the outcome change the loss?'
      : score > 0 === (came === 1)
        ? zh
          ? '模型更看好真实结果。把得分再推远一点，看看损失还能降多少。'
          : 'The model favours what happened. Push the score farther from zero. How much loss can you shave off?'
        : zh
          ? '模型更看好另一种结果。把得分拉回 0，看看损失会减少多少。'
          : 'The model favours the other outcome. Slide the score back to 0 and watch how much the loss falls.';
  return (
    <div className="knob math-view binary-view">
      <div className="math-split">
        <div className="math-plane">
          <GraphPaper
            x={[-6, 6]}
            y={[0, 1]}
            horizontal={zh ? '得分' : 'Score'}
            vertical={zh ? '会再来的概率' : 'Chance of coming back'}
            ticks={[
              [-6, -4, -2, 0, 2, 4, 6],
              [0, 0.25, 0.5, 0.75, 1],
            ]}
            label={
              zh
                ? `得分 ${show(x)}，会再来的概率 ${show(chance, 3)}`
                : `Score ${show(x)}, chance of returning ${show(chance, 3)}`
            }
            onInput={setScore}
            resolution={0.1}
            f={sigmoid}
          >
            {({ X, Y }) => (
              <>
                <path className="paper-run" d={`M${X(-6)} ${Y(chance)}H${X(x)}`} />
                <path className="paper-rise" d={`M${X(x)} ${Y(0)}V${Y(chance)}`} />
                <PlotHandle cx={X(x)} cy={Y(chance)} selected />
              </>
            )}
          </GraphPaper>
          <Slider
            name={zh ? '得分' : 'Score'}
            value={score}
            min={-6}
            max={6}
            step={0.1}
            onChange={setScore}
          />
        </div>
        <div className="math-inspect">
          <div className="binary-odds">
            <span>
              {zh ? '会再来' : 'Returns'} <b>{show(chance, 3)}</b>
            </span>
            <span>
              {zh ? '不再来' : 'Stays away'} <b>{show(1 - chance, 3)}</b>
            </span>
            <div className="odds-bar" aria-hidden>
              <i style={{ width: percent(chance) }} />
            </div>
            <div className="odds-formula lesson-math-read">
              <Formula
                tex={String.raw`\displaystyle p=\sigma(${num(x, 2)})=\frac{1}{1+e^{${num(-x, 2)}}}`}
              />
            </div>
          </div>
          <Choice
            name={zh ? '后来怎样' : 'What happened'}
            options={[
              [1, zh ? '后来来了' : 'They came back'],
              [0, zh ? '后来没来' : 'They did not'],
            ]}
            value={came}
            onChange={setCame}
          />
          <div className="odds-feedback">
            <span>
              {zh ? '给真实结果的概率' : 'Chance of what happened'} <b>{show(given, 3)}</b>
            </span>
            <span>
              {zh ? '损失' : 'Loss'}{' '}
              <Formula tex={came ? String.raw`=-\ln p\approx` : String.raw`=-\ln(1-p)\approx`} />{' '}
              <b>{show(loss, 3)}</b>
            </span>
            <div className="odds-bar" aria-hidden>
              <i style={{ width: percent(loss / -Math.log(sigmoid(-6))) }} />
            </div>
            <span>
              {zh ? '本图的最大损失约为 6.002。' : 'This scale tops out at a loss of about 6.002.'}
            </span>
          </div>
        </div>
      </div>
      <div className="binary-test">
        <span>{answer}</span>
        <button type="button" onClick={() => setScore(score === 0 ? 2 : -score)}>
          {score === 0
            ? zh
              ? '试试 2'
              : 'Try 2'
            : zh
              ? `改成 ${show(-score, 1)}`
              : `Try ${show(-score, 1)}`}
        </button>
        <button type="button" onClick={() => setScore(0)}>
          {zh ? '回到 0' : 'Return to 0'}
        </button>
      </div>
      <details className="odds-gradient">
        <summary>
          {zh
            ? '沿着损失往下走，得分该怎么变？'
            : 'Which way should the score move to reduce the loss?'}
        </summary>
        <p>
          {zh
            ? '用 z 表示得分，p 是回来的概率。来了记 y = 1，没来记 y = 0。'
            : 'Let z be the score and p the chance of returning. A return means y = 1 and an absence means y = 0.'}
        </p>
        <div className="lesson-math-read">
          <Formula tex={String.raw`\dfrac{dp}{dz}=p(1-p)`} />
          <Formula
            tex={
              came
                ? String.raw`\dfrac{dL}{dz}=-\dfrac{p(1-p)}p=p-1`
                : String.raw`\dfrac{dL}{dz}=\dfrac{p(1-p)}{1-p}=p`
            }
          />
        </div>
        <p>
          <Formula tex={String.raw`p-y\approx ${num(chance, 3)}-${came}=${num(slope, 3)}`} />.{' '}
          {came
            ? zh
              ? '斜率为负，增大得分可以降低这一个样本的损失。'
              : 'A negative slope means a higher score reduces the loss on this one example.'
            : zh
              ? '斜率为正，减小得分能降低这一个样本的损失。'
              : 'A positive slope means a lower score reduces the loss on this one example.'}
        </p>
      </details>
    </div>
  );
}

export default withReadyControls(SigmoidPlot);
