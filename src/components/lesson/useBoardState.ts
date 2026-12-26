import { useLocaleCarry } from '../studio/useLocaleCarry';

export function integer(value: unknown, max: number, min = 0): value is number {
  return typeof value === 'number' && Number.isInteger(value) && min <= value && value <= max;
}

/** A one-use, tab-local language switch. Each board checks its own ranges and
 * linked fields before restoring. Transient playback always resumes paused. */
export function useBoardState<T extends Record<string, unknown>>(
  name: string,
  state: T,
  restore: (s: { [K in keyof T]: unknown }) => void,
) {
  useLocaleCarry(
    'board-' + name,
    () => state,
    (saved) => {
      if (saved && typeof saved === 'object' && !Array.isArray(saved))
        restore(saved as { [K in keyof T]: unknown });
    },
  );
}
