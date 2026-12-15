import { useState } from 'react';
import type { Locale } from '../../lib/types';
import '../../styles/lessons.css';

type Verdict = 'true' | 'false' | 'open';
const cards: { zh: [string, string]; en: [string, string]; is: Verdict }[] = [
  {
    zh: ['17 × 24 = 398。', '17 × 24 = 408。算一遍就知道，可以让 Python 来算。'],
    en: ['17 × 24 = 398.', '17 × 24 = 408. Work it out, or let Python do it.'],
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
      '有三个：st-r-awbe-r-r-y。模型看到的是 token，不是字母。',
    ],
    en: [
      'The word “strawberry” has two letter r’s.',
      'It has three: st-r-awbe-r-r-y. A model sees tokens, not letters.',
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

/** Five equally confident sentences. Which ones hold up? */
export default function TruthGame({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [answers, setAnswers] = useState<(Verdict | undefined)[]>(cards.map(() => undefined));
  const names: Record<Verdict, string> = zh
    ? { true: '对', false: '错', open: '光看这句判断不了' }
    : { true: 'True', false: 'False', open: 'Cannot tell from this' };
  const done = answers.filter(Boolean).length;
  const right = answers.filter((a, i) => a === cards[i]!.is).length;
  return (
    <div className="knob">
      {cards.map((card, i) => {
        const [text, why] = card[locale];
        return (
          <fieldset key={i} className="quiz">
            <legend>{text}</legend>
            <div className="pycell-bar">
              {(Object.keys(names) as Verdict[]).map((v) => (
                <button
                  key={v}
                  type="button"
                  disabled={Boolean(answers[i])}
                  className={
                    answers[i] && v === card.is ? 'is-right' : answers[i] === v ? 'is-wrong' : ''
                  }
                  onClick={() => setAnswers(answers.map((a, j) => (i === j ? v : a)))}
                >
                  {names[v]}
                </button>
              ))}
            </div>
            <p role="status">{answers[i] && `${answers[i] === card.is ? '✓' : '✗'} ${why}`}</p>
          </fieldset>
        );
      })}
      <p className="knob-score">
        {zh ? `答了 ${done} 题，对 ${right} 题。` : `${done} answered, ${right} correct.`}
      </p>
    </div>
  );
}
