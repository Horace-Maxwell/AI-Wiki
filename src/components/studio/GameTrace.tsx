import { useMemo, useState } from 'react';
import { trialMath } from '../../lib/search-equations';
import { MathLine } from './MathLine';
import { turn, winner, over } from '../../lib/search-lab';
import { simulatedGame } from '../../lib/path-study';
import { Playback } from './ExperimentSteps';
import { Slider } from '../lesson/kit';
const text = (b: string, zh: boolean) => {
  const winnerSide = winner(b);
  return winnerSide
    ? winnerSide + (zh ? ' 胜' : ' wins')
    : over(b)
      ? zh
        ? '平局'
        : 'Draw'
      : turn(b) + (zh ? ' 走' : ' to move');
};
const row = (i: number, zh: boolean) =>
  zh
    ? `第 ${1 + Math.floor(i / 3)} 行第 ${(i % 3) + 1} 列`
    : `row ${1 + Math.floor(i / 3)}, column ${1 + (i % 3)}`;
function moved(line: string[], n: number) {
  return n > 0 ? [...line[n]!].findIndex((v, i) => line[n - 1]![i] !== v) : -1;
}
function Marked({ board, change }: { board: string; change: number }) {
  return (
    <span className="pf-nine" aria-hidden="true">
      {[...board].map((c, i) => (
        <i key={i} data-piece={c} data-here={i === change}>
          {c === '.' ? '' : c}
        </i>
      ))}
    </span>
  );
}
export function LineBoards({
  line,
  zh,
  seek,
  replay,
  previous = false,
}: {
  line: string[];
  zh: boolean;
  seek: (n: number) => void;
  replay: number;
  previous?: boolean;
}) {
  const [playing, play] = useState(false);
  const step = Math.min(replay, line.length - 1);
  const name = (i: number) =>
    i
      ? turn(line[i - 1]!) + ' · ' + row(moved(line, i), zh)
      : previous
        ? zh
          ? '初始局面'
          : 'Initial position'
        : zh
          ? '当前局面'
          : 'Current position';
  return (
    <div className="pf-steps">
      <div className="pf-strip">
        {line.map((b, i) => (
          <button
            type="button"
            key={b}
            aria-label={name(i)}
            aria-pressed={i === step}
            onClick={() => {
              play(false);
              seek(i);
            }}
          >
            <Marked board={b} change={moved(line, i)} />
          </button>
        ))}
      </div>
      <div className="pf-stage">
        <Marked board={line[step]!} change={moved(line, step)} />
        <div>
          <strong>{name(step)}</strong>
          <p>{text(line[step]!, zh)}</p>
          {!previous && (
            <p>
              {zh
                ? '双方都力求最优，胜则尽快，败则尽量拖延。'
                : 'Both sides play for the best outcome, preferring a quick win or a delayed loss.'}
            </p>
          )}
        </div>
      </div>
      {line.length > 1 && (
        <Playback
          key={line[0]}
          names={line.map((_, i) => name(i))}
          at={step}
          go={seek}
          playing={playing}
          play={play}
          duration={1550}
          zh={zh}
          scrub={zh ? '局面回放' : 'Replay a line'}
        />
      )}
    </div>
  );
}
export function GameTrace({
  board,
  trial,
  games,
  watch,
  zh,
}: {
  board: string;
  games: number;
  trial: number;
  watch: (n: number) => void;
  zh: boolean;
}) {
  const data = useMemo(() => simulatedGame(board, trial), [board, trial]);
  const t = (en: string, cn: string) => (zh ? cn : en);
  if (!data) return null;
  const { seq, pick, reward, expanded, walk, before } = data;
  const math = trialMath(data, trial);
  return (
    <section className="pf-trial">
      <h3>{t('Follow one trial', '跟着一局模拟走')}</h3>
      <Slider
        name={t('Trial number', '模拟序号')}
        value={trial}
        min={1}
        max={games}
        step={1}
        digits={0}
        onChange={watch}
      />
      <p>
        {turn(board)} · {row(pick, zh)} · {t('first move', '第一步')}
      </p>
      {before ? (
        <>
          <p>
            {t(
              'The root has tried every move. Add a bonus for moves tried less often. Pick the largest sum.',
              '根节点的每种走法都试过了。给尝试较少的走法加分，选总分最大的。',
            )}
          </p>
          <p className="tx-note">
            {t(
              'N counts earlier trials, n counts starts with this move. Q is the average score for the player at the root. Here a draw earns half a point.',
              'N 是此前的总模拟次数，n 是以前以这一步开局的次数。Q 是根节点一方的平均分。这里平局得半分。',
            )}
          </p>
          {math.bonus && (
            <MathLine
              zh={zh}
              compact
              label={t('Exploration bonus and score', '探索奖励与选择分数')}
              {...math.bonus}
            />
          )}
          <details>
            <summary>{t('All choices before this trial', '本次模拟前的所有选择')}</summary>
            <ol>
              {[...data.rootMoves]
                // Compare complete UCT scores. Subtracting the second term by
                // term gave a nonzero result even for a move compared to itself.
                // Stable ties retain the expansion order used by treeSearch.
                .sort((a, b) => b.rate + b.bonus - (a.rate + a.bonus))
                .map((e) => (
                  <li key={e.move}>
                    {row(e.move, zh)} · {e.rate.toFixed(3)} + {e.bonus.toFixed(3)} ≈{' '}
                    <strong>{(e.rate + e.bonus).toFixed(3)}</strong>
                  </li>
                ))}
            </ol>
          </details>
        </>
      ) : (
        <p>
          {t(
            'The root still has untried moves. Choose one at random.',
            '根节点还有没试过的走法，从中随机选一个。',
          )}
        </p>
      )}
      <div className="pf-simulation">
        {seq.map((b, i) => (
          <span key={b}>
            <Marked board={b} change={moved(seq, i)} />
            <b>
              {i === 0
                ? t('Start', '起点')
                : i >= walk.length
                  ? t('Random', '随机')
                  : i === walk.length - 1 && expanded
                    ? t('Expand', '扩展')
                    : t('Select', '选择')}
            </b>
            <small>{i ? turn(seq[i - 1]!) + ' · ' + (moved(seq, i) + 1) : '–'}</small>
          </span>
        ))}
      </div>
      <p>
        {text(seq.at(-1)!, zh)} · {turn(board)} {t('earns', '得')} {reward}.{' '}
        {t(
          'Update the first move’s mean score. The next level scores the same outcome for the other player.',
          '更新第一步的平均分。再下一层按对手的视角给同一局打分。',
        )}
      </p>
      <p className="tx-note">
        {t(
          'W is the score from all earlier trials of this move. Add this trial’s reward r, then divide by the new visit count.',
          'W 是此走法此前的累积分数。加上这次的奖励 r，再除以新的访问次数。',
        )}
      </p>
      <MathLine
        zh={zh}
        compact
        label={t('Average after this trial', '本次模拟后的平均分')}
        {...math.mean}
      />
    </section>
  );
}
