import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber as num, texProbability, texRounded } from './Formula';
import { ChevronRight, CodeXml, MessagesSquare, PencilLine, UserRound } from 'lucide-react';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import Playback from './Playback';
import './conversation.css';

const scripts = {
  en: [
    [
      'Water',
      'At what temperature does water boil?',
      'At what temperature does ice melt? At what temperature does iron melt?',
      'Water boils at 100 °C.',
      'Pure water boils at about 100 °C near sea level. Lower air pressure at higher elevations lowers the boiling point.',
    ],
    [
      'Tea stand',
      'I sold 84 cups at $6 each. What did I make?',
      'How many cups did I sell yesterday? How many will I sell tomorrow?',
      '$504.',
      'Sales were 84 × $6 = $504. To find profit, subtract your costs.',
    ],
    [
      'Python',
      'Which Python index gets the first item?',
      'Which index gets the last item? What does a slice do?',
      'Use 0.',
      'Use items[0] for a nonempty list. An empty list has no first item.',
    ],
  ],
  zh: [
    [
      '沸点',
      '水烧开要多少度？',
      '冰多少度会化？铁多少度会熔化？',
      '水在 100 °C 沸腾。',
      '海平面附近，纯水约在 100 °C 沸腾。海拔升高，气压降低，沸点也会下降。',
    ],
    [
      '饮料摊',
      '一杯 6 元，卖了 84 杯。我挣了多少钱？',
      '昨天卖了多少杯？明天还会卖多少杯？',
      '504 元。',
      '销售额是 84 × 6 = 504 元。要算利润，还得扣掉成本。',
    ],
    [
      'Python',
      '在 Python 里用哪个下标取第一项？',
      '哪个下标取最后一项？切片有什么用？',
      '用 0。',
      '列表 items 非空时，items[0] 就是第一项。空列表没有第一项。',
    ],
  ],
} as const;

