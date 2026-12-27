import type { ReadingGuide } from './reading-guide';

export type Panel = 'start' | 'compare' | 'example' | 'evidence' | 'check';
export type WalkState = {
  page: Panel;
  first?: number;
  second?: number;
  diagram?: number;
  step?: number;
  setting?: number;
  labs?: boolean;
};
const keys = ['walk', 'frames', 'walkStep', 'dial', 'diagram', 'walkLabs'] as const;

/** Share only the fixed page and the teaching step. Never serialize user
 * inputs, code, quiz answers, tracking parameters or bookmark state. */
export function walkLink(href: string, state: WalkState, switchLanguage = false) {
  const source = new URL(href);
  const url = new URL(source.pathname, source.origin);
  if (switchLanguage) {
    url.search = source.search;
    url.hash = source.hash;
    url.pathname = url.pathname.replace(/^\/(zh|en)\//, (_, l) => (l === 'zh' ? '/en/' : '/zh/'));
  }
  for (const k of keys) url.searchParams.delete(k);
  url.searchParams.set('walk', state.page);
  if (state.labs) url.searchParams.set('walkLabs', '1');
  if (state.page === 'compare' && state.diagram)
    url.searchParams.set('diagram', String(state.diagram + 1));
  if (state.page === 'compare' && state.first !== undefined && state.second !== undefined)
    url.searchParams.set('frames', `${state.first + 1}.${state.second + 1}`);
  if ((state.page === 'example' || state.page === 'evidence') && state.step !== undefined)
    url.searchParams.set('walkStep', String(state.step + 1));
  if (state.page === 'example' && state.setting !== undefined)
    url.searchParams.set('dial', String(state.setting));
  return url.href;
}

export function readWalkLink(url: URL): WalkState | undefined {
  const p = url.searchParams.get('walk');
  if (p !== 'start' && p !== 'example' && p !== 'compare' && p !== 'check' && p !== 'evidence')
    return;
  const frames = /^([1-9]\d{0,3})\.([1-9]\d{0,3})$/.exec(url.searchParams.get('frames') ?? '');
  const step = url.searchParams.get('walkStep') ?? '';
  const diagram = url.searchParams.get('diagram') ?? '';
  const dial = url.searchParams.get('dial') ?? '';
  return {
    page: p,
    ...(url.searchParams.get('walkLabs') === '1' ? { labs: true } : {}),
    ...(/^[1-9]\d?$/.test(diagram) ? { diagram: Number(diagram) - 1 } : {}),
    ...(/^\d{1,3}$/.test(dial) ? { setting: Number(dial) } : {}),
    ...(frames ? { first: Number(frames[1]) - 1, second: Number(frames[2]) - 1 } : {}),
    ...(/^[1-9]\d{0,3}$/.test(step) ? { step: Number(step) - 1 } : {}),
  };
}

export function initReadingGuide() {
  const buttons = document.querySelectorAll<HTMLButtonElement>('[data-reader-open]');
  const template = document.querySelector<HTMLTemplateElement>('template[data-reading-guide]');
  if (!template || !buttons.length) return;
  const zh = document.documentElement.lang === 'zh';
  let busy = false;
  let saved: WalkState | undefined;
  let savedLabs: WalkState | undefined;
  const lab = document.querySelector<HTMLTemplateElement>('template[data-lab-guide]');
  async function launch(trigger: HTMLButtonElement, state: WalkState) {
    if (busy || document.querySelector('dialog[open]')) return;
    busy = true;
    const dialog = document.createElement('dialog');
    dialog.setAttribute('aria-label', zh ? '本页导读' : 'Page guide');
    dialog.dataset.pagefindIgnore = '';
    dialog.className = 'page-guide';
    const wait = document.createElement('p');
    wait.className = 'reader-wait';
    wait.setAttribute('role', 'status');
    wait.textContent = zh ? '正在打开导读…' : 'Opening guide…';
    const close = document.createElement('button');
    close.type = 'button';
    close.textContent = zh ? '关闭' : 'Close';
    close.onclick = () => dialog.close();
    wait.append(close);
    dialog.append(wait);
    document.body.append(dialog);
    let cleanup: (() => void) | undefined;
    let following = false;
    dialog.addEventListener(
      'close',
      () => {
        cleanup?.();
        dialog.remove();
        busy = false;
        if (!following) trigger.focus({ preventScroll: true });
      },
      { once: true },
    );
    dialog.addEventListener('click', (e) => {
      if (e.target !== dialog) return;
      const b = dialog.getBoundingClientRect();
      if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)
        dialog.close();
    });
    dialog.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        following = true;
        dialog.close();
      } else if (!e.ctrlKey && !e.metaKey && !e.altKey && e.key !== 'Escape') e.stopPropagation();
    });
    dialog.showModal();
    try {
      const { mountGuide } = await import('../components/guide/PageGuide');
      if (!dialog.open) return;
      const source = state.labs && lab ? lab.dataset.labGuide! : template!.dataset.readingGuide!;
      if (!lab) delete state.labs;
      const data = JSON.parse(source) as ReadingGuide;
      cleanup = mountGuide(
        dialog,
        data,
        state,
        (s) => {
          if (s.labs) savedLabs = s;
          else saved = s;
        },
        () => {
          following = true;
          dialog.close();
        },
      );
    } catch {
      if (!dialog.open) return;
      wait.firstChild!.textContent = zh
        ? '导读未能载入。可以继续读正文，稍后再试。'
        : 'Could not load the guide. Keep reading and try again later.';
    }
  }
  for (const button of buttons) {
    button.disabled = false;
    button.addEventListener(
      'click',
      () =>
        void launch(
          button,
          button.dataset.readerOpen === 'labs'
            ? (savedLabs ?? { page: 'start', labs: true })
            : button.dataset.readerOpen === 'compare'
              ? { ...saved, page: 'compare' }
              : button.dataset.readerOpen === 'example'
                ? { ...saved, page: 'example' }
                : (saved ?? { page: 'start' }),
        ),
    );
  }
  document.addEventListener('keydown', (e) => {
    if (
      e.key !== '?' ||
      e.defaultPrevented ||
      e.isComposing ||
      e.repeat ||
      e.metaKey ||
      e.ctrlKey ||
      e.altKey ||
      document.body.classList.contains('menu-open')
    )
      return;
    if (
      e.target instanceof Element &&
      e.target.closest(
        'input,select,textarea,[contenteditable],[role=textbox],dialog,.cm-editor,.monaco-editor',
      )
    )
      return;
    if (document.querySelector('dialog[open]')) return;
    e.preventDefault();
    void launch(buttons[0]!, saved ?? { page: 'start' });
  });
  const url = new URL(location.href);
  const state = readWalkLink(url);
  if (state) {
    for (const key of keys) url.searchParams.delete(key);
    history.replaceState(history.state, '', url);
    void launch(
      state.labs
        ? (document.querySelector<HTMLButtonElement>('[data-reader-open=labs]') ?? buttons[0]!)
        : buttons[0]!,
      state,
    );
  }
}
