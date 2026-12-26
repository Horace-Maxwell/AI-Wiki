import {
  COLS,
  active,
  moves,
  outcomes,
  type World,
  type Learner,
  type Try,
} from '../../lib/rl-lab';
import { displayPolicy, type Mode } from '../../lib/reward-study';
import { show } from '../../lib/lesson-math';
export const SIZE = 84;
const cx = (i: number) => SIZE * (i % COLS) + SIZE / 2;
const cy = (i: number) => SIZE * Math.floor(i / COLS) + SIZE / 2;
function Paints() {
  return (
    <defs>
      {[
        ['floor', '#115fa7', '#062154'],
        ['goal', '#18ac86', '#014835'],
        ['pit', '#e34c44', '#720d12'],
        ['wall', '#899bc0', '#364767'],
        ['body', '#fff', '#8ddaff'],
        ['visor', '#00285a', '#041535'],
      ].map(([name, a, b]) => (
        <linearGradient key={name} id={'rl-' + name} x2=".2" y2="1">
          <stop stopColor={a} />
          <stop offset="1" stopColor={b} />
        </linearGradient>
      ))}
      <radialGradient id="rl-soft" cx=".48" cy="1" r="1">
        <stop stopColor="#22f9ed" stopOpacity=".75" />
        <stop offset="1" stopColor="#14c7ff" stopOpacity="0" />
      </radialGradient>
      <g id="rl-bot">
        <ellipse cx="0" cy="14" rx="15" ry="4" fill="#000e28" opacity=".8" />
        <rect x="-10" y="3" width="20" height="13" rx="6" fill="url(#rl-body)" />
        <path d="M0 -6v-10" stroke="#65cdff" strokeWidth="2.5" />
        <circle cy="-16" r="3" fill="#fff" stroke="#29dfff" />
        <rect x="-17" y="-11" width="34" height="22" fill="url(#rl-body)" rx="10" stroke="white" />
        <rect x="-13" y="-8" width="26" height="15" rx="7" fill="url(#rl-visor)" />
        <path
          d="M-5 -3v3M5 -3v3"
          fill="none"
          stroke="#45f9ff"
          strokeLinecap="round"
          strokeWidth="3"
        />
      </g>
    </defs>
  );
}
function Directions({ world, s, dir }: { world: World; s: number; dir: number }) {
  return (
    <g className="rl-probes">
      {outcomes(world, s, dir).map((o) => {
        const [dr, dc] = moves[o.dir]!;
        const edge = s === o.to;
        const angle = o.dir * 90;
        const color = o.dir === dir ? '#54fcff' : '#ffd557';
        const offset = edge ? 34 : 42;
        const dx = cx(s) + dc * offset,
          dy = cy(s) + dr * offset;
        return (
          <g key={o.dir} transform={`translate(${dx} ${dy})`}>
            {edge ? (
              <path d="M-6 -6L6 6M-6 6L6 -6" stroke={color} strokeWidth="3" strokeLinecap="round" />
            ) : (
              <path
                d="M0 9V-9M-6 -3L0 -10L6 -3"
                transform={`rotate(${angle})`}
                fill="none"
                stroke={color}
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="4"
              />
            )}
          </g>
        );
      })}
    </g>
  );
}
interface GridProps {
  world: World;
  mode: Mode;
  learner: Learner;
  last?: Try;
  values: number[];
  previous: number[];
  now: number;
  looking: number;
  dir: number;
  all: boolean;
}
export function RewardGrid({
  world,
  mode,
  learner,
  last,
  values,
  previous,
  now,
  looking,
  dir,
  all,
}: GridProps) {
  const planning = mode === 'plan';
  const level = Math.max(1, ...(planning ? values : learner.q.flat()).map(Math.abs));
  const delta = last && last.s !== last.to ? last : undefined;
  return (
    <>
      <Paints />
      {world.tiles.map((tile, s) => {
        const valid = active(world, s);
        const selected = looking === s;
        const v = planning ? values[s]! : Math.max(...learner.q[s]!);
        const best = displayPolicy(world, s, previous, now, learner, mode);
        const hasMove = planning ? now > 0 : learner.tries[s]!.some((n) => n > 0);
        const robot = !planning && s === learner.s;
        const sign = tile === 'goal' ? '+10' : '−10';
        const tint = tile === 'open' ? 'floor' : tile;
        const label = show(v, 2);
        return (
          <g
            key={s}
            transform={`translate(${cx(s)} ${cy(s)})`}
            data-tile={tile}
            data-picked={selected}
            data-s={s}
          >
            <rect x="-39" y="-37" width="78" height="79" rx="9" fill="#010c20" />
            <rect
              x="-39"
              y="-39"
              width="78"
              height="77"
              rx="9"
              fill={`url(#rl-${tint})`}
              stroke={tile === 'goal' ? '#3efcb7' : tile === 'pit' ? '#ffa77c' : '#3f78ab'}
              strokeWidth="1.5"
            />
            {tile === 'wall' && (
              <g>
                <path
                  d="M-38 -13H38M-38 13H38M0 -38V-13M-19 -13V13M19 -13V13M0 13V38"
                  stroke="#1c3155"
                  strokeWidth="3"
                />
                <path d="M-38 -11H38M-38 15H38" opacity=".4" stroke="#b8cdff" strokeWidth="1.6" />
              </g>
            )}
            <path
              d="M-36 -22V-29Q-36 -36 -29 -36H29Q36 -36 36 -29"
              stroke="#e6f8ff"
              strokeWidth="2"
              fill="none"
              opacity=".38"
            />
            {valid ? (
              <>
                {all && !planning ? (
                  learner.q[s]!.map((q, i) => (
                    <g key={i} transform={`rotate(${90 * i})`}>
                      <path
                        d="M-35 -35H35L0 0Z"
                        stroke="#cde8ff52"
                        strokeWidth="1.1"
                        fill={q < 0 ? '#b64317' : '#04a8de'}
                        opacity={0.18 + (0.7 * Math.abs(q)) / level}
                      />
                      <text
                        x="0"
                        y="-25"
                        transform={`rotate(${-90 * i} 0 -25)`}
                        dy="4.5"
                        fontSize={Math.abs(q) > 9 ? 10 : 12}
                      >
                        {learner.tries[s]![i] ? show(q, 1) : '·'}
                      </text>
                    </g>
                  ))
                ) : (
                  <>
                    <rect
                      x="-38"
                      y="-38"
                      width="76"
                      height="75"
                      rx="9"
                      fill={v >= 0 ? 'url(#rl-soft)' : '#02061d'}
                      opacity={v >= 0 ? v / level : (0.6 * Math.abs(v)) / level}
                    />
                    <text
                      className="rl-v"
                      x="0"
                      y="-4"
                      fontSize={label.length > 6 ? 14 : label.length > 5 ? 17 : 21}
                    >
                      {planning || hasMove ? label : '–'}
                    </text>
                    {hasMove && (
                      <path
                        className="rl-action"
                        transform={`translate(${robot ? 21 : 0} 18) rotate(${90 * (best ?? 0)}) scale(${robot ? 0.68 : 1})`}
                        d={
                          best === undefined
                            ? 'M-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0'
                            : 'M0 11V-9M-8 -2L0 -11 8 -2'
                        }
                        fill="none"
                        stroke="white"
                        strokeWidth="4"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    )}
                  </>
                )}
                {world.start === s && (
                  <circle
                    cx="-26"
                    cy="-26"
                    r="6.5"
                    stroke="#f8fbff"
                    strokeWidth="2.3"
                    fill="#185eec"
                  />
                )}
                {robot && (
                  <use
                    href="#rl-bot"
                    transform={all ? 'scale(.66)' : 'translate(-10 17) scale(.91)'}
                  />
                )}
              </>
            ) : tile === 'wall' ? null : (
              <>
                {tile === 'pit' ? (
                  <text x="0" y="0" className="rl-stop" fontSize="32">
                    !
                  </text>
                ) : (
                  <g>
                    <path d="M-9 0V-30" stroke="#fcffed" strokeWidth="3" />
                    <path
                      d="M-8 -30L15 -22 -8 -12Z"
                      fill="#ffd12a"
                      stroke="#fff486"
                      strokeWidth="1.6"
                    />
                  </g>
                )}
                <text x="0" y="26" fontSize="23">
                  {sign}
                </text>
              </>
            )}
            {selected && (
              <rect
                x="-39"
                y="-39"
                width="78"
                height="78"
                rx="10"
                stroke="#7bffff"
                strokeWidth="4.4"
                fill="none"
                className="rl-mark"
              />
            )}
            {!planning && last?.s === s && (
              <rect
                x="-35"
                y="-35"
                width="70"
                height="70"
                rx="8"
                stroke="#ffe464"
                strokeWidth="2.5"
                strokeDasharray="4 4"
                fill="none"
              />
            )}
          </g>
        );
      })}
      {planning && now > 0 && active(world, looking) && (
        <Directions world={world} s={looking} dir={dir} />
      )}
      {!planning && delta && (
        <path
          key={learner.steps + '-' + learner.returns.length}
          d={`M${cx(delta.s)} ${cy(delta.s) + 18}L${cx(delta.to)} ${cy(delta.to) + 18}`}
          fill="none"
          stroke="#ffed8d"
          strokeDasharray="6 6"
          strokeWidth="3"
          className="rl-trip"
        />
      )}
    </>
  );
}
