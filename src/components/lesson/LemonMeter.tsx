import { useId } from 'react';

/** Both cups have a shared vertical scale. Use a clipped liquid layer for the
 * exact level. A red region *under* the baseline represents a negative guess. */
export default function LemonMeter({ value, extended }: { value: number; extended: boolean }) {
  const id = useId();
  const paint = (suffix: string) => `url(#${id}-${suffix})`;
  const top = extended ? 160 : 140,
    bottom = extended ? -20 : 0;
  const level = (n: number) => 56 + ((top - n) * 146) / (top - bottom);
  const y = level(value),
    zero = level(0);
  const ticks = extended ? [-20, 0, 40, 80, 120, 160] : [0, 20, 40, 60, 80, 100, 120, 140];
  const negative = value < 0;
  return (
    <svg viewBox="0 0 166 222" className="lemon-meter" aria-hidden="true">
      <defs>
        <linearGradient id={id + '-base'} x2="1">
          <stop stopColor="#c2ddff" />
          <stop offset=".07" stopColor="#4d84c6" />
          <stop offset=".17" stopColor="#e8f6ff" />
          <stop offset=".3" stopColor="#7596be" stopOpacity=".44" />
          <stop offset=".7" stopColor="#3660a0" stopOpacity=".54" />
          <stop offset=".82" stopColor="#ddecff" stopOpacity=".87" />
          <stop offset=".92" stopColor="#638cbc" />
          <stop offset="1" stopColor="#c7e0ff" />
        </linearGradient>
        <linearGradient id={id + '-window'} x2="1">
          <stop stopColor="#dceeff" stopOpacity=".83" />
          <stop offset=".07" stopColor="#67b6f5" stopOpacity=".36" />
          <stop offset=".18" stopColor="#cae7ff" stopOpacity=".64" />
          <stop offset=".21" stopColor="#d6f2ff" stopOpacity=".28" />
          <stop offset=".36" stopColor="#587ec7" stopOpacity=".07" />
          <stop offset=".72" stopColor="#3a6ecc" stopOpacity=".2" />
          <stop offset=".78" stopColor="#90e2ff" stopOpacity=".46" />
          <stop offset=".97" stopColor="#abdcf9" stopOpacity=".21" />
          <stop offset="1" stopColor="#fff" stopOpacity=".88" />
        </linearGradient>
        <radialGradient id={id + '-cap'} cx=".3" cy=".16" r=".9">
          <stop stopColor="#f0fcff" />
          <stop offset=".09" stopColor="#cfe3ff" stopOpacity=".79" />
          <stop offset=".23" stopColor="#deeaff" stopOpacity=".23" />
          <stop offset=".46" stopColor="#629ce8" stopOpacity=".06" />
          <stop offset=".84" stopColor="#90d3ff" stopOpacity=".32" />
          <stop offset=".98" stopColor="#e9faff" stopOpacity=".87" />
        </radialGradient>
        <linearGradient id={id + '-juice'} x2="1" y2=".24">
          <stop stopColor="#f59408" />
          <stop offset=".15" stopColor="#ffed80" />
          <stop offset=".33" stopColor="#ffcf08" />
          <stop offset=".61" stopColor="#ffb407" />
          <stop offset=".82" stopColor="#ffdf0d" />
          <stop offset="1" stopColor="#f09801" />
        </linearGradient>
        <linearGradient id={id + '-ice'} x2="0" y2="1">
          <stop stopColor="#fcffff" stopOpacity=".9" />
          <stop offset=".44" stopColor="#d7f4ff" stopOpacity=".27" />
          <stop offset="1" stopColor="#ffe282" stopOpacity=".48" />
        </linearGradient>
        <pattern id={id + '-paper'} width="9" height="16" patternUnits="userSpaceOnUse">
          <path fill="#ffcf0f" d="M0 0H9V16H0Z" />
          <path fill="#fffdfa" d="M0 8V16L9 8V0Z" />
        </pattern>
        <clipPath id={id + '-wall'}>
          <path d="M53 55H152L141 201Q141 211 102.5 211T64 201Z" />
        </clipPath>
        <clipPath id={id + '-pulp'}>
          <path d={`M53 ${y}H152V${zero + 5}H53Z`} />
        </clipPath>
      </defs>
      <ellipse cx="102" cy="210" rx="51" ry="9" fill="#040e24" opacity=".79" />
      <path
        d="M51 51H154L142 202Q141 212 102.5 212T63 202Z"
        fill="#213e65"
        stroke="#b5defe"
        strokeWidth="2"
      />
      <path
        d="M50 51Q56 13 102 13T155 51Z"
        fill={paint('cap')}
        stroke="#cbebff"
        strokeWidth="1.5"
      />
      <path
        d="M59 46Q66 24 85 20"
        fill="none"
        stroke="white"
        strokeWidth="4"
        strokeLinecap="round"
        opacity=".83"
      />
      <ellipse cx="102" cy="15" rx="13" ry="2.8" fill="#19304c" stroke="#c4dfff" />
      <path d="M88 200 114 3" stroke={paint('paper')} strokeWidth="8" />
      <path d="M86 200 112 3" stroke="#fff7dc" strokeWidth="1.5" opacity=".65" />
      <ellipse cx="114" cy="3" rx="4.25" ry="1.6" fill="#905013" stroke="#ffe161" />
      <g clipPath={paint('wall')}>
        {negative ? (
          <path fill="#ee5d6a" d={`M53 ${zero}H152V${y}H53Z`} />
        ) : value > 0 ? (
          <g>
            <path d={`M53 ${y}H152V${zero + 5}H53Z`} fill={paint('juice')} />
            <g clipPath={paint('pulp')}>
              <g transform={`translate(110,${zero - 31}) rotate(-32)`}>
                <path
                  d="M-21 0A21 21 0 0 0 21 0Z"
                  stroke="#fffa9e"
                  strokeWidth="3"
                  fill="#ffbc00"
                />
                {[-70, -35, 0, 35, 70].map((a) => (
                  <path
                    key={a}
                    d="M0 0V20"
                    transform={`rotate(${a})`}
                    stroke="#fff6a2"
                    strokeWidth="1.5"
                  />
                ))}
              </g>
              {Array.from({ length: 17 }, (_, i) => (
                <ellipse
                  key={i}
                  cx={65 + ((i * 37) % 76)}
                  cy={y + 7 + ((i * 73) % 108)}
                  rx={i % 3 === 0 ? 1.5 : 1}
                  ry={i % 3 === 0 ? 1.5 : 1}
                  fill="#fffed6"
                  opacity=".64"
                />
              ))}
            </g>
            <ellipse
              cx="102.5"
              cy={y}
              rx="51"
              ry={Math.min((zero - y) / 2, 4.5)}
              fill="#ffeb89"
              stroke="#fffbc0"
            />
            {value > 12 &&
              [
                [-15, -16],
                [5, 12],
                [18, 27],
              ].map(([dx, rot], i) => (
                <rect
                  key={i}
                  x="-8"
                  y="-8"
                  width="16"
                  height="16"
                  rx="4"
                  fill={paint('ice')}
                  stroke="#fffbd9"
                  transform={`translate(${102 + dx!},${y + (i === 2 ? 5 : 0)}) rotate(${rot})`}
                />
              ))}
          </g>
        ) : null}
        <path fill={paint('window')} d="M51 50H155V211H51Z" />
        <path stroke={paint('base')} strokeWidth="6" fill="none" d="M59 199Q102 213 146 199" />
        <path
          d={`M57 ${zero}H146`}
          stroke="#dbeeff"
          strokeWidth="1.1"
          strokeDasharray={extended ? '3 2' : 'none'}
        />
        <path d={`M54 ${y}H151`} stroke={negative ? '#ffbfd1' : '#fff6c7'} strokeWidth="1.8" />
      </g>
      <rect
        x="46"
        y="48"
        width="113"
        height="10"
        rx="3"
        fill={paint('base')}
        stroke="#c8e3ff"
        strokeWidth="1.6"
      />
      <path d="M47 52H158" stroke="#ecffff" strokeWidth="1.6" />
      <path d="M34 56V202" stroke="#c5dafb" strokeWidth="1.7" />
      {ticks.map((n) => (
        <g key={n}>
          <path d={`M28 ${level(n)}H35`} stroke="#d6e8ff" strokeWidth="1.7" />
          <text x="25" y={level(n) + 4.6} textAnchor="end">
            {n}
          </text>
        </g>
      ))}
      <path
        d={`M31 ${y}H${53 + (y - 56) / 13.3}`}
        stroke={negative ? '#ff8098' : '#fff9ad'}
        strokeWidth="2"
      />
      <ellipse cx="34" cy={y} rx="3.5" ry="3.5" fill={negative ? '#ff8f9c' : '#fffdd4'} />
    </svg>
  );
}
