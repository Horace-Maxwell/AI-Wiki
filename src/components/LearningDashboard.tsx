import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useState, useRef } from 'react';
import {
  ArrowRight,
  BookOpen,
  Bookmark,
  Check,
  ChevronRight,
  Clock3,
  Download,
  FolderOpen,
  FileText,
  Layers,
  Info,
  NotebookPen,
  Search,
  Undo2,
  X,
} from 'lucide-react';
import {
  emptyProgress,
  loadProgress,
  saveProgress,
  exportLimit,
  parseProgress,
  progressKey,
  type Progress,
} from '../lib/progress';
import {
  nextLesson,
  recommend,
  reviewQueue,
  type EntryMap,
  type Shelf,
  whichShelf,
  initialShelf,
  libraryTitles,
  shelves,
  searchShelf,
  sameRecord,
} from '../lib/study-progress';
import { useLocaleCarry } from './studio/useLocaleCarry';
import DiagramCover from './studio/DiagramCover';
import type { Locale } from '../lib/types';

interface Props {
  locale: Locale;
  articles: EntryMap;
  noteTitles: Record<string, string>;
  projectIds: string[];
  lessons: { id: string; part: string; topic: string }[];
  questions: { key: string; lesson: string }[];
  tasks: { id: string; title: string; href: string }[][];
}
const shelfIds = ['saved', 'notes', 'read'] as const;
const groups = ['checkpoints', 'outputs', 'repairs', 'pathChecks'] as const;
const pageSize = 8;

