import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { ShieldQuestion, Eye, EyeOff, RotateCcw } from 'lucide-react';
import { retrieveShop } from '../../lib/assistant-examples';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import Playback from './Playback';
import './shop-lesson.css';

const icons = ['hours', 'price-tag', 'tea'];
function RagSteps({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const names = zh ? ['营业时间', '价格', '配料'] : ['Opening hours', 'Prices', 'Ingredients'];
  const snippets = zh
    ? [
        ['周一到周五 10:00 到 20:00，', '周末到 22:00。'],
        ['柠檬水 6 元，可乐 5 元，', '茶 4 元。'],
        ['柠檬水含水、柠檬、糖。', '茶里没有糖。'],
      ]
    : [
        ['Monday to Friday 10:00 to 20:00, ', 'weekends until 22:00.'],
        ['Lemonade $6, cola $5, ', 'tea $4.'],
        ['Lemonade contains water, lemon and sugar. ', 'No sugar in the tea.'],
      ];
  const tasks = zh
    ? ['周六几点关门？', '茶多少钱？', '茶里有糖吗？', '茶的外送费是多少？']
    : [
        'When do you close on Saturday?',
        'How much is the tea?',
        'Is there sugar in the tea?',
        'How much is tea delivery?',
      ];
  const answers = zh
    ? ['周六 22:00 关门。', '茶 4 元。', '茶里没有糖。']
    : ['At 22:00 on Saturday.', 'Tea is $4.', 'No sugar in the tea.'];
  const labels = zh
    ? ['选问题', '1. 给每页打分', '2. 贴进最像的一页', '3. 回答']
    : ['Choose a question', '1. Score each page', '2. Paste in the best page', '3. Answer'];
  const [task, choose] = useState(1);
  const [stage, advance] = useState(0);
  const [hidden, exclude] = useState<number | null>(null);
  const [revision, stop] = useState(0);
  const { rows, best, q, hasEvidence } = retrieveShop(task, hidden);
  const shown = stage > 1 ? best?.i : undefined;
  const change = (i: number) => {
    choose(i);
    advance(0);
    stop((v) => v + 1);
    exclude(null);
  };
  const candidate = retrieveShop(task).best?.i ?? 1;
  const prompt =
    shown === undefined
      ? zh
        ? '没有分数为正的资料页。'
        : 'No available page has a positive score.'
      : snippets[shown]!.join('');
  const reply = hasEvidence
    ? answers[task]
    : zh
      ? '这些资料无法回答这个问题。'
      : 'The available pages do not answer this question.';
  const solve = stage === 3;
  const reason =
    task === 3
      ? zh
        ? '价格页和问题很像，却只写了饮料价格。它没有写外送费。'
        : 'The price page ranks highly, but it gives the price of a drink. Delivery is a separate charge with no figure in these pages.'
      : hidden !== null
        ? zh
          ? '少了这条证据，剩下的资料不够。即使仍有一页排名第一，也不能引用它来支持这个回答。'
          : 'With the evidence removed, the remaining pages are insufficient. A first-place page may still lack the answer.'
        : zh
          ? '撤掉最高分的一页，再看回答。这个例子在本地算分，答案与支持它的原句预先配好。'
          : 'Remove the top page and check the response again. The scores are calculated here. The example answers are paired with supporting phrases in advance.';
  return (
    <div className="knob shop-lab">
      <div className="shop-head">
        <Choice
          name={zh ? '选一个问题' : 'Choose a question'}
          options={tasks.slice(0, 3).map((name, i) => [i, name])}
          value={task}
          onChange={change}
        />
        <button type="button" aria-pressed={task === 3} onClick={() => change(3)}>
          <ShieldQuestion />
          {zh ? '试试外送费' : 'Try delivery'}
        </button>
      </div>
      <div className="shop-question">
        <span>{tasks[task]}</span>
        <b>q = [{q.join(', ')}]</b>
      </div>
      <div className="shop-pages">
        {rows.map(({ i, enabled, v, score, terms }) => {
          const selected = stage > 0 && best?.i === i;
          const cited = shown === i && hasEvidence;
          return (
            <div className="shop-page" key={i} data-current={selected} data-included={enabled}>
              <strong>{names[i]}</strong>
              <div className="shop-sheet">
                <img src={`/illustrations/${icons[i]}.webp`} alt="" width="320" height="320" />
                <div className="page-vector" aria-label={zh ? '页向量' : 'Page vector'}>
                  {v.map((n, j) => (
                    <div key={j}>
                      <i style={{ height: n * 16 + '%' }} />
                      <span>{n}</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="page-copy">
                {enabled ? (
                  <>
                    {snippets[i]![0]}
                    <mark data-cited={cited}>{snippets[i]![1]}</mark>
                  </>
                ) : zh ? (
                  '这一页已撤下。'
                ) : (
                  'This page is unavailable.'
                )}
              </div>
              <div className="shop-score">
                {!enabled ? (
                  zh ? (
                    '已撤下'
                  ) : (
                    'Excluded'
                  )
                ) : stage === 0 ? (
                  zh ? (
                    '得分 ?'
                  ) : (
                    'Score ?'
                  )
                ) : (
                  <>
                    <span>{terms.join(' + ')} =</span> <b>{score}</b>
                  </>
                )}
              </div>
            </div>
          );
        })}
      </div>
      <svg viewBox="0 0 960 56" className="shop-wires" aria-hidden>
        {[...rows]
          .sort((a, b) => Number(a.i === shown) - Number(b.i === shown))
          .map(({ i, enabled }) => {
            const start = [155, 480, 805][i]!;
            const d = `M${start} 0V4Q${start} 24 ${i === 0 ? start + 23 : i === 2 ? start - 23 : 480} 24H${i === 0 ? 456 : i === 2 ? 504 : 480}Q480 24 480 46V54`;
            return (
              <g key={i} data-live={i === shown}>
                {enabled && <path d={d} fill="none" strokeWidth="2.5" />}
                {i === shown && (
                  <path
                    d="M472 44L480 53L488 44"
                    strokeWidth="3"
                    fill="none"
                    strokeLinecap="round"
                  />
                )}
                {i === shown && (
                  <path
                    className="road-current"
                    pathLength={100}
                    key={stage}
                    strokeDasharray="13 110"
                    fill="none"
                    strokeWidth="3"
                    d={d}
                  />
                )}
              </g>
            );
          })}
      </svg>
      <div className="shop-response" role="status">
        <div>
          {stage === 0 ? (
            <>
              {zh
                ? '三个数依次代表营业时间、价格、配料。先猜猜哪一页得分最高。'
                : 'The numbers stand for hours, price and ingredients, in that order. Which page will score highest?'}
            </>
          ) : null}
          {stage === 1 ? (
            <>
              {zh ? '最高分' : 'Top score'} ·{' '}
              <b>{best ? names[best.i] : zh ? '没有匹配' : 'No match'}</b>
              {best && (
                <span>
                  <Formula
                    tex={
                      best.v.map((n, i) => String.raw`${n}\cdot${q[i]}`).join('+') +
                      '=' +
                      best.score
                    }
                  />
                </span>
              )}
            </>
          ) : null}
          {stage === 2 ? (
            <>
              {zh ? '放入提示词的资料' : 'Evidence in the prompt'}
              <span>{prompt}</span>
            </>
          ) : null}
          {solve ? (
            <>
              <b>{reply}</b> {hasEvidence && <span>[{names[shown!]}]</span>}
            </>
          ) : null}
        </div>
        {stage > 0 && (
          <button
            type="button"
            aria-pressed={hidden !== null}
            onClick={() => {
              stop((v) => v + 1);
              exclude(hidden === null ? candidate : null);
            }}
          >
            {hidden === null ? <EyeOff /> : <Eye />}
            {hidden === null
              ? zh
                ? '撤下最高分页'
                : 'Remove top page'
              : zh
                ? '恢复资料页'
                : 'Restore page'}
          </button>
        )}
      </div>
      <Playback
        locale={locale}
        at={stage}
        last={3}
        seek={advance}
        names={labels.map((v) => (zh ? '定位到' + v : 'Jump to ' + v))}
        nextLabel={labels[stage + 1]}
        revision={revision}
        delay={6000}
      />
      <div className="shop-foot">
        <span>
          {solve
            ? reason
            : zh
              ? '这是虚构的饮料摊。向量和示例回答由课程给出，页面排名根据点积计算。'
              : 'This is a fictional stand. The lesson supplies the vectors and replies. Dot products determine the ranking.'}
        </span>
        <button type="button" onClick={() => change(task)}>
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <details className="shop-math">
        <summary>
          {zh ? '检查每页的得分和传给模型的文字' : 'Check each dot product and read the prompt'}
        </summary>
        {rows.map((r) => (
          <div className="page-sum" key={r.i}>
            <b>{names[r.i]}</b>
            <span>
              {r.enabled ? (
                <Formula
                  tex={r.v.map((n, j) => String.raw`${n}\cdot${q[j]}`).join('+') + '=' + r.score}
                />
              ) : zh ? (
                '已撤下'
              ) : (
                'Excluded'
              )}
            </span>
          </div>
        ))}
        <div className="shop-notes">
          {stage >= 2 && (
            <div>
              {zh ? '资料' : 'Page'} · {prompt}
            </div>
          )}
          <div>
            {zh ? '问题' : 'Question'} · {tasks[task]}
          </div>
          {solve && (
            <div>
              {zh ? '示范回答' : 'Example reply'} · {reply}
            </div>
          )}
        </div>
      </details>
    </div>
  );
}

export default withReadyControls(RagSteps);
