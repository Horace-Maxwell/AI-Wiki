/** Compare pre-rendered runs without moving either exercise or its score.
 * This module runs unchanged in the static site and in the file:// library. */
export function setupRunComparison() {
  const dialog = document.querySelector<HTMLDialogElement>('#run-compare');
  if (!dialog || !dialog.showModal || dialog.dataset.ready) return;
  const entries = document.querySelectorAll<HTMLButtonElement>('[data-open-compare]');
  const buttons = [...dialog.querySelectorAll<HTMLButtonElement>('[data-compare-step]')];
  const rows = [...dialog.querySelectorAll<HTMLElement>('[data-compare-row]')];
  const scroll = dialog.querySelector<HTMLElement>('.rc-body')!;
  const source = dialog.querySelector<HTMLTemplateElement>('[data-compare-source]')?.content;
  const inputs = [...document.querySelectorAll<HTMLElement>('[data-go]')];
  const complete = dialog.querySelectorAll<HTMLElement>('.rc-derivation [data-compare-equation]');
  function prepare() {
    if (dialog!.dataset.loaded) return;
    complete.forEach((target, j) => {
      const run = source!.querySelector(`[data-compare-run="${j}"]`)!;
      run
        .querySelectorAll('[data-compare-math]')
        .forEach((el) => target.append(el.cloneNode(true)));
    });
    rows.forEach((row, k) => {
      const notes: string[] = [];
      row.querySelectorAll<HTMLElement>('.rc-panel').forEach((panel, j) => {
        const run = source?.querySelector(`[data-compare-run="${j}"]`);
        const example =
          inputs[j] &&
          document
            .querySelector(`[data-case="${inputs[j].dataset.go}"]`)
            ?.querySelectorAll('section')[k];
        const frame =
          document.querySelector(`.pair-frame[data-frame="${k}-${j}"]`) ??
          run?.querySelector(`[data-compare-example="${k}"]`) ??
          example!;
        panel
          .querySelector('[data-compare-plot]')!
          .replaceChildren(frame.querySelector('svg')!.cloneNode(true));
        notes.push(
          frame.querySelector('[data-step-caption], .trace-picture p')!.textContent!.trim(),
        );
        const dst = panel.querySelector('[data-compare-equation]');
        if (dst) {
          const math =
            run?.querySelector(`[data-compare-math="${k}"]`) ?? example!.querySelector('.math')!;
          dst.replaceChildren(...Array.from(math.children, (el) => el.cloneNode(true)));
        }
      });
      // The same cue often explains both pictures. Read it once when shared.
      if (notes[0] === notes[1]) {
        const shared = row.querySelector<HTMLElement>('.rc-note')!;
        shared.hidden = false;
        shared.textContent = notes[0]!;
      } else {
        row.querySelectorAll<HTMLElement>('[data-compare-caption]').forEach((node, j) => {
          node.hidden = false;
          node.textContent = notes[j]!;
        });
      }
    });
    dialog!.dataset.loaded = 'true';
  }
  function show(index: number) {
    rows.forEach((row, k) => {
      row.hidden = k !== index;
      buttons[k]!.setAttribute('aria-pressed', String(k === index));
    });
    scroll.scrollTop = 0;
  }
  buttons.forEach((button, k) => {
    button.addEventListener('click', () => show(k));
    button.addEventListener('keydown', (event) => {
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      const next =
        event.key === 'ArrowLeft'
          ? (k + buttons.length - 1) % buttons.length
          : event.key === 'ArrowRight'
            ? (k + 1) % buttons.length
            : null;
      if (next === null) return;
      event.preventDefault();
      show(next);
      buttons[next]!.focus({ preventScroll: true });
    });
  });
  dialog.querySelector('[data-compare-close]')!.addEventListener('click', () => dialog.close());
  entries.forEach((button) => {
    button.hidden = false;
    button.addEventListener('click', () => {
      prepare();
      const selected = button
        .closest('.pair-visual')
        ?.querySelector<HTMLElement>('[data-pair-stage][aria-pressed=true]');
      const start = Number(selected?.dataset.pairStage ?? 0);
      show(start);
      dialog.showModal();
      buttons[start]!.focus({ preventScroll: true });
    });
  });
  dialog.dataset.ready = 'true';
}
