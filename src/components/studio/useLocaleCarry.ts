import { useEffect, useRef } from 'react';
/** One-tab, one-use language handoff. No learner edits go in the URL.
 * Keep settings optional so model loading still works with storage disabled.
 * Restore must validate all fields before setting React state. */
export function useLocaleCarry<T>(id: string, get: () => T, restore: (value: unknown) => void) {
  const current = useRef({ get, restore });
  useEffect(() => {
    current.current = { get, restore };
  });
  useEffect(() => {
    if (!id) return;
    const key = 'aiwiki:explainer:locale:1:' + id;
    const url = new URL(location.href);
    if (url.searchParams.getAll('resume').includes(id)) {
      url.searchParams.delete('resume', id);
      history.replaceState(history.state, '', url.href);
      try {
        const value = sessionStorage.getItem(key);
        sessionStorage.removeItem(key);
        if (value && value.length < 500000) {
          const { at, payload } = JSON.parse(value);
          if (Number.isFinite(at) && at <= Date.now() && Date.now() - at < 60000)
            current.current.restore(payload);
        }
      } catch {
        /* Fall back to this language's defaults. */
      }
    }
    function carry(e: MouseEvent) {
      const language =
        e.target instanceof Element
          ? e.target.closest<HTMLAnchorElement>('a[data-language-switch],a[data-guide-language]')
          : null;
      if (
        !language ||
        e.button ||
        e.ctrlKey ||
        e.shiftKey ||
        e.altKey ||
        e.metaKey ||
        e.defaultPrevented
      )
        return;
      try {
        const payload = current.current.get();
        if (payload == null) return;
        const value = JSON.stringify({ at: Date.now(), payload });
        if (value.length >= 500000) return;
        sessionStorage.setItem(key, value);
        const url = new URL(language.href);
        if (!url.searchParams.getAll('resume').includes(id)) url.searchParams.append('resume', id);
        language.href = url.href;
      } catch {
        /* A browser can block storage. The language link still works. */
      }
    }
    document.addEventListener('click', carry);
    return () => document.removeEventListener('click', carry);
  }, [id]);
}
