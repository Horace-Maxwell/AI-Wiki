/** Layout can move a hash target after the browser has followed it (formula
 * wrappers, font loading, and progressively enhanced paper illustrations).
 * Keep native positioning usable even if a diagram request stalls. Stop
 * checking as soon as the reader takes over. Respect restored history. */
export function settleFragment(
  target?: HTMLElement,
  topInset = 0,
  diagram?: Promise<void>,
  landing = target,
) {
  const hash = location.hash;
  if (
    !target ||
    !landing ||
    !hash ||
    '#' + target.id !== hash ||
    performance
      .getEntriesByType('navigation')
      .some((entry) => (entry as PerformanceNavigationTiming).type === 'back_forward')
  )
    return;
  const intent = new AbortController();
  const cancel = () => intent.abort();
  for (const event of ['pointerdown', 'wheel', 'keydown', 'touchstart', 'pagehide', 'hashchange']) {
    window.addEventListener(event, cancel, { once: true, passive: true, signal: intent.signal });
  }
  // Assistive navigation can move focus without a preceding pointer or key event.
  window.addEventListener(
    'focusin',
    (event) => {
      if (event.target !== target && event.target !== landing) cancel();
    },
    { signal: intent.signal },
  );
  const loaded =
    document.readyState === 'complete'
      ? Promise.resolve()
      : new Promise<void>((resolve) =>
          window.addEventListener('load', () => resolve(), { once: true }),
        );
  const ready = Promise.all([loaded, document.fonts.ready]);
  const check = (last: boolean) => {
    requestAnimationFrame(() => {
      if (intent.signal.aborted) return;
      if (last) cancel();
      if (!target.isConnected || !target.contains(landing) || location.hash !== hash) return;
      const box = landing.getBoundingClientRect();
      const visibleTop =
        Math.max(0, document.querySelector('header')?.getBoundingClientRect().bottom ?? 0) +
        topInset;
      if (box.top >= visibleTop - 1 && box.top < window.innerHeight * 0.78) return;
      if (topInset) window.scrollBy({ top: box.top - visibleTop - 14, behavior: 'instant' });
      else landing.scrollIntoView({ block: 'center', behavior: 'instant' });
    });
  };
  void ready.then(() => check(!diagram));
  if (diagram) void Promise.allSettled([ready, diagram]).then(() => check(true));
}
