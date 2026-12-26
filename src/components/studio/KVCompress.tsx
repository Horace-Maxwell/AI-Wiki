import { useState } from 'react';
import { ArrowDown } from 'lucide-react';
import { affineQuantize, latentCheck } from '../../lib/kv-lab';
import { Switches, fine } from './StudioSteps';

const vector = (a: number[]) => '[ ' + a.map(fine).join(', ') + ' ]';
function Latent({ zh }: { zh: boolean }) {
  const [a, first] = useState(1),
    [b, second] = useState(-0.5);
  const { latent, U, V, q, k, v, compressed, direct, absorbed } = latentCheck(a, b);
  return (
    <>
      <div className="studio-split">
        <div className="studio-stack">
          <h2>{zh ? '保留两个数，展开两条向量' : 'Store two numbers, recover two vectors'}</h2>
          <div className="kv-latent">
            <strong>c = {vector(latent)}</strong>
            <div>
              <span>
                <ArrowDown />
                {zh ? '用 U 展开' : 'Project with U'}
                <b>K = {vector(k)}</b>
              </span>
              <span>
                <ArrowDown />
                {zh ? '用 V 的矩阵展开' : 'Value projection'}
                <b>V = {vector(v)}</b>
              </span>
            </div>
          </div>
          <label className="studio-slider">
            c₁{' '}
            <input
              type="range"
              min="-2"
              max="2"
              step=".125"
              value={a}
              onChange={(e) => first(+e.target.value)}
            />
            <output>{a}</output>
          </label>
          <label className="studio-slider">
            c₂{' '}
            <input
              type="range"
              min="-2"
              max="2"
              step=".125"
              value={b}
              onChange={(e) => second(+e.target.value)}
            />
            <output>{b}</output>
          </label>
          <details className="studio-detail">
            <summary>
              {zh ? '查看两张固定的投影矩阵' : 'Show both fixed projection matrices'}
            </summary>
            <div className="studio-grid">
              {[U, V].map((m, i) => (
                <div key={i}>
                  <b>{i ? 'V' : 'K'}</b>
                  {m.map((r, j) => (
                    <div key={j}>
                      <code>{vector(r)}</code>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </details>
        </div>
        <aside className="studio-stack">
          <h2>{zh ? '能省掉一次展开吗？' : 'Can we skip expanding the key?'}</h2>
          <p>
            {zh
              ? '先把 c 展开成 K，再让查询 q 和它点乘。另一条路把矩阵提前挪到查询那边，直接和 c 点乘。'
              : 'Expand c into a key K and take its dot product with q. Or move the matrix onto the query and use the short vector c directly.'}
          </p>
          <code>
            q = {vector(q)}
            <br />
            Uᵀq = {vector(compressed)}
          </code>
          <dl className="studio-values">
            <div>
              <dt>qᵀ(Uc)</dt>
              <dd>{fine(direct)}</dd>
            </div>
            <div>
              <dt>(Uᵀq)ᵀc</dt>
              <dd>{fine(absorbed)}</dd>
            </div>
          </dl>
          <small>
            {zh
              ? '这里只算一个头的内容分数，还没做缩放、加入位置或计算 softmax。'
              : 'One head’s content score before scaling, position or softmax.'}
          </small>
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? '这条等式依赖矩阵乘法的结合律。这里从一开始就用两个数生成 K 和 V，不能由此断定任意八个数都能无损压成两个。DeepSeek 的 MLA 还要另存携带旋转位置的键。'
          : 'Matrix multiplication is associative. Our K and V were built from two numbers to begin with. Eight arbitrary numbers may contain more information. DeepSeek’s MLA also stores a separate key carrying rotary position information.'}
      </p>
    </>
  );
}
function Rounding({ zh }: { zh: boolean }) {
  const [bits, change] = useState(0);
  const [last, edit] = useState(3);
  const items = [
    -0.5,
    0.125,
    -0.1875,
    0.3,
    0.16,
    0.62,
    0.08,
    -0.2,
    0.01,
    0.5,
    0.4,
    -0.04,
    0.125,
    0.9,
    0.1,
    last,
  ];
  const depth = [2, 4, 8][bits]!;
  const { error, indices, recovered, low, scale, bytes } = affineQuantize(items, depth);
  const x = (n: number) => 15 + ((n - low) / (last - low)) * 625;
  return (
    <>
      <div className="studio-split">
        <div className="studio-stack">
          <h2>{zh ? '把 16 个数吸到最近的刻度' : 'Snap 16 numbers to a grid'}</h2>
          <div className="kv-key">
            <span>{zh ? '原值' : 'Original'}</span>
            <span>{zh ? '还原值' : 'Recovered'}</span>
          </div>
          <svg
            viewBox="0 0 655 262"
            role="img"
            aria-label={
              zh
                ? '每行连接给定数和量化后的数'
                : 'Each row connects one number to its nearest quantization level'
            }
          >
            {Array.from({ length: 2 ** Math.min(depth, 4) }, (_, i) => {
              const a = 15 + (625 * i) / (2 ** Math.min(depth, 4) - 1);
              return (
                <line
                  key={i}
                  x1={a}
                  x2={a}
                  y1="3"
                  y2="258"
                  stroke="var(--line-strong)"
                  opacity=".6"
                />
              );
            })}
            {items.map((n, i) => (
              <g key={i} transform={`translate(0 ${i * 16 + 10})`}>
                <path d={`M${x(n)} 0H${x(recovered[i]!)}`} stroke="var(--muted)" strokeWidth="2" />
                <circle cx={x(n)} r="5" fill="var(--blue)" />
                <circle
                  cx={x(recovered[i]!)}
                  r="5.5"
                  strokeWidth="3"
                  stroke="var(--orange)"
                  fill="none"
                />
              </g>
            ))}
          </svg>
          <label className="studio-slider">
            {zh ? '最大值' : 'Largest value'}
            <input
              type="range"
              min="1"
              max="10"
              step=".25"
              value={last}
              onChange={(e) => edit(+e.target.value)}
            />
            <output>{last}</output>
          </label>
          <small>
            {zh
              ? '改变最后一个数，前 15 个原值保持不变。8 位时只画每隔 17 个刻度的参考线。'
              : 'Only the last value changes. At eight bits the chart draws every seventeenth grid line.'}
          </small>
        </div>
        <aside className="studio-stack">
          <h2>{zh ? '舍入的代价' : 'The cost of rounding'}</h2>
          <Switches
            items={['2 bit', '4 bit', '8 bit']}
            label={zh ? '每个索引的位数' : 'Bits per code'}
            index={bits}
            change={change}
          />
          <dl className="studio-values">
            <div>
              <dt>{zh ? '可用刻度' : 'Levels'}</dt>
              <dd>{2 ** depth}</dd>
            </div>
            <div>
              <dt>{zh ? '相邻刻度差' : 'Step size'}</dt>
              <dd>{fine(scale)}</dd>
            </div>
            <div>
              <dt>{zh ? '最大绝对误差' : 'Max absolute error'}</dt>
              <dd>{fine(error)}</dd>
            </div>
            <div>
              <dt>{zh ? '索引与两个浮点数' : 'Codes + two floats'}</dt>
              <dd>
                {bytes - 8} + 8 = {bytes} B
              </dd>
            </div>
          </dl>
          <code>
            {fine(items[1]!)} → {indices[1]} → {fine(low)} + {indices[1]} × {fine(scale)} ≈{' '}
            {fine(recovered[1]!)}
          </code>
          <small>
            {zh
              ? '原来用 16 个 32 位数，合计 64 字节。这里按紧密打包计数，最小值和步长各占 4 字节。误差计算使用双精度。'
              : 'Sixteen 32-bit floats take 64 bytes. We count tightly packed codes plus four bytes each for minimum and step. Error is computed in double precision.'}
          </small>
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? '一个离群值就能拉宽整组刻度。这里演示单组均匀量化。KIVI 进一步区分键和值的分组方向，并保留一段高精度缓存。'
          : 'One outlier can stretch the whole grid. This is one group with uniform quantization. KIVI groups keys and values along different axes and keeps a recent high-precision region.'}
      </p>
    </>
  );
}

export function CompressPanel({ zh }: { zh: boolean }) {
  const [mode, choose] = useState(0);
  return (
    <>
      <div className="studio-tools">
        <Switches
          items={
            zh
              ? ['低秩表示 · MLA', '更少位数 · 量化']
              : ['Low rank · MLA', 'Fewer bits · Quantization']
          }
          index={mode}
          change={choose}
          label={zh ? '压缩方式' : 'Compression method'}
        />
      </div>
      {!mode ? <Latent zh={zh} /> : <Rounding zh={zh} />}
    </>
  );
}
