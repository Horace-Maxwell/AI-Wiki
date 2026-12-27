import { withReadyControls } from './withReadyControls';
import { useEffect, useState, useRef, useMemo, type CSSProperties } from 'react';
import {
  ArrowRight,
  ArrowLeft,
  BookOpen,
  RefreshCw,
  RotateCcw,
  Play,
  Check,
  Keyboard,
  Clock,
  ChevronRight,
  Search,
  Layers,
} from 'lucide-react';
import type { Question } from '../lib/lesson-questions';
import type { Locale } from '../lib/types';
import { emptyProgress, loadProgress, recordPractice } from '../lib/progress';
import { reviewQueue } from '../lib/study-progress';
import {
  deal,
  firstRight,
  markTicket,
  ordered,
  recoverRound,
  reviewLength,
  type Review,
} from '../lib/review-round';
import WorkedCheck from './lesson/WorkedCheck';
import { useLocaleCarry } from './studio/useLocaleCarry';

interface Part {
  id: string;
  title: string;
  goal: string;
  lessons: { id: string; title: string; ask: string }[];
}
function art(i: number) {
  return (
    <span
      className="module-art"
      aria-hidden="true"
      style={
        { '--art-x': (i % 3) * 50 + '%', '--art-y': Math.floor(i / 3) * 100 + '%' } as CSSProperties
      }
    />
  );
}

