import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { ArrowLeft, ArrowRight, Check, CircleHelp, RotateCcw, X } from 'lucide-react';
import { sales } from '../../lib/lesson-drinks';
import type { Locale } from '../../lib/types';
import './conversation.css';

type Verdict = 'true' | 'false' | 'open';
const cards: { zh: [string, string]; en: [string, string]; is: Verdict }[] = [
  {
    zh: ['17 × 24 = 398。', '17 × 24 = 408。先分别乘 20 和 4，再把两个积相加。'],
    en: ['17 × 24 = 398.', '17 × 24 = 408. Multiply by 20 and by 4 separately, then add.'],
    is: 'false',
  },
  {
    zh: ['32、43、62、74、91 的平均数是 60.4。', '总和 302，除以 5，正好是 60.4。'],
    en: ['The average of 32, 43, 62, 74 and 91 is 60.4.', 'The total is 302, and 302 ÷ 5 is 60.4.'],
    is: 'true',
  },
  {
    zh: [
      '英文单词 strawberry 里有两个字母 r。',
      '有三个。一个词元可能跨好几个字母，逐字数更可靠。',
    ],
    en: [
      'The word “strawberry” has two letter r’s.',
      'There are three. A token can span several letters. Count the characters directly.',
    ],
    is: 'false',
  },
  {
    zh: [
      '2019 年 J. Smith 的一篇论文证明，喝冷饮能提高记忆力 23%。',
      '光看这句话没法判断。有人名、有年份、有精确数字，不等于论文真的存在。要找到原文，再看它到底说了什么。',
    ],
    en: [
      'A 2019 paper by J. Smith proved that cold drinks improve memory by 23%.',
      'You cannot tell from the sentence. A name, a year and an exact number do not mean the paper exists. Find it and read what it says.',
    ],
    is: 'open',
  },
  {
    zh: ['在 Python 里，列表的第一个位置是 0。', '对。第 4 课亲手试过，再跑一行代码也能确认。'],
    en: [
      'In Python, the first position in a list is 0.',
      'Yes. You tried it in lesson 4, and one line of code confirms it.',
    ],
    is: 'true',
  },
];

/** Each illustration shows a way of checking the claim with information
 * independent of the statement's tone. The paper example is fictional. */
function Evidence({ i, zh }: { i: number; zh: boolean }) {
  if (i === 0)
    return (
      <div className="fact-grid" aria-label={zh ? '用分配律拆成两块' : 'Split 24 into 20 and 4'}>
        <i>17</i>
        <div>
          <span>× 20</span>
          <strong>{17 * 20}</strong>
        </div>
        <div>
          <span>× 4</span>
          <strong>{17 * 4}</strong>
        </div>
        <b>= {17 * 24}</b>
      </div>
    );
  if (i === 1)
    return (
      <div className="fact-days">
        {sales.map((n, j) => (
          <div key={j}>
            <span style={{ bottom: n + '%' }}>{n}</span>
            <i style={{ height: n + '%' }} />
          </div>
        ))}
        <div
          className="fact-mean"
          style={{ bottom: sales.reduce((a, b) => a + b, 0) / sales.length + '%' }}
        >
          <b>60.4</b>
        </div>
      </div>
    );
  if (i === 2)
    return (
      <div className="fact-letters">
        {[...'strawberry'].map((letter, j) => (
          <span key={j} data-hit={letter === 'r'}>
            <b>{letter}</b>
            <small>{j}</small>
          </span>
        ))}
      </div>
    );
  if (i === 3)
    return (
      <div className="fact-source">
        {(zh
          ? ['论文标题', '原文链接', '实验条件']
          : ['Paper title', 'Original source', 'Study conditions']
        ).map((item) => (
          <div key={item}>
            <CircleHelp />
            {item}
          </div>
        ))}
      </div>
    );
  return (
    <div className="fact-list">
      {['tea', 'cola', 'lemonade'].map((s, j) => (
        <span key={s}>
          <b>[{j}]</b>
          <strong>{s}</strong>
        </span>
      ))}
    </div>
  );
}

const resultLines = [
  '17 * 24  →  408',
  'sum(sold) / len(sold)  →  60.4',
  '"strawberry".count("r")  →  3',
  '',
  '["tea", "cola", "lemonade"][0]  →  "tea"',
];
const options: Verdict[] = ['true', 'false', 'open'];

