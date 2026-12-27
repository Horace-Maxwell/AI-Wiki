import { followAttention } from './training-lens';
import { ArrowRight, ChevronDown } from 'lucide-react';
import { attentionCredit } from '../../lib/attention-credit';
import { SIZE, HEADS } from '../../lib/tiny-gpt';
import { probability } from '../../lib/worked';
import { MathLine, numberTex as n } from './MathLine';
import { pct } from './StudioSteps';
import type { Inspection } from './TrainData';
import '../../styles/attention-credit.css';

const show = (x: number) =>
  x === 0 ? '0' : Math.abs(x) < 0.001 ? x.toExponential(1) : String(Number(x.toFixed(4)));
const signed = (x: number) => (x > 0 ? '+' : '') + show(x);

export function AttentionCredit({ view }: { view: Inspection }) {
  const { exp, zh, pos, sentence, lens, patch, held } = view;
  const { model, data } = exp.run;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const { head, dim, key } = lens;
  const res = attentionCredit(model, sentence, pos, head, dim);
  const j = Math.min(key, pos),
    f = res.paths[j]!;
  const top = Math.max(
    ...res.paths.flatMap((p) => [Math.abs(p.dq), Math.abs(p.dk), Math.abs(p.dv)]),
  );
  const token = (id: number) => data.vocab[id]!;
  const a = token(sentence[pos]!),
    b = token(f.id);
  const roles = [
    [
      t('Query', '查询'),
      'Q',
      f.dq,
      t(
        'Add these contributions over all keys to get the query gradient.',
        '把各个键的贡献相加，得到查询的梯度。',
      ),
    ],
    [
      t('Key', '键'),
      'K',
      f.dk,
      t(
        'This key affects the match. A change in one score can move every share in the row.',
        '键控制匹配分数。改变一个分数，整行的权重都可能变化。',
      ),
    ],
    [
      t('Value', '值'),
      'V',
      f.dv,
      t(
        'This value has a direct path. Its share multiplies the incoming gradient.',
        '值有一条直达输出的路径。把上游梯度乘以这个位置的权重即可。',
      ),
    ],
  ] as const;
  const T = String.raw;
  return (
    <section className="ac" aria-labelledby="ac-title">
      <header>
        <h2 id="ac-title" tabIndex={-1}>
          {t('Trace one prediction back to Q, K and V', '从一次预测往回追到 Q、K、V')}
        </h2>
        <button
          className="ac-forward"
          type="button"
          onClick={() => followAttention(view.go, 'forward')}
        >
          {t('See the forward pass', '看前向计算')}
          <ArrowRight size={16} />
        </button>
      </header>
      <p>
        {t(
          `After “${a}”, the model gave the actual next token “${token(res.target)}” a probability of ${pct(res.prediction)}. Follow this one loss backward. It is measured before averaging over the batch.`,
          `读到 “${a}” 后，模型把 ${pct(res.prediction)} 的概率给了实际出现的 “${token(res.target)}”。从这一次预测的损失往回走。这里还没有对整批数据取平均。`,
        )}
      </p>
      {held && (
        <p className="ac-held">
          {t(
            'Held-out example. This diagnostic does not enter training.',
            '这是验证样本。这里算出的梯度不会参与训练。',
          )}
        </p>
      )}
      <div className="ac-controls">
        <div role="group" aria-label={t('Backward head', '反向追踪的头')}>
          {Array.from({ length: HEADS }, (_, h) => (
            <button
              key={h}
              type="button"
              aria-pressed={h === head}
              onClick={() => patch({ head: h })}
            >
              {zh ? '头' : 'Head'} {h + 1}
            </button>
          ))}
        </div>
        <div role="group" aria-label={t('Backward coordinate', '反向追踪的分量')}>
          <span>{zh ? '分量' : 'Axis'}</span>
          {Array.from({ length: SIZE }, (_, d) => (
            <button
              key={d}
              type="button"
              aria-pressed={d === dim}
              onClick={() => patch({ dim: d })}
            >
              {d + 1}
            </button>
          ))}
        </div>
      </div>
      <div className="ac-chart">
        <div className="ac-lead">
          <span>
            {t('Loss', '损失')} <b>{show(res.loss)}</b>
          </span>
          <ArrowRight size={21} aria-hidden="true" />
          <span>
            {t('Head output slope', '头输出的梯度')} <b>{signed(res.incoming)}</b>
          </span>
        </div>
        <div
          className="ac-grid"
          role="group"
          aria-label={t('Source of the gradient', '梯度来自哪个位置')}
        >
          <div className="ac-columns">
            <span>{t('Word', '词元')}</span>
            <span>{t('Q part', 'Q 分项')}</span>
            <span>{t('K slope', 'K 梯度')}</span>
            <span>{t('V slope', 'V 梯度')}</span>
          </div>
          {res.paths.map((item, x) => (
            <button
              key={x}
              type="button"
              className="ac-path"
              aria-pressed={x === j}
              onClick={() => patch({ key: x })}
            >
              <span>
                <small>{x}</small> {token(item.id)}
              </span>
              {[item.dq, item.dk, item.dv].map((v, y) => (
                <span key={y}>
                  <i aria-hidden="true">
                    <i
                      data-side={v < 0 ? 'left' : 'right'}
                      style={{ width: (50 * Math.abs(v)) / (top || 1) + '%' }}
                    />
                  </i>
                  <b>{signed(v)}</b>
                </span>
              ))}
            </button>
          ))}
        </div>
        <div className="ac-total">
          {t('Sum of Q parts', 'Q 分项之和')} <b>{signed(res.qGrad)}</b>
          <span>
            {t(
              'Negative terms point left, positive terms right. For Q, the sum determines the slope.',
              '负的项向左，正的项向右。Q 的梯度要看各项的总和。',
            )}
          </span>
        </div>
      </div>
      <p>
        {res.paths.length === 1
          ? t(
              'At the first position the only key gets 100%. Its weight cannot change. Only the value path can pass a gradient here.',
              '第一个位置只有一个键，权重始终为 100%。这里仅有值这条路径能传回梯度。',
            )
          : t(
              `Select a row to inspect how “${a}” reads a source. The gradient of Q is a sum because the same query was compared with every visible key. These are vector entries before updating the projection weights.`,
              `点一行，查看 “${a}” 读取信息时，梯度怎样返回。一个查询跟所有可见键都做过比较，所以 Q 的梯度要把各行贡献加起来。这里看的是向量分量，还没有更新投影权重。`,
            )}
      </p>
      <details
        open={!!lens.creditMath}
        onToggle={(e) => {
          if (e.currentTarget.open !== !!lens.creditMath)
            patch({ creditMath: e.currentTarget.open });
        }}
      >
        <summary>
          {t(`Work through the path to “${b}”`, `展开通向 “${b}” 的计算`)}
          <ChevronDown size={18} />
        </summary>
        {lens.creditMath && (
          <>
            <p>
              {t(
                'Let g be the gradient at the head output, a the attention weights and s the scaled scores. A bar above a letter means the derivative of this loss with respect to it. d is the selected coordinate.',
                '用 g 表示头输出处的梯度，a 表示注意力权重，s 表示缩放后的分数。字母上方的一横表示这次损失对它的导数。d 是所选分量。',
              )}
            </p>
            <MathLine
              zh={zh}
              label={t('The weight mixes all four coordinates', '权重影响四个分量')}
              rule={T`\bar a_j=\sum_{r=1}^4 g_r v_{jr},\quad \mu=\sum_k a_k\bar a_k`}
              value={T`\bar a_{${j}}\approx${n(f.dp, 6)},\quad \mu\approx${n(res.mean, 6)}`}
            />
            <MathLine
              zh={zh}
              label={t('Softmax couples the scores', 'softmax 让各个分数相互影响')}
              rule={T`\bar s_j=a_j(\bar a_j-\mu)`}
              value={T`${probability(f.p, 5, true)}\cdot(${n(f.dp, 6)}-${n(res.mean, 6, true)})\approx${n(f.ds, 6)}`}
            />
            {roles.map(([title, sym, num, why], i) => (
              <div key={sym}>
                <MathLine
                  zh={zh}
                  label={title + ' · ' + sym}
                  rule={
                    [
                      T`\bar q_d^{[j]}=\bar s_j k_{jd}/\sqrt{4}`,
                      T`\bar k_{jd}=\bar s_j q_d/\sqrt{4}`,
                      T`\bar v_{jd}=a_jg_d`,
                    ][i]!
                  }
                  value={T`${i === 2 ? probability(f.p, 6, true) : n(f.ds, 6)}\cdot ${n([f.k, res.query, res.incoming][i]!, 6, true)}${i === 2 ? '' : '/2'}\approx ${n(num, 7)}`}
                />
                <p>{why}</p>
              </div>
            ))}
            <p>
              {t(
                'Positions count from zero. Q here is a contribution from one key, K and V are for this one prediction. All three share a single bar scale. The model computes all entries before rounding.',
                '位置从 0 开始。Q 这一列是每个键的分项贡献，K 和 V 两列只针对这次预测。三列共用一个刻度，显示前才舍入。',
              )}{' '}
              <a href="https://arxiv.org/pdf/2205.14135#page=18">
                {t(
                  'Read the attention derivatives in FlashAttention, pp. 18–19',
                  '核对 FlashAttention 的反向推导，第 18–19 页',
                )}
              </a>
            </p>
          </>
        )}
      </details>
    </section>
  );
}
