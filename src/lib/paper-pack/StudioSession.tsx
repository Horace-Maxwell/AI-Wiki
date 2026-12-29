/** Extra controls for the larger examples in the file:// edition. Use the
 * same small models and KaTeX options as the site. No requests or eval. */
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import katex from 'katex';
import type { Locale } from '../types';
import { demoFor, type PaperDemo } from '../../data/paper-experiments';
import { paperStart, paperFocusCount, paperModeCount, paperSolution } from '../paper-equations';
import { StudioWalk, studioAnswer as answer } from '../../components/studio/StudioWalk';
import { studioProgram } from '../studio-program';
import { readStudioPart, type PaperLabState } from '../paper-lab-url';

type Properties = {
  demo: PaperDemo;
  lang: Locale;
  state: PaperLabState;
  step?: number;
  select?: (i: number) => void;
};
function formula(tex: string, lang: Locale) {
  return (
    <div
      className="math"
      dir="ltr"
      tabIndex={0}
      role="group"
      aria-label={lang === 'en' ? 'Equation' : '公式'}
      dangerouslySetInnerHTML={{
        __html: katex.renderToString(tex, {
          displayMode: true,
          strict: 'error',
          output: 'htmlAndMathml',
          trust: false,
          throwOnError: true,
        }),
      }}
    />
  );
}
export function WorkedStudio({ demo, lang, state, step = 2, select }: Properties) {
  const { value, mode, focus } = state;
  const snap = studioProgram(demo, state, lang);
  const parts = paperSolution(demo.kind, value, mode, focus);
  return (
    <>
      <StudioWalk
        demo={demo}
        state={state}
        setting={snap.setting}
        lang={lang}
        step={step}
        select={select}
      />
      <div className="studio-math">
        {parts.map((part, i) => (
          <section key={i}>
            <h3>
              {i + 1} · {part[lang]}
            </h3>
            {formula(part.rule, lang)}
            {formula(part.value, lang)}
          </section>
        ))}
      </div>
    </>
  );
}

export function setupStudio(container: HTMLElement | null, lang: Locale, refresh: () => void) {
  const id = container?.dataset.studio;
  const demo = id && demoFor.get(id);
  if (!container || !demo) return;
  const t = (en: string, cn: string) => (lang === 'zh' ? cn : en);
  const root = createRoot(container);
  const controls = document.getElementById('variants')!;
  const { kind } = demo;
  const initial = paperStart(demo);
  if (kind === 'flash') initial.focus = 0;
  const params = new URL(location.href).searchParams;
  const at = (s: string, limit: number, otherwise: number) => {
    const raw = params.get(s);
    return raw && /^[1-9]\d?$/.test(raw) && Number(raw) <= limit ? Number(raw) - 1 : otherwise;
  };
  let step = readStudioPart(location.search);
  const pick = (index: number) => {
    step = index;
    refresh();
  };
  let mode = at('mode', paperModeCount(kind), initial.mode);
  let focus = at('focus', paperFocusCount(kind, demo.min), initial.focus);
  const modeTabs: HTMLButtonElement[] = [];
  const reset = document.getElementById('revert') as HTMLButtonElement;
  if (paperModeCount(kind) > 1) {
    const row = document.createElement('div');
    row.className = 'tabs';
    row.setAttribute('role', 'group');
    row.setAttribute(
      'aria-label',
      kind === 'attention'
        ? t('Attention mask', '注意力遮罩')
        : kind === 'ppo'
          ? t('Advantage', '优势')
          : t('Position shift', '位置平移'),
    );
    for (let j = 0; j < paperModeCount(kind); j++) {
      const b = document.createElement('button');
      b.type = 'button';
      b.dataset.mode = String(j);
      b.textContent =
        kind === 'attention'
          ? j
            ? t('Full sentence', '整句可见')
            : t('Causal mask', '因果遮罩')
          : kind === 'ppo'
            ? t('Advantage ', '优势 ') + (j ? '−1' : '+1')
            : t('Shift ', '平移 ') + j;
      b.addEventListener('click', () => {
        mode = j;
        refresh();
      });
      row.append(b);
      modeTabs.push(b);
    }
    controls.append(row);
  }
  function select(label: string, key: string, count: number, change: (i: number) => void) {
    const wrap = document.createElement('label');
    wrap.append(label + ' ');
    const pick = document.createElement('select');
    pick.id = key;
    pick.addEventListener('change', () => {
      change(pick.selectedIndex);
      refresh();
    });
    for (let j = 0; j < count; j++)
      pick.add(
        new Option(kind === 'contrast' || kind === 'draft' ? 'ABC'[j] : String(j + 1), String(j)),
      );
    wrap.append(pick);
    controls.append(wrap);
    return pick;
  }
  let detail: HTMLSelectElement | undefined,
    row: HTMLSelectElement | undefined,
    col: HTMLSelectElement | undefined;
  const largest = paperFocusCount(kind, demo.min);
  if (kind === 'diffuse') {
    row = select(t('Pixel row', '像素行'), 'pixel-row', 9, (i) => {
      focus = i * 9 + (focus % 9);
    });
    col = select(t('Column', '列'), 'pixel-col', 9, (i) => {
      focus = Math.floor(focus / 9) * 9 + i;
    });
  } else if (largest > 1) {
    const label =
      kind === 'attention'
        ? t('Word', '词')
        : kind === 'graph'
          ? t('Node', '节点')
          : kind === 'contrast'
            ? t('Caption', '描述')
            : kind === 'draft'
              ? t('Token', '词元')
              : t('Block', '块');
    detail = select(label, 'focus', largest, (i) => {
      focus = i;
    });
  }
  if (!controls.children.length) controls.hidden = true;
  return {
    reset() {
      step = 0;
      mode = initial.mode;
      focus = initial.focus;
    },
    change(i: number, dest: URL) {
      const value = Number((demo.min + demo.step * i).toFixed(9));
      const length = paperFocusCount(kind, value);
      focus = Math.min(length - 1, focus);
      if (detail) {
        for (let j = 0; j < detail.options.length; j++) {
          const option = detail.options[j]!;
          option.disabled = option.hidden = j >= length;
        }
        detail.selectedIndex = focus;
      }
      if (row && col) {
        row.selectedIndex = Math.floor(focus / 9);
        col.selectedIndex = focus % 9;
      }
      modeTabs.forEach((b, j) => b.setAttribute('aria-pressed', String(mode === j)));
      const state = { value, mode, focus };
      const snap = studioProgram(demo, state, lang);
      const result = answer(kind, snap.values[3]!);
      const original = step === 0 && mode === initial.mode && focus === initial.focus;
      reset.dataset.modified = String(!original);
      for (const [key, n] of [
        ['mode', mode],
        ['focus', focus],
      ] as const) {
        if (n === initial[key]) dest.searchParams.delete(key);
        else dest.searchParams.set(key, String(n + 1));
      }
      if (step === 0) dest.searchParams.delete('part');
      else dest.searchParams.set('part', String(step + 1));
      flushSync(() =>
        root.render(
          <WorkedStudio demo={demo} lang={lang} state={state} step={step} select={pick} />,
        ),
      );
      return { result, code: snap.code, original, setting: snap.setting };
    },
  };
}
