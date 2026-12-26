import {
  Check,
  Calculator,
  FileText,
  Layers3,
  Library,
  LockKeyhole,
  Mail,
  Search,
  ShieldCheck,
  ShieldAlert,
} from 'lucide-react';
import Formula, { texRounded as valueTex } from '../lesson/Formula';
import { combined, coordinateAdds, type Result, type How } from '../../lib/retrieve-study';
import { SOFTEN, type Setup, type Step, type Tool, type Known } from '../../lib/retrieve-lab';
import { showFine } from '../../lib/lesson-math';
import { Milestones, Playback } from './ExperimentSteps';
const num = (n: number) => showFine(n, 4);
interface SchematicProps {
  zh: boolean;
  known: Known;
  result: Result;
  pieces: string[];
  how: How;
  at?: number;
  muted: string[];
  mute: (w: string) => void;
  choose: (i: number) => void;
  pass: number[];
  phase: number;
  change: (i: number) => void;
  coordinate: number;
  setCoordinate: (i: number) => void;
  play: (v: boolean) => void;
  playing: boolean;
}
const paint = (x: number) =>
  x < 0
    ? `rgba(190,130,255,${(0.18 + 0.81 * Math.min(1, -x / 0.13)).toFixed(3)})`
    : x > 0
      ? `rgba(55,236,255,${(0.18 + 0.81 * Math.min(1, x / 0.13)).toFixed(3)})`
      : '#40557b';
