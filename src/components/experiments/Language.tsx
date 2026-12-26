import { metric as m, pt, text, type Display } from '../../lib/experiment-inspect';
import {
  Chart,
  Orb,
  Hint,
  Pick,
  Node,
  Arrow,
  Strip,
  grid,
  xy,
  pixel,
  blue,
  gold,
  mint,
  between,
  colors,
} from './Chart';
export function Pairs({ r, t, a, b, stage, pick, inspect, set }: Display) {
  const { words, pairs } = r.trace!;
  const performed = Number(r.stats[1]!.value);
  const used = Math.min(
    stage === 3 && performed ? performed - 1 : pick,
    Math.max(0, performed - 1),
  );
  const first = stage < 1 || !performed;
  const before = words![used]!,
    after = words![used + 1] ?? before;
  const chosen = pairs![used]?.[0];
  const pair = chosen?.pair ?? [];
  const merged = pair.join('');
  const visible = first ? words![0]! : stage === 1 ? before : stage === 2 ? after : words!.at(-1)!;
  return (
    <>
      <div className="xl-bar">
        <b>{t('Corpus', '语料')}</b>
        <Strip
          name={t('Corpus', '语料')}
          labels={['low', 'play', 'cat']}
          at={b}
          onPick={(j) => {
            set(a, j);
            inspect(0);
          }}
        />
      </div>
      <div className="xl-strings">
        {visible.map((word, i) => (
          <div key={i}>
            <small>{i + 1}</small>
            {word.map((token, j) => (
              <span
                key={j}
                data-highlight={
                  !first &&
                  (stage === 1
                    ? (token === pair[0] && word[j + 1] === pair[1]) ||
                      (token === pair[1] && j > 0 && word[j - 1] === pair[0])
                    : token === merged)
                }
              >
                {token}
              </span>
            ))}
          </div>
        ))}
      </div>
      {performed > 0 && chosen ? (
        <>
          <div className="xl-merge">
            <b>{pair[0]}</b> + <b>{pair[1]}</b> → <strong>{merged}</strong>
            <span>× {chosen.count}</span>
          </div>
          <Pick
            name={t('Inspect merge', '检查合并')}
            n={performed}
            min={1}
            value={used + 1}
            go={(v) => {
              inspect(v - 1);
              set(a, b, 2);
            }}
          />
        </>
      ) : (
        <p>
          {t(
            'Start with one symbol per letter and one for each word ending. Increase the number of merges to join a pair.',
            '每个字母和每个词尾各占一个符号。增加合并次数，连接一对符号。',
          )}
        </p>
      )}
      <Hint
        stage={stage}
        work={
          t('Tokens on screen', '画面中的词元') +
          ' · ' +
          visible.flat().length +
          t(' / final count ', ' / 最终数量 ') +
          r.stats[0]!.value
        }
      >
        {t('The word-ending symbol </w> stays inside its word.', '词尾符号 </w> 保留在词内。')}
        {chosen
          ? t(
              'The highlighted pair has the highest frequency. Look for each occurrence in the rows.',
              '高亮的相邻对出现频率最高。在每行中找一找。',
            )
          : t('Choose at least one merge to inspect the counts.', '至少选一次合并，再检查频数。')}
        {t(
          'The two old symbols become one new symbol wherever this pair occurs.',
          '同一对相邻符号每出现一次，就合成一个新符号。',
        )}
        {t(
          'The final rows show all requested rounds, stopping early if every word has become one symbol.',
          '最后显示所有轮次完成后的结果。若每个词都已合为一个符号，算法会提前停止。',
        )}
      </Hint>
    </>
  );
}
export function Sample({ a, b, r, stage, t, pick, inspect }: Display) {
  const logits = [4, 3, 1, 0, -1, -2],
    p = r.matrix![0]!,
    letters = r.columnLabels!;
  const i = between(pick, 0, 5);
  const exp = logits.map((v, j) => (j < b ? Math.exp((v - 4) / a) : 0)),
    z = exp.reduce((s, v) => v + s, 0);
  const bar = (j: number) =>
    stage < 2 ? (logits[j]! + 2) * 34 : stage === 2 ? exp[j]! * 215 : p[j]! * 215;
  return (
    <>
      <div className="xl-bar">
        <b>T = {a}</b>
        <span>
          {
            [
              t('Logits', '原始分数'),
              'Top ' + b,
              t('Relative weight', '相对权重'),
              t('Probability', '概率'),
            ][stage]
          }
        </span>
      </div>
      <Chart label={t('Probabilities ', '概率 ') + text(p)} height={345}>
        {logits.map((v, j) => {
          const x = 65 + j * 106,
            h = pixel(bar(j)),
            c = j % 5;
          return (
            <g key={j} opacity={stage > 0 && j >= b ? 0.5 : 1}>
              <rect
                x={x - 39}
                y="25"
                width="78"
                height="245"
                rx="10"
                fill="#0c2e55"
                stroke={j === i ? '#edfcff' : '#264e7f'}
                strokeWidth={j === i ? 3 : 1}
              />
              <rect
                x={x - 36}
                y={267 - h}
                height={h}
                width="72"
                rx="9"
                fill={`url(#xp-block${c})`}
                stroke={colors[c]}
              />
              <text
                x={x}
                y={255 - h}
                fill={colors[c]}
                textAnchor="middle"
                fontSize="19"
                fontWeight="700"
              >
                {stage > 0 && j >= b
                  ? '×'
                  : stage < 2
                    ? v
                    : stage === 2
                      ? m(exp[j]!, 2)
                      : m(100 * p[j]!, 2) + '%'}
              </text>
              <text x={x} y="309" textAnchor="middle" fill="#e2f4ff" fontSize="26" fontWeight="660">
                {letters[j]}
              </text>
            </g>
          );
        })}
      </Chart>
      <Strip name={t('Candidate', '候选')} at={i} labels={letters} onPick={inspect} />
      <Hint
        stage={stage}
        work={
          i < b
            ? `P(${letters[i]}) = exp((${logits[i]} − 4) / ${a}) ÷ ${m(z)} ≈ ${m(p[i]!, 5)}`
            : `P(${letters[i]}) = 0`
        }
      >
        {t(
          'These six scores run from −2 to 4. Column heights are measured up from −2.',
          '六个原始分数从 −2 到 4。柱高从 −2 算起。',
        )}
        {t(
          'Remove every score below the top k. A crossed column is excluded even at high temperature.',
          '保留前 k 名。带叉的柱子不再参与计算，升温也不会恢复。',
        )}
        {t(
          'Subtract the highest score before dividing by temperature and exponentiating. This keeps the largest weight at 1.',
          '先减最高分，再除以温度，最后取指数。这样最大的相对权重总是 1。',
        )}
        {t(
          'Divide each relative weight by the total. The percentages show probabilities for a single draw.',
          '每个相对权重除以总和。百分比表示单次抽取概率。',
        )}
      </Hint>
    </>
  );
}
export function Diffuse({ a, b, r, stage, t, pick, inspect }: Display) {
  const i = between(pick, 0, 89),
    truth = r.trace!.before!,
    noise = r.points!.slice(0, 90),
    means = r.points!.slice(90);
  const scale = Math.sqrt(a),
    sigma = Math.sqrt(1 - a);
  const start = truth.map((p) => ({ x: p.x * scale, y: p.y * scale }));
  const { X, Y, axis } = grid(-4.8, 4.8, -3.6, 3.6, true);
  const first = stage === 0 ? truth : stage === 1 ? start : noise;
  const last = stage === 3 ? means : stage === 1 ? noise : first;
  return (
    <>
      <div className="xl-bar">
        <b>α = {a}</b>
        <span>σ ≈ {m(sigma, 3)}</span>
        <span>
          {t('Seed', '种子')} {b}
        </span>
      </div>
      <Chart
        label={
          t('Noisy point to estimated mean', '加噪点与估计均值') +
          ' ' +
          pt(noise[i]!) +
          ' → ' +
          pt(means[i]!)
        }
      >
        {axis}
        <g clipPath="url(#xp-box)">
          {first.map((p, j) => {
            const q = last[j]!;
            return (
              <g key={j} opacity={i === j ? 1 : 0.75}>
                {last !== first && (
                  <path
                    d={`M${xy(X(p.x), Y(p.y))}L${xy(X(q.x), Y(q.y))}`}
                    stroke={j === i ? gold : '#8eeeff60'}
                    strokeWidth={i === j ? 4 : 1.2}
                  />
                )}
                <Orb x={X(p.x)} y={Y(p.y)} c={0} active={i === j} r={5.5} />
                {last !== first && (
                  <Orb x={X(q.x)} y={Y(q.y)} c={stage === 3 ? 3 : 2} active={i === j} r={5.5} />
                )}
              </g>
            );
          })}
        </g>
      </Chart>
      <Pick
        name={t('Follow one point', '跟踪一个点')}
        value={i + 1}
        min={1}
        n={90}
        go={(v) => inspect(v - 1)}
      />
      <Hint
        stage={stage}
        work={
          t('Clean → noisy → mean', '原始 → 加噪 → 均值') +
          ' · ' +
          pt(truth[i]!) +
          ' → ' +
          pt(noise[i]!) +
          ' → ' +
          pt(means[i]!)
        }
      >
        {t(
          'Two clusters of clean samples sit around x = −2 and x = 2.',
          '干净的样本分成两簇，中心分别在 x = −2 和 x = 2。',
        )}
        {t(
          'Multiply clean points by √α. Each line adds a scaled random vector to the shrunken point.',
          '把干净点乘以 √α。每条线表示加到缩小后的点上的随机向量。',
        )}
        {t(
          'With only the noisy observations left, which cluster was a point drawn from?',
          '只给加噪后的观测，你还能判断各点来自哪个簇吗？',
        )}
        {t(
          'Green dots are posterior means under this known model. Watch one point to see how far the estimate is from the original.',
          '绿点是已知模型下的后验均值。跟踪一个点，比较估计与原始位置的距离。',
        )}
      </Hint>
    </>
  );
}
export function Directions({ a, b, r, stage, t, pick, inspect }: Display) {
  const q = r.points!.at(-1)!,
    rows = r.points!.slice(0, -1);
  const selected = between(pick, 0, 5),
    p = rows[selected]!;
  const X = (x: number) => pixel(180 + 142 * x),
    Y = (y: number) => pixel(178 - 142 * y);
  const score = (i: number) => q.x * rows[i]!.x + q.y * rows[i]!.y;
  return (
    <>
      <div className="xl-bar">
        <strong>
          {t('Query', '查询')} · {a}°
        </strong>
        <b>k = {b}</b>
      </div>
      <Chart
        label={t('Ranked by cosine', '按余弦排序') + ' ' + rows.map((p) => p.label).join(' → ')}
      >
        <path d="M18 178H341M180 15V341" stroke="#5686b5" strokeWidth="1.6" />
        <circle
          cx="180"
          cy="178"
          r="142"
          stroke="#6e9ec8"
          strokeWidth="2"
          strokeDasharray="6 6"
          fill="#1a79b817"
        />
        {rows.map((v, i) => (
          <g key={v.label}>
            <path
              d={`M180 178L${X(v.x)} ${Y(v.y)}`}
              stroke={selected === i ? gold : i < b ? mint : '#4f8db4'}
              strokeWidth={selected === i ? 4 : 2}
            />
            <Orb x={X(v.x)} y={Y(v.y)} active={i === selected} c={i < b ? 3 : 0} r={6} />
            <text
              fontSize="20"
              x={X(v.x * 1.16)}
              y={Y(v.y * 1.16) + 6}
              textAnchor="middle"
              fill="#e3f4ff"
            >
              {v.label}
            </text>
            <Node
              x={502}
              y={44 + i * 53}
              w={258}
              h={42}
              active={selected === i}
              c={selected === i ? 2 : i < b ? 3 : 0}
              dim={i >= b && selected !== i}
              s={21}
            >
              {i + 1} · {v.label} · {m(score(i), 4)}
            </Node>
          </g>
        ))}
        <Arrow path={`M180 178L${X(q.x)} ${Y(q.y)}`} on={stage >= 1} c={1} weight={6} />
        {stage >= 2 && (
          <path
            d={`M${X(q.x)} ${Y(q.y)}L${X(p.x)} ${Y(p.y)}`}
            stroke={blue}
            strokeDasharray="4 5"
            strokeWidth="2"
          />
        )}
      </Chart>
      <Pick
        name={t('Inspect rank', '查看名次')}
        value={selected + 1}
        n={6}
        min={1}
        go={(v) => inspect(v - 1)}
      />
      <Hint stage={stage} work={pt(q) + ' · ' + pt(p) + ' ≈ ' + m(score(selected), 4)}>
        {t(
          'Every arrow has length one. The circle shows all possible directions for the query.',
          '每个箭头的长度都是 1。圆周表示查询的所有可能方向。',
        )}
        {t(
          'The purple arrow is your query. Rotate it towards a candidate to increase that cosine.',
          '紫色箭头是查询。把它转向某个候选，余弦值就会上升。',
        )}
        {t(
          'Multiply coordinates and add. A right angle gives zero, opposite directions give −1.',
          '对应坐标相乘再求和。直角对应零，反向对应 −1。',
        )}
        {t(
          'The first k rows are returned. Moving k can change the returned set without moving the closest vector.',
          '只返回前 k 项。改变 k 可以改变结果集，而最近的向量可能保持不变。',
        )}
      </Hint>
    </>
  );
}
