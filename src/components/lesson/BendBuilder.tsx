import { useState } from 'react';
import { relu } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, Slider, curvePath } from './kit';

const xr = [0, 6] as const;
const yr = [-2, 6] as const;

/** Add up to three pieces, with or without ReLU, and watch whether the sum can bend. */
export default function BendBuilder({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [bend, setBend] = useState(1);
  const [pieces, setPieces] = useState([
    { height: 1, from: 1 },
    { height: -2, from: 3 },
    { height: 0, from: 5 },
  ]);
  const step = bend ? relu : (v: number) => v;
  const f = (x: number) => pieces.reduce((s, p) => s + p.height * step(x - p.from), 0);
  const names = zh ? ['第一块', '第二块', '第三块'] : ['Piece 1', 'Piece 2', 'Piece 3'];
  return (
    <div className="knob">
      <Choice
        name="ReLU"
        options={[
          [1, zh ? '用 ReLU' : 'With ReLU'],
          [0, zh ? '不用 ReLU' : 'Without ReLU'],
        ]}
        value={bend}
        onChange={setBend}
      />
      <Plot
        x={xr}
        y={yr}
        xTicks={[0, 1, 2, 3, 4, 5, 6]}
        yTicks={[-2, 0, 2, 4, 6]}
        xLabel={zh ? '输入 x' : 'input x'}
        yLabel={zh ? '输出' : 'output'}
        label={zh ? '三块加起来的形状' : 'The shape of the three pieces added up'}
      >
        {(X, Y) => (
          <>
            {pieces.map((p, i) =>
              p.height ? (
                <path
                  key={i}
                  d={curvePath((x) => p.height * step(x - p.from), xr, yr, X, Y)}
                  className="knob-guide"
                />
              ) : null,
            )}
            <path d={curvePath(f, xr, yr, X, Y)} className="knob-line" />
          </>
        )}
      </Plot>
      <div className="knob-pair">
        {pieces.map((p, i) => (
          <div key={i}>
            <Slider
              name={`${names[i]}${zh ? '：陡度' : ': steepness'}`}
              value={p.height}
              min={-3}
              max={3}
              step={0.5}
              onChange={(height) =>
                setPieces(pieces.map((q, j) => (i === j ? { ...q, height } : q)))
              }
            />
            <Slider
              name={`${names[i]}${zh ? '：从哪里开始' : ': starts at'}`}
              value={p.from}
              min={0}
              max={6}
              step={0.5}
              onChange={(from) => setPieces(pieces.map((q, j) => (i === j ? { ...q, from } : q)))}
            />
          </div>
        ))}
      </div>
      <p className="knob-score">
        {zh ? '输出' : 'Output'} ={' '}
        {pieces
          .filter((p) => p.height)
          .map((p, i) => {
            const sign = p.height < 0 ? '−' : i ? '+' : '';
            return `${sign}${i ? ' ' : ''}${show(Math.abs(p.height))} × ${bend ? 'ReLU' : ''}(x − ${show(p.from)})`;
          })
          .join(' ') || 0}
      </p>
    </div>
  );
}