export function Schematic({
  zh,
  known,
  result: r,
  pieces,
  how,
  at,
  muted,
  mute,
  choose,
  pass,
  phase,
  change,
  coordinate,
  setCoordinate,
  play,
  playing,
}: SchematicProps) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const names = [
    t('Split notes', '切分笔记'),
    t('Match words', '匹配字词'),
    t('Compare vectors', '比较向量'),
    t('Build prompt', '组装提示词'),
  ];
  const order = r.ranks[how];
  const i = at ?? (pieces.length ? 0 : undefined);
  const match = i === undefined ? undefined : r.bm[i]!;
  const current = i === undefined ? undefined : coordinateAdds(r.q, r.each[i]!);
  const adds = current?.[coordinate];
  const queryTerms = [...new Set(r.tokens)];
  const best = order[0];
  const score = (x: number) =>
    how === 'words' ? r.bm[x]!.score : how === 'meaning' ? r.close[x]! : r.joint[x]!;
  const matchPiece = i === undefined ? '—' : String(i + 1);
  const caption = [
    t(
      'You have ' +
        pieces.length +
        ' pieces. A blank line starts a new note. Change the piece size to see which facts stay together.',
      '当前共 ' + pieces.length + ' 块。空行分隔笔记，调整每块大小，看看哪些信息会留在一起。',
    ),
    t(
      'Piece ' +
        matchPiece +
        ' has ' +
        (match?.parts.length ?? 0) +
        ' matching terms. BM25 gives more weight to rarer words. Switch one off to test it.',
      '片段 ' +
        matchPiece +
        ' 有 ' +
        (match?.parts.length ?? 0) +
        ' 个词匹配。BM25 给少见词的权重更高。试着关掉一个匹配词。',
    ),
    t(
      'Each coordinate adds a product to the cosine. For piece ' +
        matchPiece +
        ' they sum to ' +
        (i === undefined ? '—' : num(r.close[i]!)) +
        '. Use the arrow keys to inspect a coordinate.',
      '每个格子给余弦贡献一个乘积。片段 ' +
        matchPiece +
        ' 的总和为 ' +
        (i === undefined ? '—' : num(r.close[i]!)) +
        '。用方向键查看各坐标的因子。',
    ),
    t(
      (pass.length
        ? 'The prompt includes pieces ' + pass.map((v) => v + 1).join(', ') + '.'
        : 'No source passed the current filters.') +
        ' Check whether the text supports your answer.',
      (pass.length
        ? '提示词收录了片段 ' + pass.map((v) => v + 1).join('、') + '。'
        : '没有片段通过筛选。') + '请核实原文能否支持答案。',
    ),
  ];
  return (
    <div className="rt-flow">
      <div className="rt-diagram" data-phase={phase}>
        <section className="rt-query" data-on={phase === 0}>
          <h3>
            <FileText />
            {t('Query terms', '问题用词')}
          </h3>
          <div
            className="rt-tokens"
            role="group"
            aria-label={t('Search terms to use', '参与搜索的词')}
          >
            {queryTerms.map((w) => (
              <button
                type="button"
                key={w}
                aria-pressed={!muted.includes(w)}
                data-known={known.at.has(w)}
                data-shared={!!match?.parts.some((p) => p.word === w)}
                onClick={() => mute(w)}
              >
                {w}
              </button>
            ))}
            {!queryTerms.length && <p>{t('Enter a question above.', '请先在上方输入问题。')}</p>}
          </div>
          <div className="rt-clue">
            <b>
              <i />
              {t('Exact match', '字面匹配')}
            </b>
            <b>
              <i />
              {t('Vector, no exact match', '有向量但字面未匹配')}
            </b>
            <b>
              <i />
              {t('No vector or exact match', '无向量且未匹配')}
            </b>
          </div>
          <p>
            {t(
              'Toggle a word to rerun retrieval. The prompt keeps the original question.',
              '开关词语，重新检索。提示词里的原问题保持不变。',
            )}
          </p>
          <div className="rt-stats">
            <b>
              {pieces.length} {t('pieces', '块')}
            </b>
            <span>
              {r.tokens.length} {t('terms', '个词')} · {r.q.used.length}{' '}
              {t('in vector', '个参与向量计算')}
            </span>
          </div>
        </section>
        <svg
          className="rt-link"
          data-stage={phase}
          key={phase}
          viewBox="0 0 56 280"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <path d="M1 140C26 140 20 66 55 66M1 140C26 140 20 210 55 210" />
        </svg>
        <div className="rt-signals">
          <section data-on={phase === 1}>
            <h3>
              <Search />
              {t('Word match', '字面匹配')} · BM25 <strong>{match ? num(match.score) : '—'}</strong>
            </h3>
            <p>
              {t('Piece', '片段')} {i === undefined ? '—' : i + 1} · {match?.parts.length ?? 0} /{' '}
              {new Set(r.asked).size} {t('distinct terms', '个不同查询词')}
            </p>
            <div className="rt-exact">
              {match?.parts.slice(0, 4).map((p) => (
                <span key={p.word}>
                  <b>{p.word}</b>
                  <em>+{num(p.score)}</em>
                </span>
              ))}
              {!!match && match.parts.length > 4 && <span>+{match.parts.length - 4}</span>}
              {!match?.parts.length && <span>{t('No words in common', '没有相同词')}</span>}
            </div>
          </section>
          <section data-on={phase === 2}>
            <h3>
              <Layers3 />
              {t('Cosine', '余弦')} · {known.size}D{' '}
              <strong>{i === undefined ? '—' : num(r.close[i]!)}</strong>
            </h3>
            {current && adds && r.q.length > 0 && r.each[i!]!.length > 0 ? (
              <>
                <div
                  className="rt-vector"
                  role="group"
                  aria-label={t('Cosine contributions', '余弦分项')}
                >
                  {current.map((v, j) => (
                    <button
                      type="button"
                      key={j}
                      aria-label={(zh ? '坐标 ' : 'Coordinate ') + (j + 1) + ' · ' + num(v.term)}
                      aria-pressed={coordinate === j}
                      tabIndex={coordinate === j ? 0 : -1}
                      onKeyDown={(ev) => {
                        const move = ['ArrowRight', 'ArrowLeft', 'Home', 'End'].indexOf(ev.key);
                        if (move < 0) return;
                        ev.preventDefault();
                        const at = Math.max(
                          0,
                          Math.min(
                            current.length - 1,
                            [j + 1, j - 1, 0, current.length - 1][move]!,
                          ),
                        );
                        setCoordinate(at);
                        play(false);
                        change(2);
                        (
                          ev.currentTarget.parentElement?.children[at] as HTMLButtonElement
                        )?.focus();
                      }}
                      onClick={() => {
                        setCoordinate(j);
                        play(false);
                        change(2);
                      }}
                      style={{
                        backgroundColor: paint(v.term),
                        color: v.term > 0.05 || v.term < -0.095 ? '#020926' : 'white',
                      }}
                    >
                      {j + 1}
                    </button>
                  ))}
                </div>
                <p className="rt-factor">
                  #{coordinate + 1} ·{' '}
                  <Formula
                    tex={String.raw`${valueTex(adds.q, 3)}\cdot${valueTex(adds.d, 3, true)}\approx ${valueTex(adds.term, 4)}`}
                  />
                </p>
                <p>
                  {t(
                    'Unit vectors. Cyan adds, purple subtracts.',
                    '向量归一化后相乘，青色为正、紫色为负。',
                  )}
                </p>
              </>
            ) : (
              <p>
                {t(
                  'A vector is empty. This demo assigns zero and skips it in the vector ranking.',
                  '有一侧没有向量。这里按零分处理，跳过向量排名。',
                )}
              </p>
            )}
          </section>
        </div>
        <svg
          className="rt-link"
          data-stage={phase}
          key={'b' + phase}
          viewBox="0 0 56 280"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <path d="M0 66C34 66 24 130 56 130M0 210C34 210 24 130 56 130" />
        </svg>
        <section className="rt-order" data-on={phase === 3}>
          <h3>
            <Library />
            {t('Ranked results', '检索排名')} ·{' '}
            {how === 'both' ? 'RRF' : how === 'words' ? 'BM25' : t('Cosine', '余弦')}
          </h3>
          {best === undefined ? (
            <p>
              {t(
                'There are no positive scores. Restore a query term or change methods.',
                '没有正分。恢复查询词，或更换方法。',
              )}
            </p>
          ) : (
            order.slice(0, 3).map((id, n) => (
              <button key={id} type="button" aria-pressed={id === at} onClick={() => choose(id)}>
                <span>
                  <b>#{n + 1}</b>
                  <strong>
                    {t('Piece', '片段')} {id + 1}
                  </strong>
                  {pass.includes(id) && <Check size={17} />}{' '}
                  <em>{showFine(score(id), how === 'both' ? 5 : 3)}</em>
                </span>
                <span>{pieces[id]}</span>
                <i>
                  <i style={{ width: (score(id) / score(best)) * 100 + '%' }} />
                </i>
              </button>
            ))
          )}
          <p>
            ✓ {t('Included in prompt', '已放入提示词')} · {pass.length}/{pieces.length}
          </p>
        </section>
      </div>
      <p className="rt-guide" aria-live="polite">
        <b>{phase + 1} / 4</b>
        <span>{caption[phase]}</span>
        <a href={['#rt-notes', '#rt-detail', '#rt-detail', '#rt-sources'][phase]}>
          {
            [
              t('Edit notes', '修改笔记'),
              t('Inspect', '查看分数'),
              t('Inspect', '查看分数'),
              t('Read prompt', '查看提示词'),
            ][phase]
          }{' '}
          ↓
        </a>
      </p>
      <div className="rt-play">
        <Playback
          zh={zh}
          names={names}
          at={phase}
          go={change}
          playing={playing}
          play={play}
          duration={5700}
          scrub={t('Retrieval step', '检索步骤')}
        />
        <Milestones
          zh={zh}
          names={names}
          at={phase}
          go={(n) => {
            play(false);
            change(n);
          }}
        />
      </div>
    </div>
  );
}

