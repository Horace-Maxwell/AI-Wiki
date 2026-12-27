import {
  Component,
  useCallback,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from 'react';
import { createRoot } from 'react-dom/client';
import {
  ArrowRight,
  ArrowLeft,
  BookOpen,
  Link2,
  Check,
  Languages,
  X,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import type { ReadingGuide } from '../../lib/reading-guide';
import { type Panel, type WalkState, walkLink } from '../../lib/open-guide';
import { CheckPoint, Example, Start, totalSteps } from './GuideContent';
import '../../styles/reading-guide.css';

type Props = {
  host: HTMLDialogElement;
  data: ReadingGuide;
  initial: WalkState;
  save: (s: WalkState) => void;
  follow: () => void;
};
function sections(data: ReadingGuide): { id: Panel; label: string }[] {
  const t = (en: string, zh: string) => (data.locale === 'en' ? en : zh);
  const result: { id: Panel; label: string }[] = [{ id: 'start', label: t('Idea', '思路') }];
  if (data.scene) result.push({ id: 'compare', label: t('Compare', '对比') });
  if (data.kind === 'article') result.push({ id: 'example', label: t('Details', '精读') });
  if (data.kind === 'paper') result.push({ id: 'evidence', label: t('Evidence', '证据') });
  else if (!data.scene && data.kind !== 'route') {
    const example = (
      {
        lab: t('Two runs', '两次运行'),
        lesson: t('Steps', '拆解'),
        study: t('Steps', '拆解'),
        project: t('Code', '代码'),
        explainer: t('Try it', '试一试'),
      } as Partial<Record<ReadingGuide['kind'], string>>
    )[data.kind]!;
    result.push({ id: 'example', label: example });
  }
  result.push({ id: 'check', label: t('Check', '自测') });
  return result;
}
class PanelBoundary extends Component<{ children: ReactNode; zh: boolean }, { error: boolean }> {
  state = { error: false };
  static getDerivedStateFromError() {
    return { error: true };
  }
  render() {
    return this.state.error ? (
      <p role="alert">
        {this.props.zh
          ? '这部分暂时无法载入。可继续看其他步骤，或回到正文。'
          : 'This step could not load. Try a different step or return to the page.'}
      </p>
    ) : (
      this.props.children
    );
  }
}
function PageGuide({ host, data, initial, save, follow }: Props) {
  const zh = data.locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const tabs = sections(data);
  const n = totalSteps(data);
  const [state, set] = useState<WalkState>(() => ({
    ...initial,
    step: Math.min(initial.step ?? 0, n - 1),
    diagram: Math.min(initial.diagram ?? 0, data.extra?.length ?? 0),
    page: tabs.some((x) => x.id === initial.page) ? initial.page : 'start',
  }));
  const update = useCallback(
    (patch: Partial<WalkState>) => set((old) => ({ ...old, ...patch })),
    [],
  );
  const [word, define] = useState<number | null>(null);
  const [copied, mark] = useState('');
  const [manual, copy] = useState('');
  const closeRef = useRef<HTMLButtonElement>(null);
  const card = useRef<HTMLDivElement>(null);
  const termFrom = useRef<HTMLElement | null>(null);
  const manualRef = useRef<HTMLInputElement>(null);
  const text = useRef<HTMLDivElement>(null);
  const step = state.step ?? 0;
  const selected = tabs.findIndex((x) => x.id === state.page);
  const multi = state.page === 'example' || state.page === 'evidence';
  const final = selected === tabs.length - 1;
  const showBack = multi && step > 0;
  const more = multi && step < n - 1;
  const address = walkLink(location.href, state);
  const language = walkLink(location.href, state, true);
  const hide = useCallback(() => {
    define(null);
    if (termFrom.current?.isConnected) termFrom.current.focus({ preventScroll: true });
  }, []);
  useLayoutEffect(() => {
    closeRef.current?.focus({ preventScroll: true });
    host.setAttribute('aria-labelledby', 'rg-title');
  }, [host]);
  useEffect(() => {
    save(state);
  }, [save, state]);
  useEffect(() => {
    if (!copied) return;
    const timer = setTimeout(() => mark(''), 2600);
    return () => clearTimeout(timer);
  }, [copied]);
  useEffect(() => {
    copy('');
    mark('');
  }, [address]);
  useLayoutEffect(() => {
    if (manual) manualRef.current?.select();
  }, [manual]);
  useLayoutEffect(() => {
    if (text.current) text.current.scrollTop = 0;
    define(null);
  }, [state.page, state.step]);
  useEffect(() => {
    if (word === null) return;
    const quit = (e: Event) => {
      e.preventDefault();
      hide();
    };
    host.addEventListener('cancel', quit);
    card.current?.focus({ preventScroll: true });
    return () => host.removeEventListener('cancel', quit);
  }, [word, host, hide]);
  function change(p: Panel) {
    update({ page: p });
  }
  function move(forward: boolean) {
    if (final && forward) {
      host.close();
      return;
    }
    if (forward ? more : showBack) {
      update({ step: step + (forward ? 1 : -1) });
      if (text.current) text.current.scrollTop = 0;
    } else {
      const tab = tabs[selected + (forward ? 1 : -1)];
      if (tab) change(tab.id);
    }
  }
  const jump = (i: number, from: HTMLElement) => {
    // Safari can leave focus on the body after a pointer click.
    termFrom.current = from;
    define(i);
  };
  const props = { data, state, update, follow, define: jump };
  const tabsText =
    state.page === 'example' && data.demo ? t('Next state', '下一步') : t('Next step', '下一步');
  const currentWord = word === null ? undefined : data.terms?.[word];
  const closeText = t('Close guide', '关闭导读');
  const shareText = t('Copy a link to this step', '复制这一步的链接');
  const back = t('Back', '上一步');
  async function share() {
    try {
      await navigator.clipboard.writeText(address);
      mark(address);
    } catch {
      copy(address);
    }
  }
  return (
    <div className="rg" data-kind={data.kind} data-panel={state.page}>
      <header className="rg-top">
        <div className="rg-name">
          <small>
            <BookOpen size={16} />
            {t('Page guide', '本页导读')} <kbd>?</kbd>
          </small>
          <h2 id="rg-title" title={data.title}>
            {data.title}
          </h2>
        </div>
        <div className="rg-actions">
          {data.terms?.length ? (
            <button
              className="rg-dict"
              aria-expanded={word !== null}
              aria-label={t('Terms in this example', '本例词义')}
              title={t('Terms in this example', '本例词义')}
              onClick={(e) => (word === null ? jump(0, e.currentTarget) : hide())}
            >
              <BookOpen size={18} />
              <span>{t('Terms', '词义')}</span>
              {word !== null ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
            </button>
          ) : null}
          <button onClick={share} aria-label={shareText} title={shareText}>
            {copied === address ? <Check size={20} /> : <Link2 size={20} />}
          </button>
          {data.kind === 'route' &&
          location.pathname.indexOf('/' + data.locale + '/') !== 0 ? null : (
            <a
              href={language}
              data-guide-language
              onClick={(e) => {
                if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
                e.currentTarget.href = walkLink(location.href, state, true);
                follow();
              }}
              aria-label={zh ? 'Read this step in English' : '用中文读这一步'}
              title={zh ? 'Read this step in English' : '用中文读这一步'}
            >
              <Languages size={19} />
              <span>{zh ? 'EN' : '中文'}</span>
            </a>
          )}
          <button
            onClick={() => host.close()}
            aria-label={closeText}
            title={closeText + ' (Esc)'}
            ref={closeRef}
          >
            <X size={22} />
          </button>
        </div>
      </header>
      <nav className="rg-tabs" aria-label={t('Guide sections', '导读步骤')}>
        {tabs.map(({ id, label }, i) => (
          <button
            data-walk={id}
            key={id}
            onClick={() => change(id)}
            aria-pressed={state.page === id}
          >
            <b>{i + 1}</b>
            <span>{label}</span>
          </button>
        ))}
      </nav>
      {manual && (
        <label className="rg-fallback">
          {t('Copy this address', '复制这个地址')}
          <input
            type="text"
            readOnly
            ref={manualRef}
            value={manual}
            onFocus={(e) => e.currentTarget.select()}
          />
        </label>
      )}
      <div
        className="rg-body"
        tabIndex={0}
        role="region"
        aria-label={tabs[selected]!.label}
        ref={text}
      >
        <PanelBoundary key={state.page} zh={zh}>
          {state.page === 'start' ? (
            <Start {...props} />
          ) : state.page === 'check' ? (
            <CheckPoint {...props} />
          ) : (
            <Example {...props} />
          )}
        </PanelBoundary>
      </div>
      {!!currentWord && (
        <div
          role="region"
          aria-label={t('Definition', '释义')}
          className="rg-pop"
          tabIndex={-1}
          ref={card}
        >
          <div>
            {data.terms!.map((w, i) => (
              <button key={i} onClick={() => define(i)} aria-pressed={i === word}>
                {w.term}
              </button>
            ))}
          </div>
          <p aria-live="polite">
            <strong>{currentWord.term}</strong> {currentWord.means}
          </p>
          <button onClick={hide} aria-label={t('Close definition', '关闭释义')}>
            <X size={18} />
          </button>
        </div>
      )}
      <footer className="rg-bottom">
        <button disabled={selected === 0} onClick={() => move(false)} className="rg-secondary">
          <ArrowLeft size={18} />
          {back}
        </button>
        <div role="status" className="rg-status">
          {copied === address ? (
            t('Link copied', '已复制链接')
          ) : showBack || more ? (
            `${step + 1} / ${n}`
          ) : (
            <span className="rg-tip">{t('Esc to close', '按 Esc 关闭')}</span>
          )}
        </div>
        <button className="rg-primary" onClick={() => move(true)}>
          {final
            ? t('Return to page', '返回正文')
            : more
              ? tabsText
              : t('Next', '接着看') + ' · ' + tabs[selected + 1]!.label}
          {final ? <Check size={19} /> : <ArrowRight size={18} />}
        </button>
      </footer>
    </div>
  );
}
export function mountGuide(
  host: HTMLDialogElement,
  data: ReadingGuide,
  initial: WalkState,
  save: Props['save'],
  follow: Props['follow'],
) {
  const root = createRoot(host, { identifierPrefix: 'rg-' });
  root.render(
    <PanelBoundary zh={data.locale === 'zh'}>
      <PageGuide {...{ host, data, initial, save, follow }} />
    </PanelBoundary>,
  );
  return () => root.unmount();
}
