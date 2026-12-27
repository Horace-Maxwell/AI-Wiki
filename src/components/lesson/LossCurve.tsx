import { withReadyControls } from '../withReadyControls';
import { useEffect, useState } from 'react';
import { useLocaleCarry } from '../studio/useLocaleCarry';
import { lossLog } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import Playback from './Playback';
import { Choice, Plot } from './kit';
import SentenceScore from './SentenceScore';
import Formula from './Formula';
import { updatesAt } from '../../lib/score-tokens';

/** The real training record of the site's small model. */
function LossCurve({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [at, setAt] = useState(0);
  const [mode, select] = useState<'record' | 'score'>('record');
  useEffect(() => {
    const q = new URLSearchParams(location.search);
    if (q.get('view') === 'score') select('score');
    const n = q.get('reading');
    if (n !== null && /^\d{1,2}$/.test(n) && +n < lossLog.length) setAt(+n);
  }, []);
  useLocaleCarry(
    'loss-record',
    () => ({ mode, at }),
    (data) => {
      if (!data || typeof data !== 'object') return;
      const saved = data as Record<string, unknown>;
      if (saved.mode === 'score' || saved.mode === 'record') select(saved.mode);
      if (
        typeof saved.at === 'number' &&
        Number.isInteger(saved.at) &&
        saved.at >= 0 &&
        saved.at < lossLog.length
      )
        setAt(saved.at);
    },
  );
  const [visited, showScore] = useState(false);
  useEffect(() => {
    if (mode === 'score') showScore(true);
  }, [mode]);
  const update = updatesAt(at, lossLog.length);
  const loss = lossLog[at]!;
  const chance = Math.exp(-loss);
  const before = lossLog[Math.max(0, at - 1)]!;
  const ratio = Math.exp(lossLog[0]! - loss);
  return (
    <div className="knob recorded-loss">
      <Choice
        name={zh ? '查看内容' : 'View'}
        value={mode}
        onChange={select}
        options={[
          ['record', zh ? '训练记录' : 'Training record'],
          ['score', zh ? '给句子打分' : 'Score a sentence'],
        ]}
      />
      {mode === 'record' ? (
        <>
          <div className="training-stats">
            <span>
              {zh ? '训练步数' : 'Training steps'}
              <b>{update}</b>
            </span>
            <span>
              {zh ? '留出集损失' : 'Held-out loss'}
              <b>{loss.toFixed(3)}</b>
            </span>
            <span>
              {zh ? '与上次相比' : 'Loss change'}
              <b>{at ? '−' + (before - loss).toFixed(3) : '—'}</b>
            </span>
          </div>
          <Plot
            x={[0, 14]}
            y={[3, 8]}
            xTicks={[0, 2, 4, 6, 8, 10, 12, 14]}
            yTicks={[3, 4, 5, 6, 7, 8]}
            xLabel={zh ? '记录编号' : 'record index'}
            yLabel={zh ? '留出集损失' : 'held-out loss'}
            label={
              zh
                ? `${update} 步时损失 ${show(loss, 3)}`
                : `Loss ${show(loss, 3)} after ${update} steps`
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
            last={lossLog.length - 1}
            seek={setAt}
            delay={1100}
            nextLabel={zh ? '下一条' : 'Next reading'}
            sliderLabel={zh ? '选择训练记录' : 'Select a training record'}
          />
          <div className="lesson-math-read" aria-live="polite">
            <Formula tex={String.raw`\bar\ell=${loss.toFixed(3)}`} />
            <Formula tex={String.raw`e^{-${loss.toFixed(3)}}\approx${chance.toFixed(5)}`} />
            <Formula tex={String.raw`\mathrm{PPL}\approx${(1 / chance).toFixed(2)}`} />
          </div>
          <p className="knob-note">
            {zh
              ? `当前的几何平均概率约为 ${Math.round(1 / chance)} 分之一，是第一条记录的 ${ratio.toFixed(2)} 倍。拖动只会回看记录。切到「给句子打分」可以试用训练好的模型。`
              : `The geometric mean probability is about 1 in ${Math.round(1 / chance)}, or ${ratio.toFixed(2)}× the first reading. The slider replays saved numbers. Try “Score a sentence” to use the final model.`}
          </p>
          <details className="report-notes">
            <summary>{zh ? '这些数是怎样测出来的？' : 'How was the model evaluated?'}</summary>
            <p>
              {zh
                ? '脚本从 0 开始编号，每次先更新再记录。横轴是记录编号。首条是更新 1 次后，倒数第二条是更新 13,001 次后，最后一条在 14,000 次更新结束时单独测量。'
                : 'The training loop counts from zero and logs after the update. The horizontal axis counts readings. The first follows one update. The last two follow 13,001 and 14,000 updates.'}
            </p>
            <p>
              {zh
                ? '网络的权重更新没有使用留出的 50 篇文章。分词规则和重复句过滤用过全部 1,000 篇。用导出权重复测 2,560 个有重叠的窗口，平均损失为 3.84139，首选猜中 36,591 / 122,880。'
                : 'The network updates excluded 50 articles. Tokenization and duplicate filtering used all 1,000. A fresh check with the exported weights on 2,560 overlapping windows measured loss 3.84139. The top choice matched 36,591 of 122,880 targets.'}
            </p>
            <a className="score-report" href="/models/mini/evaluation.json" download>
              {zh ? '下载复测结果与环境（JSON）' : 'Download the check and environment (JSON)'}
            </a>
          </details>
          <a className="lesson-crosslink" href={`/${locale}/explainers/train-gpt/?step=train`}>
            {zh ? '用自己的短文训练另一个小模型' : 'Train a different tiny model on your own text'}{' '}
            →
          </a>
        </>
      ) : null}
      {(visited || mode === 'score') && (
        <div hidden={mode !== 'score'}>
          <SentenceScore locale={locale} active={mode === 'score'} />
        </div>
      )}
    </div>
  );
}

export default withReadyControls(LossCurve);
