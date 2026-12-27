import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { matmul, show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import '../../styles/lessons.css';
import Playback from './Playback';
import './transformations.css';
import Formula, { texNumber } from './Formula';

const start = {
  left: [
    [5, 1],
    [1, 4],
  ],
  right: [
    [2, 4],
    [3, 1],
  ],
};

/** Two tables and their product. Choose an answer cell to see the dot product behind it. */
function MatrixGrid({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [left, setLeft] = useState(start.left);
  const [right, setRight] = useState(start.right);
  const [at, seek] = useState(0);
  const [revision, stop] = useState(0);
  const [r, c] = [Math.floor(at / 2), at % 2];
  const out = matmul(left, right);
  const people = zh ? ['顾客甲', '顾客乙'] : ['Customer A', 'Customer B'];
  const drinks = zh ? ['柠檬水', '可乐'] : ['Lemonade', 'Cola'];
  const tastes = zh ? ['甜', '酸'] : ['Sweet', 'Sour'];
  const input = (
    table: number[][],
    set: (t: number[][]) => void,
    i: number,
    j: number,
    name: string,
  ) => (
    <input
      type="number"
      aria-label={name}
      value={table[i]![j]}
      min="-9"
      max="9"
      onChange={(e) => {
        const value = Math.max(-9, Math.min(9, Math.round(Number(e.target.value) || 0)));
        stop((v) => v + 1);
        set(table.map((row, a) => row.map((old, b) => (a === i && b === j ? value : old))));
      }}
    />
  );
  const a = left[r]!.map((n) => texNumber(n)).join('&'),
    b = right.map((row) => texNumber(row[c]!)).join('\\\\');
  return (
    <div className="knob matrix-demo">
      <div className="knob-matrices">
        <table>
          <caption>{zh ? '口味偏好' : 'What they like'}</caption>
          <thead>
            <tr>
              <td />
              {tastes.map((t) => (
                <th key={t} scope="col">
                  {t}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {people.map((p, i) => (
              <tr key={p} className={i === r ? 'is-on' : ''}>
                <th scope="row">{p}</th>
                {tastes.map((t, j) => (
                  <td key={t}>{input(left, setLeft, i, j, `${p} ${t}`)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <table>
          <caption>{zh ? '饮料的味道' : 'How drinks taste'}</caption>
          <thead>
            <tr>
              <td />
              {drinks.map((d) => (
                <th key={d} scope="col">
                  {d}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {tastes.map((t, i) => (
              <tr key={t}>
                <th scope="row">{t}</th>
                {drinks.map((d, j) => (
                  <td key={d} className={j === c ? 'is-on' : ''}>
                    {input(right, setRight, i, j, `${d} ${t}`)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <table>
          <caption>{zh ? '得分（点一格）' : 'Scores (choose a cell)'}</caption>
          <thead>
            <tr>
              <td />
              {drinks.map((d) => (
                <th key={d} scope="col">
                  {d}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {people.map((p, i) => (
              <tr key={p}>
                <th scope="row">{p}</th>
                {drinks.map((d, j) => (
                  <td key={d}>
                    <button
                      type="button"
                      aria-label={`${p} ${d} ${show(out[i]![j]!)}`}
                      aria-pressed={i === r && j === c}
                      onClick={() => {
                        stop((v) => v + 1);
                        seek(i * 2 + j);
                      }}
                    >
                      {show(out[i]![j]!)}
                    </button>
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="matrix-path" key={'score-' + at} aria-hidden="true">
        {tastes.map((name, i) => (
          <div key={name}>
            <span>{name}</span>
            <div>
              <b>{show(left[r]![i]!)}</b> × <b>{show(right[i]![c]!)}</b> ={' '}
              <strong>{show(left[r]![i]! * right[i]![c]!)}</strong>
            </div>
          </div>
        ))}
        <div>
          <span>
            {people[r]} · {drinks[c]}
          </span>
          <div>
            {left[r]!.map((v, i) => show(v * right[i]![c]!)).join(' + ')} ={' '}
            <strong>{show(out[r]![c]!)}</strong>
          </div>
        </div>
      </div>
      <div className="lesson-math-read">
        <Formula
          tex={String.raw`S_{${r + 1},${c + 1}}=\begin{bmatrix}${a}\end{bmatrix}\begin{bmatrix}${b}\end{bmatrix}=${texNumber(out[r]![c]!)}`}
        />
      </div>
      <p className="knob-score" aria-live="polite">
        {people[r]} · {drinks[c]}
        {zh ? '：' : ': '}
        {left[r]!.map((v, i) => `${show(v)} × ${show(right[i]![c]!)}`).join(' + ')} ={' '}
        <b>{show(out[r]![c]!)}</b>
      </p>
      <Playback
        locale={locale}
        at={at}
        last={3}
        key={revision}
        seek={seek}
        delay={3500}
        nextLabel={zh ? '下一个得分' : 'Next score'}
      />
      <button
        className="matrix-reset"
        onClick={() => {
          stop((v) => v + 1);
          setLeft(start.left);
          setRight(start.right);
          seek(0);
        }}
        type="button"
      >
        {zh ? '还原两张表' : 'Restore both tables'}
      </button>
    </div>
  );
}

export default withReadyControls(MatrixGrid);
