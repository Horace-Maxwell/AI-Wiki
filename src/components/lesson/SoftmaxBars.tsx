import { withReadyControls } from '../withReadyControls';
import Formula, { texNumber as num, texProbability } from './Formula';
import { useState } from 'react';
import { Dices, RotateCcw } from 'lucide-react';
import { softmax } from '../../lib/lesson-nets';
import { probabilityLabel as present, topShares } from '../../lib/sampling-strip';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Slider, percent } from './kit';
import ChanceStrip from './ChanceStrip';

const start = [2, 1, 0];
/** Keep the pre-filter shares in view while a fixed sample tests the new distribution. */
function SoftmaxBars({
  locale,
  names,
  temperature = false,
}: {
  locale: Locale;
  names?: string[];
  temperature?: boolean;
}) {
  const zh = locale === 'zh';
  const [scores, setScores] = useState(start);
  const [heat, setHeat] = useState(1);
  const [k, keep] = useState(3);
  const [offset, shift] = useState(0);
  const [draw, setDraw] = useState(0.72);
  const [actual, choose] = useState(0);
  const label = names ?? (zh ? ['柠檬水', '可乐', '冰茶'] : ['Lemonade', 'Cola', 'Tea']);
  const raw = scores.map((v) => v + offset);
  const shares = softmax(raw, heat);
  const final = topShares(shares, k);
  const weights = raw.map((v) => Math.exp(v / heat));
  const sum = weights.reduce((a, b) => a + b, 0);
  const raised = temperature
    ? zh
      ? 'exp(得分 ÷ 温度)'
      : 'exp(score ÷ temperature)'
    : zh
      ? 'exp(得分)'
      : 'exp(score)';
  const loss = -Math.log(shares[actual]!);
  function reset() {
    setScores(start);
    setHeat(1);
    keep(3);
    shift(0);
    setDraw(0.72);
    choose(0);
  }
  return (
    <div className="knob share-view">
      <div className="chance-lead">
        <ChanceStrip
          weights={final}
          names={label}
          draw={draw}
          locale={locale}
          change={setDraw}
          caption={
            temperature
              ? zh
                ? '筛选后，指针选中'
                : 'After top-k, the pointer selects'
              : zh
                ? '左右拖动，指针选中'
                : 'Drag along the bar to pick a drink'
          }
        />
        <div className="chance-controls">
          <button className="is-main" type="button" onClick={() => setDraw(Math.random())}>
            <Dices />
            {zh ? '随机抽一次' : 'Random draw'}
          </button>
          <button type="button" onClick={reset}>
            <RotateCcw />
            {zh ? '重新开始' : 'Start over'}
          </button>
        </div>
      </div>
      {temperature ? (
        <div className="sample-settings">
          <Slider
            name={zh ? '温度' : 'Temperature'}
            value={heat}
            min={0.2}
            max={3}
            step={0.1}
            onChange={setHeat}
          />
          <Choice
            name={zh ? '保留前几项' : 'Number to keep'}
            options={[1, 2, 3].map((v) => [v, `Top ${v}`])}
            value={k}
            onChange={keep}
          />
        </div>
      ) : null}
      <div className="sample-explain">
        {temperature
          ? zh
            ? '保持指针不动，调低温度。先看下表的概率如何变化，再选 Top 2，把最小的一份去掉。上图会按比例重新分配剩下的份额。同分时靠前的选项优先。'
            : 'Leave the pointer in place. Lower the temperature and watch the shares below. Top 2 drops the smallest share and rescales the other two to fill the bar above. Ties go to the earlier row.'
          : zh
            ? '每个权重除以总和，就得到它在上面那条带子里占的份额。试着给所有得分都加 10。哪一项会变宽？'
            : 'Divide each weight by the total to get its share of the bar. Now add 10 to every score. Which slice gets wider?'}
      </div>
      <table className="compact-cards">
        <thead>
          <tr>
            <th>{zh ? '选项' : 'Option'}</th>
            <th>{zh ? '得分' : 'Score'}</th>
            <th>{raised}</th>
            <th>{temperature ? (zh ? '筛选前' : 'Before top-k') : zh ? '占比' : 'Share'}</th>
          </tr>
        </thead>
        <tbody>
          {label.map((name, i) => (
            <tr key={name} data-swatch={i}>
              <td>
                <span className="draw-key" /> {name}
              </td>
              <td data-key={zh ? '得分' : 'Score'}>{show(raw[i]!)}</td>
              <td data-key={raised}>{present(weights[i]!)}</td>
              <td data-key={temperature ? (zh ? '筛选前' : 'Before top-k') : zh ? '占比' : 'Share'}>
                <span className="knob-share">
                  <i style={{ width: percent(shares[i]!) }} />
                </span>
                <b>{present(shares[i]!)}</b>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="sample-total">
        <span>
          {zh ? '权重总和' : 'Total weight'} ≈ <b>{present(sum)}</b>
        </span>
        {temperature ? (
          <span>{zh ? '筛选前概率之和 = 1' : 'Shares before filtering sum to 1'}</span>
        ) : (
          <button type="button" aria-pressed={!!offset} onClick={() => shift(offset ? 0 : 10)}>
            {offset
              ? zh
                ? '减去刚才加的 10'
                : 'Undo +10 on all scores'
              : zh
                ? '所有得分 +10'
                : 'Add 10 to every score'}
          </button>
        )}
      </div>
      <div className="lesson-math-read">
        <Formula
          tex={
            temperature
              ? String.raw`\displaystyle p_i=\frac{e^{z_i/T}}{\sum_j e^{z_j/T}}`
              : String.raw`\displaystyle p_i=\frac{e^{z_i}}{\sum_j e^{z_j}}`
          }
        />
        {temperature ? (
          <>
            <Formula tex={String.raw`T=${num(heat, 2)},\quad k=${k}`} />
            <Formula
              tex={String.raw`q\approx[${final.map((x) => texProbability(x)).join(', ')}]`}
            />
          </>
        ) : (
          <Formula
            tex={String.raw`\displaystyle p_{${actual + 1}}=\frac{e^{${num(raw[actual]!, 2)}}}{Z}\approx ${num(shares[actual]!, 5)}`}
          />
        )}
      </div>
      <div className="score-sliders">
        {label.map((name, i) => (
          <Slider
            key={name}
            name={`${name}${zh ? '的得分' : ' score'}`}
            value={raw[i]!}
            min={-3 + offset}
            max={5 + offset}
            step={0.5}
            onChange={(v) => setScores(scores.map((s, j) => (i === j ? v - offset : s)))}
          />
        ))}
      </div>
      {!temperature && (
        <div className="purchase">
          <span>{zh ? '顾客实际买了哪杯？' : 'Which drink did they buy?'}</span>
          <Choice
            name={zh ? '顾客购买' : 'Actual purchase'}
            options={label.map((v, i) => [i, v])}
            value={actual}
            onChange={choose}
          />
          <span aria-live="polite">
            {zh ? '损失' : 'Loss'} −ln p({label[actual]}) ≈ <b>{present(loss)}</b>
          </span>
        </div>
      )}
    </div>
  );
}

export default withReadyControls(SoftmaxBars);