function LearningDashboard({
  locale,
  articles,
  noteTitles,
  lessons,
  projectIds,
  questions,
  tasks,
}: Props) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const titles = useMemo(() => libraryTitles(articles, noteTitles), [articles, noteTitles]);
  const course = useMemo(() => lessons.map((o) => o.id), [lessons]);
  const [p, display] = useState(emptyProgress);
  const [ready, loaded] = useState(false);
  const [message, notify] = useState('');
  const [busy, wait] = useState(false);
  const [undo, remember] = useState<{
    before: Progress;
    after: Progress;
    shelf: Shelf;
    removal: boolean;
  }>();
  const [tab, select] = useState<Shelf>('saved');
  const [term, search] = useState('');
  const [limit, show] = useState(pageSize);
  const [details, expand] = useState(false);
  const file = useRef<HTMLInputElement>(null);
  const finder = useRef<HTMLInputElement>(null);
  const undoButton = useRef<HTMLButtonElement>(null);
  const [removeStatus, removing] = useState(false);
  const { saved, notes, read } = useMemo(() => shelves(p, titles), [p, titles]);
  const all = { saved, notes, read };
  const paperStats = useMemo(() => {
    const ids = Object.keys(noteTitles)
      .filter((k) => k.startsWith('papers/'))
      .map((k) => k.slice(7));
    const checked = ids.filter((id) => Object.hasOwn(p.paperChecks ?? {}, id));
    const retry = checked.filter((id) => p.paperChecks?.[id] === false);
    const waiting = ids.find((id) => !Object.hasOwn(p.paperChecks ?? {}, id));
    return {
      size: ids.length,
      attempted: checked.length,
      retry: retry.length,
      correct: checked.length - retry.length,
      next: retry[0] ?? waiting,
    };
  }, [noteTitles, p.paperChecks]);
  const found = searchShelf(all[tab], term, p, titles, articles);
  const visible = found.slice(0, limit);
  const due = reviewQueue(questions, p);
  const finished = course.filter((id) => p.lessons.includes(id));
  const next = nextLesson(course, p.lessons);
  const total = course.length;
  const current = next ? course.indexOf(next) + 1 : total;
  const currentTitle = next
    ? noteTitles['learn/' + next]!
    : t('All lessons finished', '全部课程已学完');
  const practice = `/${locale}/learn/practice/`;
  const courseLink = next ? `/${locale}/learn/${next}/` : practice;
  const shelvesLabels = {
    saved: t('Saved', '收藏'),
    read: t('Read', '已读'),
    notes: t('Notes', '笔记'),
  };
  const labels: Record<string, string> = {
    learn: t('Lesson', '短课'),
    wiki: t('Article', '文章'),
    explainers: t('Explainer', '图解'),
    projects: t('Project', '项目'),
    labs: t('Lab', '实验'),
    papers: t('Paper', '论文'),
  };

  const failed = t('This browser could not save the change.', '浏览器未能保存此更改。');
  const conflict = t(
    'Your progress changed elsewhere. Reload it before making another change.',
    '学习记录在别处有改动。请先重新载入。',
  );
  const practiceRows = [
    t('Step-by-step checks correct', '动手学 AI · 自测答对'),
    t('Lesson programs with matching output', '随堂编程 · 输出相符'),
    t('Code repair tests passed', '编程练习通过'),
    t('Path checks correct', '路线自测答对'),
  ];
  const taskNames = [
    t('Step-by-step checks', '分步自测'),
    t('Lesson coding', '随堂编程'),
    t('Fix a bug', '修复代码'),
    t('Path checks', '路线自测'),
  ];
  const taskCopy = [
    t('Test a prediction on a live diagram.', '用可调图解检验你的预测。'),
    t('Write a small program and check the output.', '写一小段程序，核对输出。'),
    t('Find the faulty line and run the tests.', '找到出错的那行，运行测试。'),
    t('Explain your choice, then change the example.', '解释你的选择，再改变一个条件。'),
  ];
  useEffect(() => {
    function refresh() {
      const latest = loadProgress();
      display(latest);
      return latest;
    }
    function external() {
      refresh();
      remember(undefined);
      notify('');
      removing(false);
    }
    function hash() {
      const shelf = whichShelf(location.hash);
      if (!shelf) return;
      select(shelf);
      show(pageSize);
      search('');
    }
    const initial = refresh();
    select(whichShelf(location.hash) ?? initialShelf(initial));
    loaded(true);
    const anchor = location.hash.slice(1);
    if (['library', 'practice', 'notes', 'read', 'saved', 'saved-lessons'].includes(anchor))
      requestAnimationFrame(() =>
        document.getElementById(anchor)?.scrollIntoView({ block: 'start' }),
      );
    function syncStorage(e: StorageEvent) {
      if (!e.key || e.key === progressKey) external();
    }
    window.addEventListener('storage', syncStorage);
    window.addEventListener('aiwiki:progress', refresh);
    window.addEventListener('pageshow', refresh);
    window.addEventListener('hashchange', hash);
    window.addEventListener('focus', refresh);
    return () => {
      window.removeEventListener('storage', syncStorage);
      window.removeEventListener('aiwiki:progress', refresh);
      window.removeEventListener('pageshow', refresh);
      window.removeEventListener('hashchange', hash);
      window.removeEventListener('focus', refresh);
    };
  }, []);
  useLocaleCarry(
    'library',
    () => ({ tab, term, limit }),
    (v) => {
      if (!v || typeof v !== 'object') return;
      const state = v as { tab: Shelf; term: string; limit: number };
      if (
        shelfIds.includes(state.tab) &&
        typeof state.term === 'string' &&
        state.term.length <= 200 &&
        Number.isInteger(state.limit) &&
        state.limit >= pageSize &&
        state.limit <= 2500
      ) {
        select(state.tab);
        search(state.term);
        show(state.limit);
      }
    },
  );
  function switchShelf(key: Shelf) {
    select(key);
    search('');
    show(pageSize);
    const url = new URL(location.href);
    url.hash = key;
    history.replaceState(null, '', url.href);
  }
  function download() {
    const latest = loadProgress();
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(latest, null, 2)], { type: 'application/json' }),
    );
    const a = document.createElement('a');
    a.href = url;
    a.download = 'ai-wiki-learning.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function store(before: Progress, after: Progress, action: 'remove' | 'import') {
    if (!sameRecord(before, loadProgress())) {
      display(loadProgress());
      notify(conflict);
      return false;
    }
    if (!saveProgress(after)) {
      notify(failed);
      return false;
    }
    display(after);
    remember({ before, after, shelf: tab, removal: action === 'remove' });
    removing(action === 'remove');
    return true;
  }
  async function upload(f: File | undefined) {
    if (!f || busy) return;
    removing(false);
    wait(true);
    const before = loadProgress();
    try {
      if (f.size > exportLimit) throw Error('size');
      const data = parseProgress(JSON.parse(await f.text()));
      if (
        [...data.read, ...data.bookmarks, ...Object.keys(data.quizzes)].some(
          (id) => !Object.hasOwn(articles, id),
        )
      )
        throw Error('topic');
      if (
        [
          ...(data.paperBookmarks ?? []),
          ...(data.paperRead ?? []),
          ...Object.keys(data.paperChecks ?? {}),
        ].some((id) => !Object.hasOwn(noteTitles, 'papers/' + id))
      )
        throw Error('paper');
      if (Object.keys(data.projects).some((id) => !projectIds.includes(id))) throw Error('project');
      if ([...data.lessons, ...(data.lessonBookmarks ?? [])].some((id) => !course.includes(id)))
        throw Error('lesson');
      for (const [i, name] of groups.entries())
        if (Object.keys(data[name] ?? {}).some((id) => !tasks[i]!.some((row) => row.id === id)))
          throw Error(name);
      if (Object.keys(data.notes ?? {}).some((id) => !Object.hasOwn(titles, id)))
        throw Error('note');
      if (!store(before, data, 'import')) return;
      switchShelf(initialShelf(data));
      notify(t('Learning progress imported.', '学习记录已导入。'));
    } catch {
      notify(
        t(
          'Import failed. Use a version 1 JSON export from this site (up to 1 MB). Existing records were not replaced.',
          '导入失败。请使用本站导出的版本 1 JSON 文件（不超过 1 MB）。原有记录未被替换。',
        ),
      );
    } finally {
      wait(false);
      if (file.current) file.current.value = '';
    }
  }
  function remove(item: string) {
    if (tab === 'notes') return;
    const key = item.startsWith('papers/')
      ? tab === 'read'
        ? 'paperRead'
        : 'paperBookmarks'
      : tab === 'read'
        ? 'read'
        : item.startsWith('learn/')
          ? 'lessonBookmarks'
          : 'bookmarks';
    const before = loadProgress();
    removing(true);
    if (!sameRecord(before, p)) {
      display(before);
      notify(conflict);
      return;
    }
    const after = {
      ...before,
      [key]: (before[key] ?? []).filter((id) => id !== item.split('/')[1]),
    };
    if (store(before, after, 'remove')) {
      notify(
        tab === 'read'
          ? t('Read mark removed.', '已取消已读。')
          : t('Bookmark removed.', '已移除收藏。'),
      );
      requestAnimationFrame(() => undoButton.current?.focus({ preventScroll: true }));
    }
  }
  function restore() {
    if (!undo) return;
    if (!sameRecord(undo.after, loadProgress())) {
      display(loadProgress());
      remember(undefined);
      notify(conflict);
      return;
    }
    if (!saveProgress(undo.before)) {
      notify(failed);
      return;
    }
    display(undo.before);
    if (!undo.removal || tab !== undo.shelf) switchShelf(undo.shelf);
    remember(undefined);
    notify(t('Previous progress restored.', '已恢复先前的记录。'));
    if (removeStatus) finder.current?.focus({ preventScroll: true });
  }
  function row(item: string) {
    const [section = '', id = ''] = item.split('/');
    const view = tab === 'notes';
    const note = p.notes?.[item];
    const topic =
      section === 'wiki'
        ? id
        : section === 'learn'
          ? lessons.find((s) => s.id === id)?.topic
          : undefined;
    const thumb = topic ? articles[topic] : null;
    const image = thumb
      ? { id: topic + '-1', cover: { volume: thumb[2], index: thumb[3], length: thumb[4] } }
      : null;
    const href = `/${locale}/${item}/` + (view ? '#notebook' : '');
    return (
      <div className="desk-book" key={item}>
        <a href={href}>
          <span className="desk-cover">
            {image ? <DiagramCover item={image} /> : <FileText size={31} />}
          </span>
          <span className="desk-book-title">
            <strong>{titles[item]}</strong>
            {!view && note ? (
              <span className="desk-note-peek" dir="auto">
                {note}
              </span>
            ) : (
              <small>
                {labels[section]}
                {section === 'papers' &&
                  p.paperChecks?.[id] !== undefined &&
                  ' · ' +
                    (p.paperChecks[id]
                      ? t('Prediction correct', '预测正确')
                      : t('Try the prediction again', '可重试预测'))}
                {section === 'wiki' &&
                  p.quizzes[id] === true &&
                  ' · ' + t('Check passed', '自测答对')}
                {section === 'learn' && p.lessons.includes(id) && ' · ' + t('Finished', '已学完')}
              </small>
            )}
          </span>
          {view && <ChevronRight size={19} />}
        </a>
        {view ? (
          <p dir="auto">{note}</p>
        ) : (
          <button
            type="button"
            className="desk-remove"
            onClick={() => remove(item)}
            aria-label={
              (tab === 'read'
                ? t('Remove read mark for ', '取消已读 ')
                : t('Remove bookmark for ', '移除收藏 ')) + titles[item]
            }
            title={tab === 'read' ? t('Mark unread', '标成未读') : t('Remove bookmark', '移除收藏')}
          >
            {tab === 'read' ? <Check size={21} /> : <Bookmark size={21} fill="currentColor" />}
          </button>
        )}
      </div>
    );
  }
  const hasItems = all[tab].length > 0;
  const exampleKeys = ['transformer', 'backpropagation', 'gradient-descent'];
  const banner = (
    <div className="desk-notice">
      <p role="status" className="status-line">
        {message}
      </p>
      {undo && (
        <button ref={undoButton} onClick={restore} type="button">
          <Undo2 size={17} />
          {undo.removal ? t('Undo removal', '撤销移除') : t('Undo import', '撤销导入')}
        </button>
      )}
    </div>
  );
  const savedLessons = visible.filter((k) => k.startsWith('learn/'));
  const selectedShelf = shelvesLabels[tab];
  return (
    <div className="desk" data-ready={ready}>
      <header className="desk-header">
        <div>
          <h1>{t('My learning', '我的学习')}</h1>
          <p>
            {t(
              'Your lessons, saved reading and practice in this browser.',
              '课程、阅读和练习记录都保存在当前浏览器。',
            )}
          </p>
        </div>
        <div className="desk-files">
          <button
            type="button"
            onClick={() => file.current?.click()}
            disabled={busy || !ready}
            aria-describedby="desk-privacy"
          >
            <FolderOpen size={20} />
            {t('Import progress', '导入学习记录')}
          </button>
          <button
            type="button"
            onClick={download}
            disabled={!ready}
            aria-describedby="desk-privacy"
          >
            <Download size={20} />
            {t('Export progress', '导出学习记录')}
          </button>
          <input
            hidden
            accept=".json,application/json"
            type="file"
            ref={file}
            onChange={(e) => void upload(e.target.files?.[0])}
          />
        </div>
      </header>
      <div className="desk-privacy">
        <button
          type="button"
          aria-expanded={details}
          aria-controls="desk-privacy"
          onClick={() => expand((v) => !v)}
        >
          <Info size={16} />
          {t(
            'Import replaces local progress. Exports include notes.',
            '导入会替换本地记录。导出文件包含笔记。',
          )}
        </button>
        <p id="desk-privacy" hidden={!details}>
          {t(
            'Anyone sharing this browser profile can see your notes. Clearing site data erases your records. Keep a private copy of your export. You can undo the latest import on this page until another change or reload.',
            '共用此浏览器个人资料的人也能看到你的笔记。清除网站数据会删除记录。请妥善保管备份。重新加载或再次改动前，可以在本页撤销刚才的导入。',
          )}
        </p>
      </div>
      {!removeStatus && banner}
      <nav className="desk-jump" aria-label={t('Go to', '跳转')}>
        <a href="#library">
          <Bookmark size={16} />
          {t('My library', '我的书架')}
        </a>
        <a href="#practice">
          <Clock3 size={16} />
          {t('Practice', '练习')}
          {due.length > 0 && ' · ' + t(due.length + ' due', due.length + ' 题待复习')}
        </a>
      </nav>
      <div className="desk-columns">
        <section className="desk-course">
          <div className="desk-hours" aria-hidden="true"></div>
          <div className="desk-open">
            <p>
              {next
                ? t(
                    'Lesson ' + current + ' of ' + total,
                    '第 ' + current + ' 课，共 ' + total + ' 课',
                  )
                : t('Course complete', '短课已学完')}
            </p>
            <h2>{currentTitle}</h2>
            <a href={courseLink}>
              {next
                ? finished.length
                  ? t('Continue lesson', '继续学习')
                  : t('Start lesson', '开始第一课')
                : t('Review lessons', '复习短课')}
              <ArrowRight size={22} />
            </a>
            <div className="desk-meter lab-stat">
              <span>
                <i style={{ width: (finished.length * 100) / total + '%' }} />
              </span>
              <strong>
                {finished.length} / {total}
              </strong>
              <span className="sr-only">{t('Lessons done', '学完的课')}</span>
            </div>
          </div>
        </section>
        <section className="desk-library" id="library">
          <span id="notes" className="desk-anchor" />
          <span id="read" className="desk-anchor" />
          <span id="saved" className="desk-anchor" />
          <div className="desk-library-head">
            <h2>{t('My library', '我的书架')}</h2>
            <nav aria-label={t('My library', '我的书架')}>
              {shelfIds.map((k) => (
                <button
                  type="button"
                  key={k}
                  aria-pressed={tab === k}
                  onClick={() => switchShelf(k)}
                >
                  {shelvesLabels[k]} <small>{all[k].length}</small>
                </button>
              ))}
            </nav>
            <label>
              <Search size={18} />
              <input
                type="search"
                aria-label={t('Search my library', '搜索我的书架')}
                ref={finder}
                value={term}
                placeholder={t('Find a title or note', '查找标题或笔记')}
                maxLength={200}
                onChange={(e) => {
                  search(e.target.value);
                  show(pageSize);
                }}
              />
              {term && (
                <button
                  type="button"
                  title={t('Clear search', '清空搜索')}
                  onClick={() => {
                    search('');
                    show(pageSize);
                    finder.current?.focus();
                  }}
                >
                  <X size={18} />
                </button>
              )}
            </label>
          </div>
          {removeStatus && banner}
          <span className="sr-only" aria-live="polite">
            {selectedShelf} · {found.length}
          </span>
          <div className={tab === 'notes' ? 'notebook-list' : 'topic-list'}>
            {tab === 'saved' && savedLessons.length > 0 && (
              <section id="saved-lessons" aria-label={t('Saved lessons', '收藏的课程')}>
                {savedLessons.map(row)}
              </section>
            )}
            {visible.filter((k) => tab !== 'saved' || !k.startsWith('learn/')).map(row)}
            {!hasItems && (
              <div className="desk-empty">
                {tab === 'notes' ? (
                  <NotebookPen size={28} />
                ) : tab === 'read' ? (
                  <BookOpen size={28} />
                ) : (
                  <Bookmark size={28} />
                )}
                <div>
                  <h3>
                    {tab === 'notes'
                      ? t('Keep a question for later', '把问题记下来')
                      : tab === 'read'
                        ? t('Keep track of your reading', '记下读过的文章')
                        : t('Save a lesson, article or paper', '收藏课程、文章或论文')}
                  </h3>
                  <span>
                    {tab === 'notes'
                      ? t(
                          'Open Study note on a lesson, article, project, explainer, paper or lab. Both languages share the note.',
                          '在短课、文章、项目、图解、论文或实验里打开“记笔记”。中英文共用同一条笔记。',
                        )
                      : tab === 'read'
                        ? t(
                            'Choose Mark as read on an article or paper. Answers have their own record.',
                            '在文章或论文里标为已读。阅读和答题分别计数。',
                          )
                        : t(
                            'Use the bookmark beside a title. Your saved pages will appear here in both languages.',
                            '点标题旁的书签。收藏的页面会出现在这里，中英文都能打开。',
                          )}
                  </span>
                </div>
              </div>
            )}
            {!!term && hasItems && !found.length && (
              <div className="desk-empty">
                {t(
                  'No matches in this list. Try a different title or a word from a note.',
                  '本列表没有匹配结果。可以换个标题或试试笔记里的词。',
                )}
              </div>
            )}
          </div>
          {!hasItems && (
            <div className="desk-suggest">
              <h3>{t('Explore a diagram', '挑一张图看看')}</h3>
              <div>
                {exampleKeys.map((id) => {
                  const e = articles[id]!;
                  return (
                    <a key={id} href={`/${locale}/wiki/${id}/#diagram`}>
                      <span className="desk-cover">
                        <DiagramCover
                          item={{
                            id: id + '-1',
                            cover: { volume: e[2], index: e[3], length: e[4] },
                          }}
                        />
                      </span>
                      <strong>{e[0]}</strong>
                    </a>
                  );
                })}
              </div>
            </div>
          )}
          {found.length > limit && (
            <button className="desk-load" type="button" onClick={() => show((v) => v + pageSize)}>
              {t('Show more', '继续显示')} · {visible.length} / {found.length}
            </button>
          )}
          <a className="desk-browse" href={`/${locale}/catalogue/`}>
            <Layers size={19} />
            {t('Browse the encyclopedia', '浏览百科')}
            <ArrowRight size={18} />
          </a>
        </section>
        <aside className="desk-practice" id="practice">
          <header>
            <h2>{t('Practice', '练习')}</h2>
            <a className="desk-due" href={practice + (due.length ? '?due=1' : '')}>
              <Clock3 size={18} />
              {due.length
                ? t(due.length + ' due for review', due.length + ' 题待复习')
                : t('Review lessons', '复习短课')}
            </a>
          </header>
          <p>
            {t(
              'Each score links to a missed task first, then a new one.',
              '先回到上次答错的题，再试新题。',
            )}
          </p>
          {groups.map((field, i) => {
            const group = tasks[i]!;
            const result = recommend(
              group.map((r) => r.id),
              p[field],
            );
            const target = group.find((r) => r.id === result.next) ?? group[0]!;
            const aria = practiceRows[i] + ' · ' + result.n + ' / ' + result.size;
            const hint = result.next
              ? (result.retry ? t('Try again', '再试一次') : t('Up next', '下一项')) +
                ' · ' +
                target.title
              : t('All checks passed. Revisit the first task.', '全部通过。回到第一项温习。');
            return (
              <a
                key={field}
                className="desk-task"
                aria-label={taskNames[i] + '. ' + aria + '. ' + hint}
                data-track={field}
                href={'/' + locale + '/' + target.href}
              >
                <span className="desk-art" aria-hidden="true" />
                <div>
                  <h3>
                    {taskNames[i]}
                    <ChevronRight size={20} />
                  </h3>
                  <p>{result.n > 0 || result.retry ? hint : taskCopy[i]}</p>
                  <div className="desk-meter">
                    <span>
                      <i style={{ width: (result.n * 100) / result.size + '%' }} />
                    </span>
                    <strong>
                      {result.n} / {result.size}
                    </strong>
                  </div>
                </div>
              </a>
            );
          })}
          <section className="desk-papers" aria-labelledby="prediction-progress">
            <div>
              <h3 id="prediction-progress">{t('Paper predictions', '论文预测练习')}</h3>
              <a href={`/${locale}/papers/#browse`}>
                {t('Library', '论文库')} <ArrowRight size={15} aria-hidden />
              </a>
            </div>
            <p>
              {t(
                `${paperStats.attempted} of ${paperStats.size} tried · ${paperStats.correct} correct on the latest attempt`,
                `已试 ${paperStats.attempted} / ${paperStats.size} 篇 · 最近一次答对 ${paperStats.correct} 篇`,
              )}
            </p>
            <div className="desk-prediction-bar" aria-hidden>
              <b style={{ width: `${(100 * paperStats.correct) / (paperStats.size || 1)}%` }}></b>
              <i style={{ width: `${(100 * paperStats.retry) / (paperStats.size || 1)}%` }}></i>
            </div>
            {paperStats.next && (
              <a className="desk-next-paper" href={`/${locale}/papers/${paperStats.next}/#predict`}>
                <span>
                  {paperStats.retry
                    ? t('Try again', '再试一次')
                    : t('Next prediction', '下一道预测题')}
                </span>
                <strong lang="en">{noteTitles['papers/' + paperStats.next]}</strong>
                <ArrowRight size={17} aria-hidden />
              </a>
            )}
            <footer>
              <a href={`/${locale}/papers/?list=read#browse`}>
                {t('Read', '已读')} · {p.paperRead?.length ?? 0}
              </a>
              <a href={`/${locale}/papers/?list=saved#browse`}>
                {t('Saved', '收藏')} · {p.paperBookmarks?.length ?? 0}
              </a>
              {paperStats.retry > 0 && (
                <a href={`/${locale}/papers/?list=retry#browse`}>
                  {t('Retry', '待重试')} · {paperStats.retry}
                </a>
              )}
            </footer>
          </section>
          <div className="desk-marks">
            <div className="lab-stat">
              <strong>{p.read.length}</strong>
              <span>{t('Read topics', '已读主题')}</span>
            </div>
            <div className="lab-stat">
              <strong>{p.bookmarks.length}</strong>
              <span>{t('Article bookmarks', '收藏的文章')}</span>
            </div>
            <div className="lab-stat">
              <strong>{Object.values(p.quizzes).filter(Boolean).length}</strong>
              <span>{t('Knowledge checks passed', '通过的知识检查')}</span>
            </div>
            <a href={`/${locale}/projects/`} className="lab-stat">
              <strong>{Object.values(p.projects).filter(Boolean).length}</strong>
              <span>
                {t('Self-marked project completions', '自己标记达标的项目')}{' '}
                <ArrowRight size={15} />
              </span>
            </a>
          </div>
        </aside>
      </div>
    </div>
  );
}

export default withReadyControls(LearningDashboard);
