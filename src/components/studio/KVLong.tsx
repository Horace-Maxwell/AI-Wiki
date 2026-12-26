import { useState } from 'react';
import { RotateCcw } from 'lucide-react';
import { hybridCount, poolingWindow } from '../../lib/paper-lab';
import { formatNumber as fmt } from '../../lib/kv-lab';
import { Switches, pct, VisualBar } from './StudioSteps';

function WeightedBlock({ zh }: { zh: boolean }) {
  const [index, show] = useState(0);
  const [last, score] = useState(2);
  const { values, weights, start, output } = poolingWindow(index, last);
  return (
    <div className="studio-stack kv-pooling">
      <p>
        {zh
          ? '把 16 个词元排成四组。一个内部条目从相邻两组中取数。换到下一个条目，窗口只向右挪 4 格。'
          : 'Split 16 tokens into four groups. Each interior entry draws from two adjacent groups. Select the next entry and the window moves just four places.'}
      </p>
      <Switches
        label={zh ? '切换条目' : 'Choose entry'}
        index={index}
        change={show}
        items={[2, 3, 4].map((i) => (zh ? '条目 ' : 'Entry ') + i)}
      />
      <div className="kv-window" aria-hidden="true">
        {Array.from({ length: 16 }, (_, i) => (
          <span key={i} data-on={i < start || i >= start + 8 ? 0 : i < start + 4 ? 1 : 2}>
            {i + 1}
          </span>
        ))}
      </div>
      <label className="kv-slider">
        {zh ? '最后一个位置的分数' : 'Last position’s score'}
        <output>{last}</output>
        <input
          type="range"
          value={last}
          min={-4}
          max={6}
          step={0.5}
          onChange={(e) => score(+e.target.value)}
        />
      </label>
      <div className="kv-dots">
        {values.map((v, i) => (
          <div key={i}>
            <span>
              {zh ? '位置' : 'Pos.'} {start + i + 1}
            </span>
            <b>{v}</b>
            <VisualBar warm={i >= 4} fraction={weights[i]!} />
            <strong>{pct(weights[i]!)}</strong>
          </div>
        ))}
      </div>
      <p aria-live="polite">
        <b>
          {zh ? '压缩值' : 'Pooled value'} ≈ {fmt(output)}
        </b>{' '}
        ·{' '}
        {zh
          ? '每个值乘下面的比重，再相加。把所有分数调回 0，会得到普通平均。'
          : 'Multiply each value by the weight beneath it and sum. At score zero all eight weights match and you get the ordinary mean.'}
      </p>
      <p>
        {zh
          ? '这里只看论文式 12 中的一个通道，用自拟数值演示。两种颜色代表两组不同的投影。同一词元换到另一组时数值可以变。真实模型为不同通道学习不同的分数，之后还要处理归一化和位置。'
          : 'This illustrates one channel of Eq. 12 with invented numbers. Each color uses a different projection, so the same token can have different values. The model learns scores per channel and still applies normalization and position operations.'}
      </p>
    </div>
  );
}

