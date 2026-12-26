import './learning-traces.css';
import { useState } from 'react';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';

/** Two linked rates: one degree → cups → money. */
export default function ChainMachine({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [cups, setCups] = useState(3);
  const [price, setPrice] = useState(6);
  const [degrees, setDegrees] = useState(1);
  const boxes = [
    [zh ? '气温多了' : 'Warmer by', show(degrees), zh ? '度' : '°C'],
    [zh ? '多卖' : 'Extra cups', show(degrees * cups), zh ? '杯' : 'cups'],
    [zh ? '多收' : 'Extra money', show(degrees * cups * price), zh ? '元' : 'dollars'],
  ];
  return (
    <div className="knob chain-demo">
      <ol className="knob-chain">
        {boxes.map(([name, value, unit], i) => (
          <li key={name}>
            {i > 0 && <span className="knob-link">× {show(i === 1 ? cups : price)}</span>}
            <span className="knob-box">
              {name}
              <b key={value}>{value}</b>
              {unit}
            </span>
          </li>
        ))}
      </ol>
      <Slider
        name={zh ? '气温多了几度' : 'Degrees warmer'}
        value={degrees}
        min={0}
        max={5}
        step={1}
        onChange={setDegrees}
      />
      <Slider
        name={zh ? '每热 1 度多卖几杯' : 'Extra cups per degree'}
        value={cups}
        min={0}
        max={5}
        step={1}
        onChange={setCups}
      />
      <Slider
        name={zh ? '每杯几元' : 'Dollars per cup'}
        value={price}
        min={0}
        max={10}
        step={1}
        onChange={setPrice}
      />
      <p className="knob-score">
        {zh ? '每热 1 度，多收' : 'One degree warmer brings'} {cups} × {price} ={' '}
        <b>{cups * price}</b> {zh ? '元' : 'dollars more'}
      </p>
      <div className="chain-back">
        <span>
          {zh ? '每多 1 杯，收入增加' : 'One more cup adds'} <b>{price}</b> {zh ? '元' : 'dollars'}
        </span>
        <span aria-hidden="true">←</span>
        <span>
          {zh ? '每升 1 °C，收入增加' : 'One more °C adds'}{' '}
          <b>
            {price} × {cups} = {cups * price}
          </b>{' '}
          {zh ? '元' : 'dollars'}
        </span>
      </div>
    </div>
  );
}