function RoleTranscript({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [view, setView] = useState(0);
  const [example, select] = useState(0);
  const [stage, setStage] = useState(0);
  const [draft, edit] = useState<string | null>(null);
  const [revision, stop] = useState(0);
  const [a, rateA] = useState(2),
    [b, rateB] = useState(1);
  const delta = a - b;
  const p = 1 / (1 + Math.exp(-delta));
  const current = scripts[locale][example]!;
  const ask = draft ?? current[1];
  const custom = ask !== current[1];
  const reply = custom ? '' : current[stage + 2]!;
  const system = zh ? '你是一个回答简短的助手。' : 'You are an assistant who gives short answers.';
  const names = zh
    ? ['只会接着写', '学过回答的例子', '又学过人的偏好']
    : ['Only continues text', 'Learned from example answers', 'Then learned what people prefer'];
  const labels = zh
    ? ['预训练', '监督微调', '偏好训练']
    : ['Pretraining', 'Fine-tuning', 'Preferences'];
  const hints = zh
    ? [
        '看看句末的问号。接着出题也能让一张习题纸读起来很顺。',
        '见过一批问答示范后，模型更可能直接作答。再想想，这句回答有没有漏掉条件？',
        [
          '两句话都提到了 100 °C。哪一句能让登山的人少走弯路？',
          '数值一样，但销售额和利润相差一笔成本。',
          '下标 0 没变。先检查列表是否为空，可以避免一次越界。',
        ][example],
      ]
    : [
        'Count the question marks. More questions would be a perfectly plausible way to continue a worksheet.',
        'After seeing worked answers, the model is more likely to give one. Can you spot a condition the reply leaves out?',
        [
          'Both replies mention 100 °C. Which one helps a climber understand a pot of water on a mountain?',
          'The number stays the same. Distinguishing sales from profit saves us from overlooking costs.',
          'The index is still 0. Checking for an empty list first would prevent an indexing error.',
        ][example],
      ];
  const show = (i: number) => {
    select(i);
    edit(null);
    stop((v) => v + 1);
  };
  const raw = zh ? '模型读到的文字' : 'The text the model reads';
  const chat = zh ? '你看到的聊天' : 'The chat you see';
  const blank = zh
    ? '等待生成。自写问题只演示输入的格式。'
    : 'Ready to generate. Custom questions show the input format only.';
  return (
    <div className="knob conversation">
      <div className="conv-switch">
        <Choice
          name={zh ? '话题' : 'Example question'}
          options={scripts[locale].map(([title], i) => [i, title])}
          value={custom ? -1 : example}
          onChange={show}
        />
        <div className="pycell-bar" role="group" aria-label={zh ? '看法' : 'View'}>
          <button type="button" aria-pressed={!view} onClick={() => setView(0)}>
            <MessagesSquare />
            {chat}
          </button>
          <button type="button" aria-pressed={!!view} onClick={() => setView(1)}>
            <CodeXml />
            {raw}
          </button>
        </div>
      </div>
      <div className="role-grid">
        <div
          className="role-phases"
          role="group"
          aria-label={zh ? '训练到哪一步' : 'How far the training went'}
        >
          {labels.map((label, i) => (
            <button
              key={i}
              type="button"
              aria-pressed={i === stage}
              onClick={() => {
                stop((v) => v + 1);
                setStage(i);
              }}
            >
              <i>{i + 1}</i>
              <span>
                <strong>{label}</strong>
                <small>{names[i]}</small>
              </span>
              <ChevronRight />
            </button>
          ))}
        </div>
        <div className="role-desk" aria-live="polite">
          {view ? (
            <div className="role-raw">
              <div>
                <b>&lt;system&gt;</b>
                {system}
                <b>&lt;/system&gt;</b>
              </div>
              <div>
                <b>&lt;user&gt;</b>
                {ask}
                <b>&lt;/user&gt;</b>
              </div>
              <div>
                <b>&lt;assistant&gt;</b>
                <span className="role-marker" aria-hidden />
                <span key={stage} className="role-sample">
                  {reply}
                </span>
              </div>
              <small>
                {custom
                  ? blank
                  : zh
                    ? '竖线左边是输入，右边是示范续写。'
                    : 'The input ends at the line. The sample completion starts on its right.'}
              </small>
            </div>
          ) : (
            <>
              <div className="role-human">
                <span>{ask || (zh ? '（空）' : '(empty)')}</span>
                <i>
                  <UserRound />
                </i>
              </div>
              <div className="role-bot">
                <img alt="" width="76" height="76" src="/illustrations/coach.webp" />
                <span key={stage} className="role-sample">
                  {reply || blank}
                </span>
              </div>
            </>
          )}
        </div>
      </div>
      <div className="conv-reason" role="status">
        {custom
          ? zh
            ? '选一个示例问题，就能比较同一个问题在三个阶段的回复。'
            : 'Select a sample question to compare its three replies.'
          : hints[stage]}
      </div>
      <Playback
        locale={locale}
        at={stage}
        last={2}
        seek={setStage}
        names={labels}
        nextLabel={labels[stage + 1]}
        delay={7000}
        revision={revision}
      />
      <details className="conv-detail">
        <summary>
          <PencilLine />
          {zh ? '试着改一句提问' : 'Edit your question'}
        </summary>
        <label>
          {zh ? '你的问题' : 'Your question'}
          <textarea
            rows={2}
            value={ask}
            maxLength={120}
            onChange={(e) => {
              edit(e.target.value);
              stop((v) => v + 1);
            }}
          />
        </label>
        <button type="button" disabled={!custom} onClick={() => show(example)}>
          {zh ? '恢复原问题' : 'Restore example'}
        </button>
      </details>
      <details className="conv-detail">
        <summary>{zh ? '对照三条示范回复' : 'Compare all three sample replies'}</summary>
        <strong>{current[1]}</strong>
        {labels.map((label, i) => (
          <div className="role-line" key={label}>
            <b>{label}</b>
            <span>{current[i + 2]}</span>
          </div>
        ))}
      </details>
      <details className="conv-detail reward-pair">
        <summary>{zh ? '比较两条回答的偏好分数' : 'Compare two reward scores'}</summary>
        <p>
          {zh
            ? '假设评审选了 A。分数是你指定的。试着给两边都加十分，再交换两边的分数。'
            : 'Suppose the reviewer chose A. You supply the scores. Add ten to both, then swap them.'}
        </p>
        <div className="reward-choices">
          <div>
            <b>A</b> {current[4]}
            <Slider
              name={zh ? 'A 的分数' : 'Score for A'}
              value={a}
              min={-3}
              max={15}
              step={1}
              onChange={rateA}
            />
          </div>
          <div>
            <b>B</b> {current[3]}
            <Slider
              name={zh ? 'B 的分数' : 'Score for B'}
              value={b}
              min={-3}
              max={15}
              step={1}
              onChange={rateB}
            />
          </div>
        </div>
        <div className="reward-actions">
          <button
            type="button"
            disabled={Math.max(a, b) > 5}
            onClick={() => {
              rateA(a + 10);
              rateB(b + 10);
            }}
          >
            {zh ? '两边都加 10' : 'Add 10 to both'}
          </button>
          <button
            type="button"
            onClick={() => {
              rateA(b);
              rateB(a);
            }}
          >
            {zh ? '交换分数' : 'Swap scores'}
          </button>
          <button
            type="button"
            onClick={() => {
              rateA(2);
              rateB(1);
            }}
          >
            {zh ? '重置分数' : 'Reset scores'}
          </button>
        </div>
        <div className="reward-meters" aria-hidden>
          <span style={{ width: p * 100 + '%' }} />
        </div>
        <div className="lesson-math-read" aria-live="polite">
          <Formula tex={String.raw`r_A-r_B=${a}-${num(b, 2, true)}=${delta}`} />
          <Formula tex={String.raw`p(A\succ B)=\sigma(${delta})\approx${texProbability(p, 4)}`} />
          <Formula tex={String.raw`\ell=-\ln p\approx${texRounded(-Math.log(p), 4)}`} />
        </div>
        <p>
          {zh
            ? '蓝绿色表示预估选择 A 的概率。两边同分时，一人一半。换一个问题时分数沿用当前设置。'
            : 'Teal shows the estimated probability of choosing A. A tie splits the bar equally. Switching questions keeps your current scores.'}
        </p>
      </details>
      <div className="conversation-note">
        {zh
          ? '这是同一道题的三种可能写法。回复由课程预先写好。训练阶段不保证出现某句话，各模型的角色标签也不同。'
          : 'These are scripted possibilities. No model runs here. A training stage never guarantees a specific response, and role tags vary by model.'}
      </div>
    </div>
  );
}

export default withReadyControls(RoleTranscript);