export function LongPanel({ zh }: { zh: boolean }) {
  const [pro, model] = useState(0);
  const [power, setPower] = useState(15);
  const [kind, branch] = useState(0);
  const prefix = 2 ** power;
  const { short, heavy, limit, recent, selected } = hybridCount(prefix, !!pro);
  const [stored, used, ratio] = kind
    ? ([heavy, heavy, 128] as const)
    : ([short, selected, 4] as const);
  const t = (english: string, chinese: string) => (zh ? chinese : english);
  return (
    <>
      <div className="studio-split kv-long">
        <div className="studio-stack">
          <h2>{t('How much history reaches one query?', '一次查询要读多少历史？')}</h2>
          <p>
            {t(
              'A new token arrives. Compare one compressed sparse layer (CSA) with one heavily compressed layer (HCA) in DeepSeek-V4.',
              '新来了一个词元。对比 DeepSeek-V4 的一层压缩稀疏注意力（CSA）和一层重度压缩注意力（HCA）。',
            )}
          </p>
          <div className="kv-options">
            <div className="studio-row">
              <Switches
                label={t('Model', '模型')}
                items={['Flash', 'Pro']}
                index={pro}
                change={model}
              />
              <Switches
                label={t('Layer', '层类型')}
                items={['CSA', 'HCA']}
                index={kind}
                change={branch}
              />
            </div>
            <label className="kv-slider">
              {t('Previous tokens', '前文词元数')}
              <output>{fmt(prefix)}</output>
              <input
                type="range"
                min="7"
                max="19"
                value={power}
                aria-valuetext={fmt(prefix)}
                onChange={(e) => setPower(+e.target.value)}
              />
            </label>
          </div>
          <div className="kv-long-flow">
            <div>
              <span>{t('Prefix', '前文')}</span>
              <b>{fmt(prefix)}</b>
            </div>
            <span>÷ {ratio} →</span>
            <div>
              <span>{t('Compressed', '压缩后')}</span>
              <b>{fmt(stored)}</b>
            </div>
            <span>{kind ? t('All', '全选') : t('Top', '取前') + ' ' + fmt(limit)} →</span>
            <div>
              <span>{t('Read', '选中')}</span>
              <b>{fmt(used)}</b>
            </div>
          </div>
          <p>
            {kind
              ? t(
                  'HCA creates one entry per 128 tokens. Every completed entry stays in view. Double the prefix and the number read doubles.',
                  'HCA 每 128 个词元生成一条记录。查询会读取所有已完成的记录。前文翻倍，读取量也跟着翻倍。',
                )
              : t(
                  'CSA creates one entry every four tokens. Turn the length up past ' +
                    fmt(limit * 4) +
                    '. Storage keeps growing after the main read has hit its limit.',
                  'CSA 每 4 个词元生成一条记录。把长度调到 ' +
                    fmt(limit * 4) +
                    ' 以上，主注意力读到的压缩条目数已封顶，保存的条目数还在增长。',
                )}
          </p>
        </div>
        <aside className="studio-stack">
          <h3>{t('One query, one layer', '一次查询，一层注意力')}</h3>
          <div aria-live="polite">
            <output className="kv-total">
              {fmt(used + recent)} {t('entries', '条')}
            </output>
            <div className="kv-strip" aria-hidden="true">
              <span style={{ width: pctExact(used / (used + recent)) }} />
            </div>
            <div className="kv-legend">
              <b>
                {fmt(used)} {t('compressed', '条压缩记录')}
              </b>
              <b>
                + {recent} {t('local', '条局部记录')}
              </b>
            </div>
          </div>
          <p>
            {t(
              'Both layers also read the most recent 128 uncompressed positions, including the current one. The two views can cover the same tokens.',
              '两类层都会额外读最近 128 个未压缩的位置，包含当前位置。两路信息可能涉及同一批词元。',
            )}
          </p>
          <div className="kv-tally">
            {[selected, heavy].map((u, i) => (
              <div key={i}>
                <b>{i ? 'HCA' : 'CSA'}</b>
                <VisualBar fraction={(u + recent) / (Math.max(heavy, selected) + recent)} />
                <span>{fmt(u + recent)}</span>
              </div>
            ))}
          </div>
          <button
            className="studio-action"
            onClick={() => {
              model(0);
              branch(0);
              setPower(15);
            }}
          >
            <RotateCcw size={16} />
            {t('Reset comparison', '重置对比')}
          </button>
        </aside>
      </div>
      <details className="studio-detail kv-options">
        <summary>
          {t(
            'How can eight positions become one entry every four steps?',
            '为什么一次读 8 个位置，却每 4 步存一条？',
          )}
        </summary>
        <WeightedBlock zh={zh} />
      </details>
      <p className="studio-takeaway">
        {t(
          'The prefix ends on a block boundary. These are counts of KV entries presented to core attention in separate layers. The comparison excludes indexer work, temporary buffers, data types and hardware timing.',
          '前文恰好停在块边界上。这里分别统计两种层送入主注意力的键值条目数，未计索引器开销、临时缓冲、数据类型或硬件耗时。',
        )}
      </p>
    </>
  );
}
const pctExact = (p: number) => (p * 100).toFixed(4) + '%';