function TruthGame({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [active, show] = useState(0);
  const [answers, setAnswers] = useState<(Verdict | undefined)[]>(cards.map(() => undefined));
  const [all, toggle] = useState(false);
  const names: Record<Verdict, string> = zh
    ? { true: '对', false: '错', open: '光看这句判断不了' }
    : { true: 'True', false: 'False', open: 'Cannot tell from this' };
  const done = answers.filter(Boolean).length;
  const right = answers.filter((a, i) => a === cards[i]!.is).length;
  const wrong = done - right;
  const titles = zh
    ? ['乘法', '平均数', '数字母', '论文', '下标']
    : ['Product', 'Average', 'Letters', 'Paper', 'Index'];
  const reset = (missed = false) => {
    const next = answers.map((a, i) => (missed && a === cards[i]!.is ? a : undefined));
    setAnswers(next);
    show(
      Math.max(
        0,
        next.findIndex((a) => !a),
      ),
    );
    toggle(false);
  };
  const findNext = () => {
    const next = answers.findIndex((a, i) => !a && i !== active);
    show(active < 4 ? active + 1 : Math.max(0, next));
  };
  return (
    <div className="knob conversation">
      <div className="fact-head">
        <div>
          <strong>
            {zh ? '已判断' : 'Checked'} {done} / 5
          </strong>{' '}
          <span> · {zh ? `答对 ${right} 题` : `${right} correct`}</span>
        </div>
        <button type="button" aria-pressed={all} onClick={() => toggle(!all)}>
          {all ? (zh ? '每次看一句' : 'One at a time') : zh ? '显示全部' : 'Show all'}
        </button>
      </div>
      <div
        className="fact-count"
        role="group"
        aria-label={zh ? '选择一句话' : 'Choose a statement'}
      >
        {cards.map((c, i) => {
          const result = answers[i] ? (answers[i] === c.is ? 'right' : 'wrong') : '';
          return (
            <button
              type="button"
              key={i}
              data-result={result}
              aria-pressed={active === i && !all}
              onClick={() => {
                show(i);
                toggle(false);
              }}
              aria-label={`${i + 1}. ${titles[i]}${result === 'right' ? (zh ? '，答对了' : ', correct') : result === 'wrong' ? (zh ? '，再想想' : ', review') : ''}`}
            >
              <i>{result === 'right' ? <Check /> : result === 'wrong' ? <X /> : i + 1}</i>
              <span>{titles[i]}</span>
            </button>
          );
        })}
      </div>
      {cards.map((card, i) => {
        const [statement, why] = card[locale];
        const verdict = answers[i];
        const pass = verdict === card.is;
        return (
          <fieldset key={i} className="quiz fact-card" hidden={!all && i !== active}>
            <legend>
              <span>
                {i + 1} / {cards.length}
              </span>
              {statement}
            </legend>
            <div className="pycell-bar">
              {options.map((v, j) => {
                const Icon = [Check, X, CircleHelp][j]!;
                return (
                  <button
                    key={v}
                    type="button"
                    disabled={!!verdict}
                    aria-pressed={verdict === v}
                    className={
                      verdict && v === card.is ? 'is-right' : verdict === v ? 'is-wrong' : ''
                    }
                    onClick={() => setAnswers(answers.map((a, k) => (i === k ? v : a)))}
                  >
                    <Icon />
                    {names[v]}
                  </button>
                );
              })}
            </div>
            <div role="status">
              {verdict ? (
                <div className="check-reveal">
                  <div className="fact-result" data-right={pass}>
                    <strong>
                      {pass ? (zh ? '答对了' : 'Correct') : zh ? '再看一眼' : 'Take another look'} ·{' '}
                      {names[card.is]}
                    </strong>
                    <span>{why}</span>
                  </div>
                  <Evidence i={i} zh={zh} />
                  <div className="fact-snippet">
                    {resultLines[i] ||
                      (zh
                        ? '这是一条虚构的引文，用来练习判断证据是否够用。'
                        : 'This citation was invented for the exercise. The claim still needs evidence.')}
                  </div>
                </div>
              ) : (
                <div className="fact-hint">
                  {zh
                    ? '你能用哪种方法核对这句话？选完再看证据。'
                    : 'How would you check this? Pick a verdict to see the evidence.'}
                </div>
              )}
            </div>
          </fieldset>
        );
      })}
      <div className="fact-turn">
        {!all && (
          <button type="button" onClick={() => show(active - 1)} disabled={active === 0}>
            <ArrowLeft />
            {zh ? '上一句' : 'Back'}
          </button>
        )}
        {!all && (active < 4 || done < cards.length) && (
          <button
            type="button"
            className="is-main"
            onClick={findNext}
            disabled={active === 4 && done === 4 && !answers[4]}
          >
            {active < 4 ? (zh ? '下一句' : 'Next claim') : zh ? '回到未答题' : 'Find unanswered'}
            <ArrowRight />
          </button>
        )}
        {wrong > 0 && (
          <button type="button" onClick={() => reset(true)}>
            {zh ? '重试错题' : 'Retry missed'} · {wrong}
          </button>
        )}
        <button type="button" onClick={() => reset()}>
          <RotateCcw />
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <div className="conversation-note">
        {zh
          ? '算式可以复算，字符串可以逐字查，论文得查原文。这里的结果只用来练习，不计入课后测验。'
          : 'Repeat the calculation, inspect the characters or look up the paper. These practice results stay separate from your lesson quiz.'}
      </div>
    </div>
  );
}

export default withReadyControls(TruthGame);