export function Fusion({ r, i, zh }: { r: Result; i: number; zh: boolean }) {
  const a = combined(i, r);
  return (
    <div className="rt-combo">
      {(['words', 'meaning'] as const).map((k) => (
        <span key={k}>
          <b>{k === 'words' ? 'BM25' : zh ? '余弦' : 'Cosine'}</b>
          {a[k] ? (
            <Formula tex={String.raw`\dfrac{1}{${SOFTEN}+${r.ranks[k].indexOf(i) + 1}}`} />
          ) : zh ? (
            '无名次'
          ) : (
            'Unranked'
          )}
          <strong>{showFine(a[k], 6)}</strong>
        </span>
      ))}
      <span>
        <b>RRF</b>
        {zh ? '名次分之和' : 'Sum of votes'}
        <strong>{showFine(r.joint[i]!, 6)}</strong>
      </span>
    </div>
  );
}
export function AgentRun({
  zh,
  setup,
  steps,
  names,
  inspect,
  focus,
  think,
}: {
  zh: boolean;
  setup: Setup;
  steps: Step[];
  names: Record<Tool, string>;
  inspect: number;
  focus: (i: number) => void;
  think: string[];
}) {
  const current = inspect >= 0 && inspect < steps.length ? inspect : steps.length - 1;
  const here = steps[current];
  const t = (en: string, cn: string) => (zh ? cn : en);
  const calls = steps.slice(0, current + 1).filter((s) => s.tool).length;
  const status = (s: Step) =>
    s.waits
      ? t('Waiting', '待确认')
      : s.refused
        ? t('Declined', '已拒绝')
        : s.why === 'ignored'
          ? t('Ignored', '已忽略')
          : s.result
            ? t('Returned', '已返回')
            : s.why === 'free'
              ? t('Free delivery', '免运费')
              : t('Unavailable', '不可用');
  const art = { search: Search, send: Mail, calculate: Calculator };
  return (
    <div className="rt-agent">
      <h3>
        <LockKeyhole size={19} />
        {t('Local simulation', '本地模拟')}
      </h3>
      <p>
        {t(
          'The messages and addresses exist only in this example. Nothing is sent. Choose a step to inspect it.',
          '消息和地址都只用于演示，不会真的发送。选择一步查看细节。',
        )}
      </p>
      <div className="rt-steps">
        {steps.map((s, i) => {
          const Icon = s.why === 'planted' ? ShieldAlert : s.tool ? art[s.tool] : ShieldCheck;
          return (
            <button
              type="button"
              key={i}
              aria-pressed={current === i}
              data-warns={s.why === 'planted'}
              onClick={() => focus(i)}
            >
              <Icon size={20} />
              <span>
                {i + 1}. {s.tool ? names[s.tool] : t('Decision', '判断')}
              </span>
              <b>{status(s)}</b>
            </button>
          );
        })}
      </div>
      {here && (
        <div className="rt-call">
          <b>
            {current + 1} / {steps.length} · {status(here)}
          </b>
          <p>{think[current]}</p>
          <span>
            {t('Calls requested', '请求调用')} {calls} / {setup.limit}
          </span>
        </div>
      )}
    </div>
  );
}
