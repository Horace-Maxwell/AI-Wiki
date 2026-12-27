import { withReadyControls } from '../withReadyControls';
import { useEffect, useRef, useState } from 'react';
import { ArrowRight, Pause, Play, RotateCcw, ChevronDown } from 'lucide-react';
import {
  readHead,
  tokens,
  roles,
  readCoordinate,
  writeCoordinate,
  editIndex,
  example,
  solve,
  initialLens,
  validLens,
  type Lens,
  type Role,
} from '../../lib/qkv-lens';
import type { Locale } from '../../lib/types';
import { useLocaleCarry } from './useLocaleCarry';
import { QkvMath, percent } from './QkvMath';
import { QkvPython } from './QkvPython';
import { QkvFlow, output } from './QkvFlow';
import Formula from '../lesson/Formula';
import '../../styles/qkv-lens.css';

function QkvLens({ locale }: { locale: Locale }) {
  const [v, set] = useState(initialLens);
  const [playing, play] = useState(false);
  const [quiz, openQuiz] = useState(false);
  const area = useRef<HTMLDivElement>(null);
  const edited = useRef(false);
  const arithmetic = useRef<HTMLDetailsElement>(null);
  const predictions = useRef<HTMLDetailsElement>(null);
  const zh = locale === 'zh';
  const t = (en: string, cn: string) => (zh ? cn : en);
  const { query: i, source: j, role, axis, stage, causal, scaled, challenge, answer } = v;
  const row = readHead(v)[i],
    weight = row.weights[j],
    blocked = row.scores[j] === -Infinity;
  const q = tokens[i],
    k = tokens[j];
  const roleTitles = { Q: t('Query', '查询'), K: t('Key', '键'), V: t('Value', '值') };
  const steps = [
    t('Project', '投影'),
    t('Match', '匹配'),
    t('Weight', '分配权重'),
    t('Mix', '加权求和'),
  ];
  const why = [
    t(
      'Think of a library. Q is your search, K is the label on a book, and V is what you take from it. Each word gets all three.',
      '想象你去图书馆。Q 是你要找什么，K 是书脊上的标签，V 是你从书里读到的内容。每个词都有这三种向量。',
    ),
    t(
      `Multiply matching entries and add. “${q}” and “${k}” score ${row.dots[j]} before scaling and masking. Left of center means negative.`,
      `对应位置的数相乘再相加。“${q}” 与 “${k}” 的点积为 ${row.dots[j]}，还没缩放和遮挡。向左的条表示负数。`,
    ),
    blocked
      ? t(
          `“${k}” is in the future of “${q}”. Its score becomes −∞ before softmax. It gets exactly zero weight.`,
          `“${k}” 在 “${q}” 后面。做 softmax 前把它的分数改为 −∞，权重就恰好为零。`,
        )
      : t(
          `Softmax splits 100% among visible words. “${k}” gets ${percent(weight)} of the row for “${q}”. The yellow bars show those shares.`,
          `softmax 把 100% 分给可见的词。“${q}” 这一行里，“${k}” 分到 ${percent(weight)}。黄色条越长，份额越大。`,
        ),
    t(
      `Multiply each V by its share, then add the vectors. “${k}” contributes ${output(row.terms[j])} to the result for “${q}”.`,
      `每个 V 乘以自己的权重，再把得到的向量相加。“${k}” 为 “${q}” 的结果贡献了 ${output(row.terms[j])}。`,
    ),
  ];
  const formulas = [
    String.raw`Q=XW_Q,\quad K=XW_K,\quad V=XW_V`,
    String.raw`q_{${i + 1}}\cdot k_{${j + 1}}=${row.dots[j]}`,
    String.raw`a_i=\operatorname{softmax}\!\left(${scaled ? String.raw`\frac{q_iK^\top}{\sqrt{2}}` : String.raw`q_iK^\top`}${causal ? '+m_i' : ''}\right)`,
    String.raw`h_{${i + 1}}=\sum_{j=1}^4a_{${i + 1},j}v_j`,
  ];
  const n = editIndex(v),
    value = readCoordinate(v);
  const source = tokens[n],
    coord = `${role} · ${source} · ${t('coordinate', '第')} ${axis + 1}${zh ? ' 维' : ''}`;
  const precise = weight > 0 && weight < 0.0001 ? weight.toExponential(2) : weight.toFixed(4);
  const impact =
    stage === 1
      ? t(
          'The center mark is zero. The bars share one scale. Switch to Weight to see how masking and softmax turn the scores into shares.',
          '中线表示 0，四根条使用同一刻度。点「分配权重」，看掩码和 softmax 怎样把分数变成份额。',
        )
      : role !== 'Q' && blocked
        ? t(
            `This path is closed. Editing ${role} for “${k}” has no effect on “${q}” until you allow future words.`,
            `这条路被遮住了。切换到全注意力之前，改 “${k}” 的 ${role} 不会影响 “${q}”。`,
          )
        : role === 'V'
          ? t(
              `The yellow bars stay fixed. Each +1 here adds ${precise} to coordinate ${axis + 1} of the result.`,
              `黄色条保持不变。这里每增加 1，结果的第 ${axis + 1} 维就增加 ${precise}。`,
            )
          : role === 'Q'
            ? t(
                'Only this query row can change. The keys and the values stay fixed.',
                '只有当前这一行的权重可能发生变化。所有键和值都保持不变。',
              )
            : v.matrices.Q[i][axis] === 0
              ? t(
                  `This coordinate of the query is zero. It multiplies your edit by zero. Try the other coordinate.`,
                  `查询的这一维等于 0。你改的数乘上 0，点积就不变。试试另一维。`,
                )
              : t(
                  `Each +1 changes the dot product with “${q}” by ${v.matrices.Q[i][axis]}. Softmax then divides the same 100% again.`,
                  `这里每增加 1，与 “${q}” 的点积就改变 ${v.matrices.Q[i][axis]}。softmax 随后重新分配同一份 100%。`,
                );
  const preview = challenge === null ? null : readHead(example(challenge))[i]!;
  const tests = [
    t(
      'If the first number in the robot’s V goes from 0 to 3, will its yellow bar grow?',
      '把 robot 的 V 的第一个数从 0 改成 3，黄色条会变长吗？',
    ),
    t(
      'While “robot” reads causally, can changing the second number in the later key “it” from 0 to 3 affect its result?',
      '在因果模式下，把后面的 it 的 K 的第二个数从 0 改成 3，会影响 robot 的结果吗？',
    ),
    t(
      'If the last query becomes [0, 0], do all four words get equal shares?',
      '把最后一个查询改成 [0, 0] 后，四个词会平分权重吗？',
    ),
  ];
  const reasons = [
    t(
      'V carries content. The weights depend on Q and K. Watch the first number in the result change while every bar keeps its length.',
      'V 携带内容。权重由 Q 和 K 决定。看结果的第一个数变了，每根条的长度都没变。',
    ),
    t(
      'The mask blocks the future key before normalization. Switch to Full to let that key enter the competition.',
      '归一化前，掩码挡住了未来的键。切换到全注意力，它才能参与分配。',
    ),
    t(
      'Every dot product is zero. Four equal scores give four equal shares of 25%.',
      '四个点积都是 0，四个相同的分数各分到 25%。',
    ),
  ];
  function update(patch: Partial<Lens>, keep = false) {
    edited.current = true;
    play(false);
    set((old) => ({ ...old, ...patch, ...(keep ? {} : { challenge: null, answer: null }) }));
  }
  function select(r: Role, x: number) {
    update({ source: x, role: r, stage: r === 'V' ? 3 : r === 'K' ? (stage === 1 ? 1 : 2) : 0 });
  }
  useLocaleCarry(
    'qkv-flow',
    () => (edited.current ? v : null),
    (data) => {
      if (validLens(data)) {
        openQuiz(data.challenge !== null);
        update(data, true);
      }
    },
  );
  useEffect(() => {
    // Keep native disclosures opened before React attached its toggle handlers.
    if (arithmetic.current?.open) update({ detail: true }, true);
    if (predictions.current?.open) openQuiz(true);
  }, []);
  useEffect(() => {
    const root = area.current;
    if (!playing || !root) return;
    const stop = () => {
      if (document.hidden) play(false);
    };
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) play(false);
    });
    observer.observe(root);
    document.addEventListener('visibilitychange', stop);
    const timer = window.setTimeout(() => {
      if (stage === 3) play(false);
      else set((old) => ({ ...old, stage: old.stage + 1 }));
    }, 6500);
    return () => {
      observer.disconnect();
      document.removeEventListener('visibilitychange', stop);
      clearTimeout(timer);
    };
  }, [playing, stage]);
  const control = (isPlay: boolean) =>
    t(isPlay ? 'Pause walkthrough' : 'Play from step one', isPlay ? '暂停讲解' : '从第一步播放');
  return (
    <section id="qkv" aria-labelledby="qv-title" className="qv" data-pagefind-ignore>
      <div className="qv-title">
        <h2 id="qv-title">{t(`What does “${q}” read?`, `“${q}” 从哪些词里取信息？`)}</h2>
        <button
          type="button"
          className="qv-reset"
          onClick={() => {
            openQuiz(false);
            update(initialLens());
          }}
        >
          <RotateCcw size={17} />
          {t('Reset', '重置')}
        </button>
      </div>
      <p>
        {t(
          'Choose a word. Its query (Q) matches keys (K). A longer yellow bar gives that value (V) a larger share of the result.',
          '选一个词，看它的查询（Q）怎样匹配各个键（K）。黄色条越长，对应的值（V）在结果中占的份额就越大。',
        )}
      </p>
      <div className="qv-top">
        <div role="group" className="qv-tokens" aria-label={t('Query word', '提问的词')}>
          {tokens.map((word, x) => (
            <button
              lang="en"
              key={word}
              type="button"
              aria-pressed={x === i}
              onClick={() => update({ query: x })}
            >
              {word}
            </button>
          ))}
        </div>
        <div role="group" className="qv-switch" aria-label={t('Visible keys', '可见的键')}>
          {[t('Causal', '因果注意力'), t('Full', '全注意力')].map((name, x) => (
            <button
              type="button"
              key={name}
              aria-pressed={causal === (x === 0)}
              onClick={() => update({ causal: x === 0, stage: 2 })}
            >
              {name}
            </button>
          ))}
        </div>
      </div>
      <div className="qv-board" ref={area}>
        <QkvFlow v={v} zh={zh} select={select} playing={playing} />
        <div className="qv-steps" role="group" aria-label={t('Trace the computation', '逐步计算')}>
          <button
            type="button"
            title={control(playing)}
            aria-label={control(playing)}
            onClick={() => {
              if (playing) {
                play(false);
                return;
              }
              edited.current = true;
              set((old) => ({ ...old, stage: 0 }));
              play(true);
            }}
            className="qv-play"
          >
            {playing ? (
              <Pause size={18} fill="currentColor" />
            ) : (
              <Play size={18} fill="currentColor" />
            )}
          </button>
          {steps.map((label, s) => (
            <button
              key={s}
              type="button"
              className="qv-step"
              aria-pressed={s === stage}
              onClick={() => update({ stage: s }, true)}
            >
              <span>{s + 1}</span>
              {label}
            </button>
          ))}
          <button
            type="button"
            className="qv-next"
            onClick={() => update({ stage: (stage + 1) % 4 }, true)}
          >
            {stage === 3 ? t('Again', '再看一次') : t('Next', '下一步')}
            <ArrowRight size={18} />
          </button>
        </div>
        <div className="qv-explain" data-now={stage}>
          <p aria-live="polite" aria-atomic="true">
            {why[stage]}
          </p>
          <Formula tex={formulas[stage]} />
        </div>
      </div>
      <div className="qv-adjust">
        <div className="qv-select">
          <strong>{t('Change', '改一改')}</strong>
          <div className="qv-switch" role="group" aria-label={t('Vector to edit', '要改的向量')}>
            {roles.map((r) => (
              <button key={r} type="button" aria-pressed={role === r} onClick={() => select(r, j)}>
                {roleTitles[r]}
              </button>
            ))}
          </div>
        </div>
        <div className="qv-select">
          <span lang="en">{source}</span>
          <div className="qv-switch" role="group" aria-label={t('Pick a coordinate', '选一个分量')}>
            {([0, 1] as const).map((x) => (
              <button
                key={x}
                type="button"
                aria-pressed={axis === x}
                onClick={() => update({ axis: x })}
              >
                {t(`Axis ${x + 1}`, `第 ${x + 1} 维`)}
              </button>
            ))}
          </div>
        </div>
        <label className="qv-slider">
          <span className="sr-only">{coord}</span>
          <input
            aria-label={coord}
            type="range"
            min="-3"
            max="3"
            value={value}
            step=".25"
            onChange={(e) => update(writeCoordinate(v, e.currentTarget.valueAsNumber))}
          />
          <span>{value.toFixed(2)}</span>
        </label>
      </div>
      <p className="qv-tip">{impact}</p>
      <div className="sr-only" aria-live="polite">
        {q} → {k} · {percent(weight)} · {t('Result', '结果')} {output(row.out)}
      </div>
      <div className="qv-extras">
        <details
          ref={arithmetic}
          open={v.detail}
          onToggle={(e) => {
            const detail = e.currentTarget.open;
            if (detail !== v.detail) update({ detail }, true);
          }}
        >
          <summary>
            {t('Show the arithmetic', '展开每一步计算')}
            <ChevronDown size={20} />
          </summary>
          {v.detail && (
            <>
              <label className="qv-scale">
                <input
                  type="checkbox"
                  checked={scaled}
                  onChange={() => update({ scaled: !scaled, stage: 2 })}
                />
                {t(
                  'Divide scores by √2, as in scaled dot-product attention',
                  '按缩放点积注意力的做法，把点积除以 √2',
                )}
              </label>
              <p>
                {t(
                  'Each key here has two coordinates. Try turning scaling off. Large score gaps then produce a more lopsided split.',
                  '这里的键有两个分量。试着关闭缩放。分数差距大时，权重会更加偏向高分的一方。',
                )}
              </p>
              <QkvMath
                v={v}
                zh={zh}
                pick={(query, source) => update({ query, source, role: 'K', stage: 2 })}
              />
            </>
          )}
        </details>
        <details
          ref={predictions}
          className="qv-quiz"
          onToggle={(e) => {
            openQuiz(e.currentTarget.open);
            if (!e.currentTarget.open && challenge !== null)
              update({ challenge: null, answer: null });
          }}
          open={quiz}
        >
          <summary>
            {t('Predict a change', '先猜，再验证')}
            <ChevronDown size={20} />
          </summary>
          <p>
            {t(
              'Pick a question to load a fresh example. Your current edits will reset.',
              '选一道题就会载入新例子，替换刚才的改动。',
            )}
          </p>
          <div className="qv-tests">
            {[t('Change V', '改 V'), t('Look ahead', '看未来'), t('Zero query', '清零 Q')].map(
              (name, x) => (
                <button
                  key={x}
                  type="button"
                  aria-pressed={x === challenge}
                  onClick={() => update(example(x), true)}
                >
                  {name}
                </button>
              ),
            )}
          </div>
          {challenge !== null && (
            <div className="qv-answer">
              <p>{tests[challenge]}</p>
              {[true, false].map((a) => (
                <button
                  type="button"
                  key={String(a)}
                  aria-pressed={answer === a}
                  onClick={() => update({ ...solve(challenge), answer: a }, true)}
                >
                  {a ? t('Yes', '会') : t('No', '不会')}
                </button>
              ))}
              {answer !== null && (
                <p role="status">
                  <b>
                    {answer === (challenge === 2)
                      ? t('Correct. ', '答对了。')
                      : t('Check the diagram. ', '再看看图。')}
                  </b>
                  {reasons[challenge]}
                  {preview && (
                    <span className="qv-before">
                      <span>
                        {t('Selected share', '所选权重')} · {percent(preview.weights[j]!)} →{' '}
                        {percent(weight)}
                      </span>
                      <span>
                        {t('Result', '结果')} · {output(preview.out)} → {output(row.out)}
                      </span>
                    </span>
                  )}
                </p>
              )}
            </div>
          )}
        </details>
        <QkvPython locale={locale} v={v} />
      </div>
      <p className="qv-cite">
        {t(
          'One head before the output projection. Each word is one token here. These invented weights illustrate the computation. They cannot establish what a pronoun refers to.',
          '这里只看输出投影前的一个头，每个英文词当作一个词元。参数是为演示而设，不能靠这些权重判断代词实际指什么。',
        )}{' '}
        <a href="https://arxiv.org/pdf/1706.03762v5#page=4">
          {t('Vaswani et al., section 3.2', 'Vaswani 等，第 3.2 节')}
        </a>
        {' · '}
        <a href="https://aclanthology.org/N19-1357/">
          {t('On interpreting weights', '怎样理解权重的含义')}
        </a>
      </p>
      <nav
        className="qv-more"
        aria-label={t('Trace the same operations in a model', '把计算放回真实模型')}
      >
        <a href={`/${locale}/explainers/train-gpt/?step=attention`}>
          {t('Inspect a projection in Tiny GPT', '检查训练中的投影矩阵')} <ArrowRight size={17} />
        </a>
        <a href={`/${locale}/explainers/kv-cache/?step=reuse`}>
          {t('See why only K and V are cached', '为什么只缓存 K 和 V')} <ArrowRight size={17} />
        </a>
      </nav>
    </section>
  );
}

export default withReadyControls(QkvLens);
