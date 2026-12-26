/** Keep each React island in place as it expands. This also keeps Python
 * workers and transient slider values alive. A lesson only has one focus mode. */
export function enableBoards() {
  const zh = document.documentElement.lang === 'zh';
  document.querySelectorAll<HTMLElement>('[data-scene]').forEach((frame) => {
    const toggle = frame.querySelector<HTMLButtonElement>('[data-board-zoom]')!;
    const previous: HTMLElement[] = [];
    const title = toggle.title;
    const setOpen = (open: boolean) => {
      frame.classList.toggle('board-full', open);
      const action = open ? (zh ? '退出放大' : 'Close enlarged activity') : title;
      toggle.title = action;
      toggle.setAttribute('aria-label', action);
      toggle.setAttribute('aria-expanded', String(open));
      if (open) {
        frame.setAttribute('role', 'dialog');
        frame.setAttribute('aria-modal', 'true');
        let child: HTMLElement = frame;
        while (child.parentElement && child !== document.body) {
          for (const sibling of child.parentElement.children) {
            if (sibling !== child && sibling instanceof HTMLElement && !sibling.inert) {
              sibling.inert = true;
              previous.push(sibling);
            }
          }
          child = child.parentElement;
        }
        frame.scrollTop = 0;
      } else {
        frame.removeAttribute('role');
        frame.removeAttribute('aria-modal');
        previous.forEach((el) => (el.inert = false));
        previous.length = 0;
      }
      toggle.focus({ preventScroll: true });
    };
    toggle.addEventListener('click', () => setOpen(!frame.classList.contains('board-full')));
    frame.addEventListener('keydown', (event) => {
      if (!frame.classList.contains('board-full') || frame.querySelector('dialog:modal')) return;
      if (event.key === 'Escape') {
        event.preventDefault();
        setOpen(false);
      }
      if (event.key === 'Tab') {
        const focus = [
          ...frame.querySelectorAll<HTMLElement>(
            'input,textarea,button,summary,a[href],select,[tabindex="0"]',
          ),
        ].filter((x) => x.getClientRects().length && !x.matches(':disabled'));
        const last = focus.at(-1)!;
        if (document.activeElement === last && !event.shiftKey) {
          toggle.focus();
          event.preventDefault();
        } else if (document.activeElement === toggle && event.shiftKey) {
          last.focus();
          event.preventDefault();
        }
      }
    });
  });
}
