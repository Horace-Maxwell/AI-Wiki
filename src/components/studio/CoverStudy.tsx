import { useMemo, useRef, useState } from 'react';
import { Scan, ChevronRight } from 'lucide-react';
import { sweepOcclusion } from '../../lib/vision-study';
import type { Grid } from '../../lib/shape-cnn';
const fmt = (v: number) =>
  (v > 0 ? '+' : '') +
  (Math.abs(v) > 0 && Math.abs(v) < 0.05 ? v.toExponential(1) : v.toFixed(1)).replace('-', '−');
const percent = (a: number) => (100 * a).toFixed(1) + '%';
export default function CoverStudy({
  picture,
  shares,
  names,
  zh,
  stop,
}: {
  picture: Grid;
  shares: number[];
  names: string[];
  zh: boolean;
  stop: () => void;
}) {
  const [frozen, freeze] = useState<Grid>();
  const [classId, choose] = useState(0);
  const [selected, select] = useState<number>();
  const [mode, set] = useState(false);
  const panel = useRef<HTMLDivElement>(null);
  const rows = useMemo(() => (frozen ? sweepOcclusion(frozen) : []), [frozen]);
  const name = names[classId]!;
  const values = rows.map((r) => r.change[classId]!);
  const low = values.indexOf(Math.min(...values));
  const scale = Math.max(...values.map(Math.abs), 1e-9);
  const pos = selected ?? low;
  const active = rows[pos];
  const result = active?.shares.indexOf(Math.max(...active.shares)) ?? 0;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const winner = shares.indexOf(Math.max(...shares));
  const scan = () => {
    stop();
    freeze(picture);
    select(undefined);
    choose(winner);
    set(true);
  };
  const label = (i: number) =>
    t(
      `Row ${1 + Math.floor(i / 5)}, column ${(i % 5) + 1}, ${fmt(values[i]!)} points`,
      `第 ${1 + Math.floor(i / 5)} 行，第 ${(i % 5) + 1} 列，${fmt(values[i]!)} 个百分点`,
    );
  return (
    <section className="cv-experiment">
      <header>
        <div>
          <h2>{t('Which patch lowers the probability most?', '遮住哪一块，概率下降最多？')}</h2>
          <p>
            {t(
              'Cover one 6 × 6 square at a time. Slide it four pixels per step and run the network 25 times.',
              '每次遮住 6 × 6 格，横向或纵向移动 4 格。让网络独立做 25 次预测。',
            )}
          </p>
        </div>
        <button
          type="button"
          className="tx-add"
          disabled={!picture.v.some(Boolean)}
          aria-expanded={mode && picture === frozen}
          onClick={() => (mode && picture === frozen ? set(false) : scan())}
        >
          <Scan />
          {mode && picture === frozen
            ? t('Close comparison', '收起对照')
            : t('Compare 25 patches', '比较 25 个区域')}
        </button>
      </header>
      {mode && frozen === picture && active && (
        <div className="cv-effects">
          <div className="cv-occlude">
            <figure>
              <svg
                viewBox="0 0 22 22"
                aria-label={t('Original ink and covered square', '原图与被盖住的区域')}
                role="img"
              >
                <rect width="22" height="22" fill="var(--raised)" />
                {Array.from(
                  picture.v,
                  (v, i) =>
                    v !== 0 && (
                      <rect
                        key={i}
                        x={i % 22}
                        y={Math.floor(i / 22)}
                        width="1"
                        height="1"
                        fill="var(--ink)"
                        opacity={v}
                      />
                    ),
                )}
                <rect
                  x={active.col}
                  y={active.row}
                  width="6"
                  height="6"
                  fill="var(--raised)"
                  stroke="#ed9400"
                  strokeWidth=".28"
                />
              </svg>
              <figcaption>
                {t(
                  `Rows ${active.row + 1}–${active.row + 6} · columns ${active.col + 1}–${active.col + 6}`,
                  `第 ${active.row + 1}–${active.row + 6} 行 · 第 ${active.col + 1}–${active.col + 6} 列`,
                )}
              </figcaption>
            </figure>
            <ChevronRight />
            <figure>
              <div
                className="cv-heat"
                ref={panel}
                role="group"
                aria-label={t('Occlusion effect', '遮挡对概率的影响')}
                onKeyDown={(e) => {
                  const [x, y] = [pos % 5, Math.floor(pos / 5)];
                  const move: Record<string, number> = {
                    ArrowLeft: pos - (x ? 1 : 0),
                    ArrowRight: pos + (x < 4 ? 1 : 0),
                    ArrowUp: pos - (y ? 5 : 0),
                    ArrowDown: pos + (y < 4 ? 5 : 0),
                    Home: 0,
                    End: 24,
                  };
                  const target = move[e.key];
                  if (target === undefined) return;
                  e.preventDefault();
                  select(target);
                  (panel.current?.children[target] as HTMLElement)?.focus({ preventScroll: true });
                }}
              >
                {values.map((v, i) => (
                  <button
                    type="button"
                    key={i}
                    aria-label={label(i)}
                    title={label(i)}
                    aria-pressed={pos === i}
                    tabIndex={pos === i ? 0 : -1}
                    style={{
                      backgroundColor: `color-mix(in srgb, ${v < 0 ? '#b94307' : '#1352e0'} ${(Math.abs(v) / scale) * 97}%, var(--raised))`,
                      color: Math.abs(v) / scale > 0.59 ? '#fff' : 'var(--title)',
                    }}
                    onClick={() => select(i)}
                  >
                    {v === 0
                      ? '0'
                      : Math.abs(v) < 0.05
                        ? v > 0
                          ? '+ε'
                          : '−ε'
                        : Math.abs(v) < 1
                          ? fmt(v)
                          : (v > 0 ? '+' : '') + Math.round(v)}
                  </button>
                ))}
              </div>
              <figcaption>{t('Change in percentage points', '概率变化，单位为百分点')}</figcaption>
            </figure>
          </div>
          <div className="cv-readout">
            <div
              className="tx-examples"
              role="group"
              aria-label={t('Class to compare', '选择对照类别')}
            >
              {names.map((n, i) => (
                <button
                  type="button"
                  key={n}
                  aria-pressed={i === classId}
                  onClick={() => {
                    choose(i);
                    select(undefined);
                  }}
                >
                  {n}
                </button>
              ))}
            </div>
            <p>
              {t('Original probability for', '原图中')} <b>{name}</b>{' '}
              {t(
                'and its probability after covering the patch',
                '的预测概率，以及遮住方块后的结果',
              )}
            </p>
            <output aria-live="polite">
              {percent(shares[classId]!)} → {percent(active.shares[classId]!)}{' '}
              <strong>
                {fmt(values[pos]!)} {t('pp', '百分点')}
              </strong>
            </output>
            <p className="cv-most">
              <span>{t('Top prediction', '首选类别')}</span>
              <b>
                {names[winner]} → {names[result]}
              </b>
              <span>{percent(active.shares[result]!)}</span>
            </p>
            <p>
              {t(
                'Orange marks a drop. Blue marks a rise. Select a square or use the arrow keys. Compare the same class throughout. ε marks a change below 0.05 points in magnitude.',
                '橙色代表下降，蓝色代表上升。点选格子或按方向键移动。对照时始终观察同一类别。ε 代表变化幅度小于 0.05 个百分点。',
              )}
            </p>
            <button type="button" className="tx-reset" onClick={() => select(low)}>
              {t('Lowest probability', '找到最低概率')}
            </button>
            <p className="tx-note">
              {t(
                'This measures the response to a specific edit. Neighboring squares overlap. Adding the changes would count some pixels several times.',
                '这里测量的是一次具体修改的影响。相邻方块有重叠，把影响相加会反复计算某些像素。',
              )}
            </p>
          </div>
        </div>
      )}
    </section>
  );
}
