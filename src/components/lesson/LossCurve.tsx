import { useState } from 'react';
import { lossLog } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import Playback from './Playback';
import { Plot } from './kit';

/** The real training record of the site's small model. */
export default function LossCurve({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [at, setAt] = useState(0);
  const loss = lossLog[at]!;
  const chance = Math.exp(-loss);
  const before = lossLog[Math.max(0, at - 1)]!;
  const ratio = Math.exp(lossLog[0]! - loss);
  return (
    <div className="knob recorded-loss">
      <div className="training-stats">
        <span>
          {zh ? '训练步数' : 'Training steps'}
          <b>{at * 1000}</b>
        </span>
        <span>
          {zh ? '留出集损失' : 'Held-out loss'}
          <b>{loss.toFixed(3)}</b>
        </span>
        <span>
          {zh ? '过去千步降幅' : 'Last 1,000 steps'}
          <b>{at ? '−' + (before - loss).toFixed(3) : '—'}</b>
        </span>
      </div>
      <Plot
        x={[0, 14]}
        y={[3, 8]}
        xTicks={[0, 2, 4, 6, 8, 10, 12, 14]}
        yTicks={[3, 4, 5, 6, 7, 8]}
        xLabel={zh ? '训练步数（千步）' : 'training steps (thousands)'}
        yLabel={zh ? '损失（没见过的文字）' : 'loss (text it has not seen)'}
        label={
          zh
            ? `${at * 1000} 步时损失 ${show(loss, 3)}`
            : `Loss ${show(loss, 3)} after ${at * 1000} steps`
        }
      >
        {(X, Y) => (
          <>
            <path
              d={`M${lossLog.map((v, i) => `${X(i)} ${Y(v)}`).join('L')}`}
              className="knob-guide"
            />
            {at > 0 && (
              <path
                className="knob-line"
                d={`M${lossLog
                  .slice(0, at + 1)
                  .map((v, i) => `${X(i)} ${Y(v)}`)
                  .join('L')}`}
              />
            )}
            <path stroke="#b9deff" strokeDasharray="4 4" d={`M${X(at)} ${Y(loss)}V${Y(3)}`} />
            <circle cx={X(at)} cy={Y(loss)} r="8" />
          </>
        )}
      </Plot>
      <Playback
        locale={locale}
        at={at}
        last={14}
        seek={setAt}
        delay={1100}
        nextLabel={zh ? '再看千步' : '+1,000 steps'}
        sliderLabel={zh ? '看第几千步' : 'Thousands of steps'}
      />
      <p className="knob-score">
        {zh ? '损失' : 'Loss'} <b>{show(loss, 3)}</b>
        <br />
        {zh
          ? '正确词元所获概率的几何平均值约为'
          : 'The geometric mean probability of the correct token is about'}{' '}
        exp(−{show(loss, 3)}) = <b>{show(chance, 5)}</b>
        {zh
          ? `，也就是约 ${Math.round(1 / chance)} 分之一。`
          : `, or 1 in ${Math.round(1 / chance)}.`}
      </p>
      <p className="knob-note">
        {zh
          ? `这是保存的训练记录。将各位置分给正确词元的概率相乘，再开相应次数的方根，结果是训练前的 ${ratio.toFixed(2)} 倍。某个具体词的概率可能高得多或低得多。`
          : `This replays a recorded run. Multiply the correct-token probabilities across positions, then take the root for that many positions. The result is ${ratio.toFixed(2)}× its starting value. Individual tokens can be much easier or harder to predict.`}
      </p>
      <a className="lesson-crosslink" href={`/${locale}/explainers/train-gpt/?step=train`}>
        {zh ? '用自己的短文训练另一个小模型' : 'Train a different tiny model on your own text'} →
      </a>
    </div>
  );
}
