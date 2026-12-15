import { useState } from 'react';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';

/** Find the best page by dot product, paste it in, then answer. */
export default function RagSteps({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const pages = zh
    ? [
        ['营业时间', '周一到周五 10:00 到 20:00，周末到 22:00。', [5, 0, 0]],
        ['价格', '柠檬水 6 元，可乐 5 元，茶 4 元。', [0, 5, 1]],
        ['配料', '柠檬水：水、柠檬、糖。茶里没有糖。', [0, 1, 5]],
      ]
    : [
        ['Opening hours', 'Monday to Friday 10:00 to 20:00, weekends until 22:00.', [5, 0, 0]],
        ['Prices', 'Lemonade $6, cola $5, tea $4.', [0, 5, 1]],
        ['Ingredients', 'Lemonade: water, lemon, sugar. No sugar in the tea.', [0, 1, 5]],
      ];
  const questions = zh
    ? [
        ['周六几点关门？', [3, 0, 0], '周六 22:00 关门。（来自：营业时间）'],
        ['茶多少钱？', [0, 3, 1], '茶 4 元。（来自：价格）'],
        ['茶里有糖吗？', [0, 0, 3], '茶里没有糖。（来自：配料）'],
      ]
    : [
        [
          'When do you close on Saturday?',
          [3, 0, 0],
          'At 22:00 on Saturday. (From: Opening hours)',
        ],
        ['How much is the tea?', [0, 3, 1], 'Tea is $4. (From: Prices)'],
        ['Is there sugar in the tea?', [0, 0, 3], 'No sugar in the tea. (From: Ingredients)'],
      ];
  const [pick, setPick] = useState(0);
  const [step, setStep] = useState(0);
  const [text, wants, answer] = questions[pick] as [string, number[], string];
  const rows = (pages as [string, string, number[]][]).map(([name, body, about]) => ({
    name,
    body,
    about,
    score: about.reduce((s, v, i) => s + v * wants[i]!, 0),
  }));
  const best = rows.reduce((a, b) => (b.score > a.score ? b : a));
  const buttons = zh
    ? ['1. 给每页打分', '2. 贴进最像的一页', '3. 回答']
    : ['1. Score each page', '2. Paste in the best page', '3. Answer'];
  return (
    <div className="knob">
      <Choice
        name={zh ? '选一个问题' : 'Choose a question'}
        options={questions.map((q, i) => [i, q[0] as string] as const)}
        value={pick}
        onChange={(i) => {
          setPick(i);
          setStep(0);
        }}
      />
      <table>
        <thead>
          <tr>
            <th>{zh ? '资料页' : 'Page'}</th>
            <th>{zh ? '页的数' : 'Page numbers'}</th>
            <th>
              {zh ? '和问题' : 'Dot product with'} [{wants.join(', ')}] {zh ? '的点积' : ''}
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.name} className={step > 0 && r === best ? 'is-on' : ''}>
              <td>{r.name}</td>
              <td>[{r.about.join(', ')}]</td>
              <td>{step > 0 ? show(r.score) : '?'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="knob-raw">
        {step > 1
          ? `${zh ? '资料：' : 'Page: '}${best.body}\n${zh ? '问题：' : 'Question: '}${text}${step > 2 ? `\n${zh ? '回答：' : 'Answer: '}${answer}` : ''}`
          : `${zh ? '问题：' : 'Question: '}${text}`}
      </div>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={step === 3}
          onClick={() => setStep(step + 1)}
        >
          {buttons[Math.min(step, 2)]}
        </button>
        <button type="button" disabled={step === 0} onClick={() => setStep(0)}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <p className="is-muted">
        {zh
          ? '为了能手算，这里每页只用 3 个数，回答也是写好的示范。'
          : 'To keep the sums small, each page has only 3 numbers here, and the answers were written for this lesson.'}
      </p>
    </div>
  );
}
