import { bookmarkLesson, loadProgress } from './progress';

/** Follow a page's anchors with keyboard, mouse, hash navigation and scroll.
 * Read all rectangles once per frame. Never change the URL while scrolling. */
export function activeSections(nav: HTMLElement, rail?: HTMLElement) {
  const entries = [...nav.querySelectorAll<HTMLAnchorElement>('a[href^="#"]')]
    .map((link) => ({
      link,
      target: document.getElementById(decodeURIComponent(link.hash.slice(1))),
    }))
    .filter((e) => e.target);
  let pending = false,
    last = -1;
  const update = () => {
    pending = false;
    const top =
      document.querySelector('.header')!.getBoundingClientRect().height +
      (rail ? 0 : nav.offsetHeight) +
      62;
    let i = 0;
    for (let j = 0; j < entries.length; j++)
      if (entries[j]!.target!.getBoundingClientRect().top <= top) i = j;
    if (i === last || !entries.length) return;
    last = i;
    entries.forEach(({ link }, j) => {
      if (i === j) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    if (rail) {
      rail.querySelector('[data-page-step]')!.textContent = String(i + 1);
      rail.style.setProperty('--progress', `${(100 * (i + 1)) / entries.length}%`);
      const focused = entries[i]?.link;
      if (focused && rail.scrollHeight > rail.clientHeight) {
        const r = rail.getBoundingClientRect(),
          l = focused.getBoundingClientRect();
        if (l.top < r.top || l.bottom > r.bottom) rail.scrollTop += l.top - r.top - r.height / 2;
      }
    }
  };
  const schedule = () => {
    if (!pending) {
      pending = true;
      requestAnimationFrame(update);
    }
  };
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule);
  window.addEventListener('load', schedule);
  window.addEventListener('pageshow', schedule);
  new ResizeObserver(schedule).observe(document.body);
  schedule();
}

export function initReader() {
  const lesson = document.querySelector<HTMLElement>('[data-lesson-id]')!;
  const id = lesson.dataset.lessonId!;
  const save = lesson.querySelector<HTMLButtonElement>('.save-lesson')!;
  const status = lesson.querySelector<HTMLElement>('.save-state')!;
  const zh = document.documentElement.lang === 'zh';
  let timer = 0;
  const sync = () =>
    save.setAttribute(
      'aria-pressed',
      String(loadProgress().lessonBookmarks?.includes(id) ?? false),
    );
  save.addEventListener('click', () => {
    const success = bookmarkLesson(id);
    sync();
    const on = save.getAttribute('aria-pressed') === 'true';
    status.textContent = success
      ? on
        ? zh
          ? '已收藏到“我的学习”'
          : 'Saved in My learning'
        : zh
          ? '已取消收藏'
          : 'Removed from saved lessons'
      : zh
        ? '浏览器无法保存更改。'
        : 'Your browser could not save the change.';
    status.hidden = false;
    window.clearTimeout(timer);
    timer = window.setTimeout(() => {
      status.hidden = true;
    }, 2700);
  });
  window.addEventListener('storage', sync);
  window.addEventListener('pageshow', sync);
  sync();
  activeSections(lesson.querySelector('.reader-nav')!);
  const sidebar = document.getElementById('sidebar')!;
  const current = sidebar.querySelector<HTMLElement>('.course-rail [aria-current]');
  if (current) {
    const bottom = current.getBoundingClientRect().bottom;
    if (bottom > innerHeight - 54) sidebar.scrollTop += bottom - innerHeight + 96;
  }
}