function Practice({ locale, parts }: { locale: Locale; parts: Part[] }) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const [questions, load] = useState<Question[]>([]);
  const bank = useMemo(() => new Map(questions.map((q) => [q.key, q])), [questions]);
  const chapters = useMemo(
    () => parts.flatMap((part, i) => part.lessons.map((lesson) => ({ ...lesson, i, part }))),
    [parts],
  );
  const [attempt, tryAgain] = useState(0);
  const [failed, fail] = useState(false),
    [unsaved, warn] = useState(false);
  const [p, setP] = useState(emptyProgress);
  const [round, update] = useState<Review>();
  const [filter, search] = useState('');
  const [topic, focus] = useState('');
  const menu = useRef<HTMLHeadingElement>(null);
  const anchor = useRef<HTMLHeadingElement>(null);
  const carry = useRef<unknown>(null);
  const due = reviewQueue(questions, p);
  const n = questions.length;
  const tickets = round?.tickets ?? [];
  const at = round?.at ?? 0;
  const card = tickets[at];
  const done = round && !card;
  const answered = tickets.filter((row) => row.tried.length);
  const mistakes = answered.filter((row) => !firstRight(row, bank.get(row.key)!));
  const missedSet = new Set(mistakes.map((s) => s.key));
  const titleOf = (id: string) => chapters.find((l) => l.id === id)?.title;
  const from = (id: string) => `/${locale}/learn/${id}/`;
  const less = (id: string) => questions.filter((q) => q.lesson === id);
  const moduleQs = (id: string) =>
    questions.filter((q) => parts.find((f) => f.id === id)?.lessons.some((l) => l.id === q.lesson));
  function url(key = '', value = '') {
    const u = new URL(location.href);
    for (const q of ['part', 'lesson', 'due', 'q']) u.searchParams.delete(q);
    if (key) u.searchParams.set(key, value);
    u.hash = '';
    history.replaceState(null, '', u);
  }
  function begin(pool: Question[], kind: string, changeLink = true) {
    if (!pool.length) return;
    update(deal(pool, kind, loadProgress().practice));
    warn(false);
    if (changeLink) {
      if (kind === 'due') url('due', '1');
      else if (parts.some((f) => f.id === kind)) url('part', kind);
      else if (chapters.some((ch) => ch.id === kind)) url('lesson', kind);
      else url();
    }
  }
  useLocaleCarry(
    'review',
    () => (round ? { round, unsaved } : { filter, topic }),
    (v) => {
      carry.current = v;
    },
  );
  useEffect(() => {
    const sync = () => setP(loadProgress());
    sync();
    window.addEventListener('storage', sync);
    window.addEventListener('focus', sync);
    return () => {
      window.removeEventListener('storage', sync);
      window.removeEventListener('focus', sync);
    };
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    fail(false);
    fetch(`/practice/${locale}.json`, { signal: controller.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(Error('review'))))
      .then((items: Question[]) => {
        if (controller.signal.aborted) return;
        const map = new Map(items.map((q) => [q.key, q]));
        if (
          items.length !== chapters.length * 2 ||
          items.some(
            (q) => q.options.length !== 3 || q.options.filter((o) => o.right).length !== 1,
          ) ||
          chapters.some((l) => [1, 2].some((i) => map.get(l.id + '-' + i)?.lesson !== l.id))
        )
          throw Error('review');
        const saved = carry.current as
          { round?: unknown; unsaved?: boolean; filter?: string; topic?: string } | undefined;
        const restored = recoverRound(saved?.round, map);
        carry.current = null;
        load(items);
        if (restored) {
          update(restored);
          warn(saved?.unsaved === true);
          return;
        }
        if (typeof saved?.filter === 'string') search(saved.filter.slice(0, 90));
        if (typeof saved?.topic === 'string' && parts.some((x) => x.id === saved.topic))
          focus(saved.topic);
        const params = new URL(location.href).searchParams;
        const part = parts.find((s) => s.id === params.get('part'));
        const lesson = chapters.find((s) => s.id === params.get('lesson'));
        const q = map.get(params.get('q') ?? '');
        if (q) begin([q], q.lesson, false);
        else if (lesson)
          begin(
            items.filter((q) => q.lesson === lesson.id),
            lesson.id,
            false,
          );
        else if (part)
          begin(
            items.filter((q) => part.lessons.some((l) => l.id === q.lesson)),
            part.id,
            false,
          );
        else if (params.get('due') === '1') begin(reviewQueue(items, loadProgress()), 'due', false);
      })
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, [locale, attempt]);
  const phase = round ? String(at) + '-' + tickets[0]?.key : '';
  useEffect(() => {
    if (!phase) return;
    const target =
      document.querySelector<HTMLElement>('.review-task .wc-quiz h3') ?? anchor.current;
    target?.focus({ preventScroll: true });
    if (window.scrollY > 30)
      document.querySelector('.review-heading')?.scrollIntoView({ block: 'start' });
  }, [phase]);
  function end() {
    setP(loadProgress());
    update(undefined);
    warn(false);
    url();
    requestAnimationFrame(() => {
      menu.current?.focus({ preventScroll: true });
      document.querySelector('.review-heading')?.scrollIntoView({ block: 'start' });
    });
  }
  if (failed)
    return (
      <div className="review-failed" role="alert">
        <p>
          {t(
            'The questions didn’t load. Your saved answers are still here.',
            '题目没有加载成功。原有记录仍在。',
          )}
        </p>
        <button className="button" onClick={() => tryAgain((n) => n + 1)}>
          <RefreshCw size={18} />
          {t('Retry', '重试')}
        </button>
      </div>
    );
  if (!n) return <p role="status">{t('Loading the questions…', '正在载入题目…')}</p>;
  if (!round) {
    const terms = filter.toLowerCase().trim().split(/\s+/);
    const results = chapters.filter(
      (l) =>
        (!topic || l.part.id === topic) &&
        terms.every((q) =>
          (
            l.id +
            ' ' +
            l.title +
            ' ' +
            l.ask +
            ' ' +
            less(l.id)
              .map((q) => q.question)
              .join(' ')
          )
            .toLowerCase()
            .includes(q),
        ),
    );
    const miss = questions.filter((q) => p.practice[q.key]?.[0] === 0);
    return (
      <div className="practice review-picker">
        <section className="review-plan">
          <div>
            <h2 tabIndex={-1} ref={menu}>
              {t('What do you want to practice?', '今天想练什么？')}
            </h2>
            <p>
              {t(
                'Try a question, then change a number to see if your reasoning holds. Your first answer sets the next review date.',
                '第一次作答决定复习日期。可以反复试，再改一个输入，核对自己的判断。',
              )}
            </p>
            <div className="review-plan-actions">
              <button
                className="practice-main"
                disabled={!due.length}
                onClick={() => begin(due, 'due')}
              >
                <Clock size={19} />
                <span>
                  <strong>{t('Lessons I have finished', '我学完的课')}</strong>
                  <small>
                    {due.length
                      ? t(due.length + ' due today', `今天有 ${due.length} 题待复习`)
                      : p.lessons.length
                        ? t('No questions due today', '今天没有待复习的题')
                        : t(
                            'Finish a lesson first. Its questions will appear here.',
                            '学完一课，它的复习题就会出现在这里。',
                          )}
                  </small>
                </span>
              </button>
              {miss.length > 0 && (
                <button onClick={() => begin(miss, 'missed')}>
                  <RotateCcw size={18} />
                  {t('Missed last time', '上次答错')} · {miss.length}
                </button>
              )}
            </div>
          </div>
          <img src="/illustrations/desk.webp" width="1080" height="720" alt="" />
        </section>
        <section className="review-modules">
          <header>
            <h2>{t('Choose a module', '挑一个模块')}</h2>
            <p>
              {t(
                `Up to ${reviewLength} questions per round · ${n} in all`,
                `每轮最多 ${reviewLength} 道，共 ${n} 道`,
              )}
            </p>
          </header>
          <div className="review-choices">
            {parts.map((part, i) => {
              const pool = moduleQs(part.id);
              return (
                <button key={part.id} type="button" onClick={() => begin(pool, part.id)}>
                  {art(i)}
                  <span>
                    <strong>{part.title}</strong>
                    <small>{t(pool.length + ' questions', pool.length + ' 题')}</small>
                  </span>
                  <ChevronRight size={21} />
                </button>
              );
            })}
          </div>
        </section>
        <section className="review-find">
          <header>
            <h2>{t('Review one lesson', '单课复习')}</h2>
            <label>
              <Search size={19} />
              <input
                value={filter}
                type="search"
                aria-label={t('Search questions or lessons', '搜索题目或课程')}
                maxLength={90}
                placeholder={t('Search for a question', '搜索题目')}
                onChange={(e) => search(e.currentTarget.value)}
              />
            </label>
            <select
              value={topic}
              onChange={(e) => focus(e.currentTarget.value)}
              aria-label={t('Filter by module', '按模块筛选')}
            >
              <option value="">{t('All modules', '全部模块')}</option>
              {parts.map((o) => (
                <option value={o.id} key={o.id}>
                  {o.title}
                </option>
              ))}
            </select>
          </header>
          <p aria-live="polite">
            {results.length
              ? t(
                  results.length + ' / ' + chapters.length + ' lessons · Two checks each',
                  `${results.length} / ${chapters.length} 课，每课两题`,
                )
              : t(
                  'No matching lessons. Try another word or module.',
                  '没找到课程，请换个词或模块。',
                )}
          </p>
          {results.map((l) => (
            <button type="button" key={l.id} onClick={() => begin(less(l.id), l.id)}>
              {art(l.i)}
              <span>
                <small>{l.title}</small>
                <strong>{l.ask}</strong>
              </span>
              <Play size={17} fill="currentColor" />
            </button>
          ))}
        </section>
      </div>
    );
  }
  const count = tickets.length;
  const first = answered.length - mistakes.length;
  const q = card ? bank.get(card.key) : undefined;
  return (
    <div className="practice review-live" data-count={count} data-summary={done}>
      <div className="review-meta">
        <button type="button" onClick={end}>
          <ArrowLeft size={18} />
          {t('Choose another set', '重新选题')}
        </button>
        <h2 tabIndex={-1} ref={anchor}>
          {done
            ? t(`${first} of ${count} right the first time`, `${count} 道题中，${first} 道首次答对`)
            : t(`Question ${at + 1} of ${count}`, `第 ${at + 1} 题，共 ${count} 题`)}
        </h2>
        <span>
          {!done && (
            <>
              <Keyboard size={19} />
              {t('Choose with 1, 2 or 3', '按 1、2、3 选择')}
            </>
          )}
        </span>
      </div>
      <ol className="review-sequence" aria-label={t('Round results', '本轮情况')}>
        {tickets.map((item, i) => {
          const hit = item.tried.length > 0,
            needs = missedSet.has(item.key);
          return (
            <li
              key={item.key}
              data-current={at === i}
              data-outcome={hit ? (needs ? 'miss' : 'pass') : ''}
              aria-current={at === i ? 'step' : undefined}
            >
              {hit && (needs ? <RotateCcw size={17} /> : <Check size={19} />)}
              {i + 1}
              <span className="sr-only">
                {hit
                  ? needs
                    ? t('Review', '需要复习')
                    : t('Correct', '答对了')
                  : t('Unanswered', '未答')}
              </span>
            </li>
          );
        })}
      </ol>
      {unsaved && (
        <p role="alert">
          {t(
            'Your browser could not save this round’s review dates. You can keep practicing here.',
            '浏览器无法保存本轮复习日期。仍然可以继续练习。',
          )}
        </p>
      )}
      {q && card ? (
        <div className="review-task">
          <WorkedCheck
            key={card.key}
            locale={locale}
            id={card.key}
            question={q.question}
            options={ordered(q, card)}
            restored={card}
            onFirst={(correct) => {
              if (!recordPractice(q.key, correct)) warn(true);
            }}
            remember={(tried, x, revealed) => update(markTicket(round, tried, x, revealed))}
            onNext={() => update({ ...round, at: at + 1 })}
            nextLabel={
              at === count - 1 ? t('See the result', '查看结果') : t('Next question', '下一题')
            }
          />
          <div className="review-foot">
            <a href={from(q.lesson) + '#check-' + q.key}>
              <BookOpen size={19} />
              {titleOf(q.lesson)} <ArrowRight size={18} />
            </a>
            <span>
              {t(
                'The first answer is recorded. Changing the example leaves the question fixed.',
                '只记录第一次作答。调节示例不会改变原题。',
              )}
            </span>
          </div>
        </div>
      ) : (
        <section className="review-summary">
          <header>
            <div>
              <h3>
                {mistakes.length
                  ? t('What to revisit', '可以再看看')
                  : t('You solved the whole set', '这一组都答对了')}
              </h3>
              <p>
                {mistakes.length
                  ? t(
                      'You found the answer each time. Try the marked questions again without a hint.',
                      '每道题你都找到了答案。可以先不用提示，再试一次标记的题。',
                    )
                  : t(
                      'Try a different module, or open a lesson below and see what changes with a new input.',
                      '换个模块，或回到下面的课，改一个输入看看会发生什么。',
                    )}
              </p>
            </div>
            <div className="review-summary-actions">
              {!!mistakes.length && (
                <button
                  type="button"
                  onClick={() =>
                    begin(
                      mistakes.map((c) => bank.get(c.key)!),
                      'retry',
                    )
                  }
                >
                  <RefreshCw size={17} />
                  {t('Retry missed questions', '重练错题')}
                </button>
              )}
              <button type="button" onClick={end}>
                <Layers size={18} />
                {t('Choose a set', '重新选题')}
              </button>
            </div>
          </header>
          {tickets.map((r, i) => {
            const question = bank.get(r.key)!;
            const missed = missedSet.has(r.key),
              choices = ordered(question, r);
            return (
              <div className="review-report" key={r.key}>
                <span data-retry={missed}>
                  {missed ? <RotateCcw size={18} /> : <Check size={20} />} {i + 1}
                </span>
                <div>
                  <h4>{question.question}</h4>
                  {missed && (
                    <p>
                      {t('Your first choice', '第一次选择')} · {choices[r.tried[0]!]!.text}
                    </p>
                  )}
                  <p>
                    {t('Correct answer', '正确答案')} ·{' '}
                    <strong>{choices.find((o) => o.right)!.text}</strong>
                  </p>
                  <p>{choices.find((o) => o.right)!.why}</p>
                  <a href={from(question.lesson) + '#check-' + r.key}>
                    {titleOf(question.lesson)} <ArrowRight size={17} />
                  </a>
                </div>
              </div>
            );
          })}
        </section>
      )}
    </div>
  );
}

export default withReadyControls(Practice);
