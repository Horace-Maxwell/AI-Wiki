import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { RotateCcw } from 'lucide-react';
import { hingePlot, hingeRow, tent } from '../../lib/net-experiments';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import { GraphPaper, PlotHandle } from './GraphPaper';
import './hinges.css';

function BendBuilder({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [bend, rule] = useState(1);
  const [pieces, set] = useState(tent);
  const [x, select] = useState(3);
  const row = hingeRow(pieces, x, !!bend);
  const chart = hingePlot(pieces, !!bend);
  const names = zh ? ['第一块', '第二块', '第三块'] : ['Piece 1', 'Piece 2', 'Piece 3'];
  const label = zh
    ? `x = ${show(x)}，三项相加得到 ${show(row.sum)}。`
    : `At x = ${show(x)} the three pieces add up to ${show(row.sum)}.`;
  const equation =
    pieces
      .filter((p) => p.height)
      .map((p, i) => {
        const sign = p.height < 0 ? '-' : i ? '+' : '';
        return String.raw`${sign}${Math.abs(p.height) === 1 ? '' : Math.abs(p.height)}${bend ? String.raw`\operatorname{ReLU}` : ''}(x-${p.from})`;
      })
      .join(' ') || '0';
  return (
    <div className="knob math-view hinge-view">
      <div className="hinge-head">
        <Choice
          name="ReLU"
          options={[
            [1, zh ? '用 ReLU' : 'With ReLU'],
            [0, zh ? '不用 ReLU' : 'Without ReLU'],
          ]}
          value={bend}
          onChange={rule}
        />
        <button
          type="button"
          onClick={() => {
            set(tent);
            select(3);
            rule(1);
          }}
        >
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <div className="math-split">
        <div className="math-plane">
          <GraphPaper
            x={[0, 6]}
            y={chart.y}
            ticks={[[0, 1, 2, 3, 4, 5, 6], chart.ticks]}
            label={label}
            horizontal={zh ? '输入 x' : 'Input x'}
            vertical={zh ? '输出' : 'Output'}
            onInput={select}
            resolution={0.1}
          >
            {({ X, Y }) => (
              <>
                {pieces.map(
                  (p, i) =>
                    p.height !== 0 && (
                      <polyline
                        className="hinge-guide"
                        data-piece={i}
                        key={i}
                        points={chart.points
                          .map((a) => `${X(a.x)},${Y(a.cells[i]!.value)}`)
                          .join(' ')}
                      />
                    ),
                )}
                <polyline
                  className="paper-curve"
                  points={chart.points.map((a) => `${X(a.x)},${Y(a.sum)}`).join(' ')}
                />
                <path d={`M${X(x)} ${Y(chart.y[0])}V${Y(chart.y[1])}`} className="hinge-cursor" />
                {row.cells.map(
                  (v, i) =>
                    pieces[i]!.height !== 0 && (
                      <circle
                        className="hinge-tick"
                        data-piece={i}
                        key={i}
                        cx={X(x)}
                        cy={Y(v.value)}
                        r={4.4}
                      />
                    ),
                )}
                <PlotHandle cx={X(x)} cy={Y(row.sum)} selected />
              </>
            )}
          </GraphPaper>
          <Slider
            name={zh ? '输入 x' : 'Input x'}
            value={x}
            min={0}
            max={6}
            step={0.1}
            onChange={select}
          />
        </div>
        <div className="math-inspect">
          <div className="hinge-eval" aria-live="polite">
            {pieces.map((p, i) => {
              const n = row.cells[i]!;
              return (
                <div key={i} data-piece={i}>
                  <span>
                    {names[i]} · {show(x)} − {show(p.from)} = {show(n.input)}
                  </span>
                  <b>
                    {show(p.height)} × {bend ? 'ReLU' : ''}({show(n.input)}) ={' '}
                    <strong>{show(n.value)}</strong>
                  </b>
                  <small>
                    {p.height === 0
                      ? zh
                        ? '权重为 0，这一项没有贡献。'
                        : 'Zero weight. This term contributes nothing.'
                      : !n.active && n.input < 0
                        ? zh
                          ? '这次 ReLU 把负数截成了 0。'
                          : 'ReLU clipped the negative input to zero.'
                        : bend
                          ? `ReLU(${show(n.input)}) = ${show(n.after)}`
                          : zh
                            ? '保留输入原值。'
                            : 'Pass the input straight through.'}
                  </small>
                </div>
              );
            })}
            <div className="hinge-sum">
              {row.cells
                .map(
                  (n, i) =>
                    `${i ? (n.value < 0 ? '−' : '+') + ' ' : n.value < 0 ? '−' : ''}${show(Math.abs(n.value))}`,
                )
                .join(' ')}{' '}
              = <strong>{show(row.sum)}</strong>
            </div>
          </div>
        </div>
      </div>
      <div className="hinge-knobs">
        {pieces.map((p, i) => (
          <fieldset data-piece={i} key={i}>
            <legend>{names[i]}</legend>
            <Slider
              name={zh ? '陡度' : 'Steepness'}
              value={p.height}
              min={-3}
              max={3}
              step={0.5}
              onChange={(height) => set(pieces.map((q, j) => (i === j ? { ...q, height } : q)))}
            />
            <Slider
              name={zh ? '起点' : 'Starts at'}
              value={p.from}
              min={0}
              max={6}
              step={0.5}
              onChange={(from) => set(pieces.map((q, j) => (i === j ? { ...q, from } : q)))}
            />
          </fieldset>
        ))}
      </div>
      <div className="hinge-formula">
        <Formula tex={'f(x)=' + equation} />
      </div>
      <div className="hinge-caption">
        {bend
          ? zh
            ? '虚线是各项，蓝色实线是总和。拖动 x 越过一个起点。哪一项开始改变？'
            : 'The dashed lines show each weighted piece. The blue line is their sum. Move x past a starting point. Which term starts changing?'
          : zh
            ? '每一条直线都贡献固定斜率。把三项的陡度加起来，就是总斜率。'
            : 'Every line contributes a constant slope. Add the three steepness values to get the total slope.'}
      </div>
    </div>
  );
}

export default withReadyControls(BendBuilder);
