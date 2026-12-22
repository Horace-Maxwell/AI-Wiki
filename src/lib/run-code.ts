import type { Locale } from './types';

/**
 * Turns an article's Python listing into something the reader can change and run.
 * The program runs in the reader's own browser (public/py-worker.js).
 */
const copy = {
  en: {
    run: 'Run',
    stop: 'Stop',
    edit: 'Change the code',
    back: 'Put the code back',
    label: 'Python code, editable',
    loading: 'Starting Python. The first time takes a few seconds…',
    running: 'Running…',
    long: (n: number) => `Running… this program takes about ${n} seconds on a laptop.`,
    failed: 'Python could not start. Reload the page to try again.',
    stopped: 'Stopped.',
    quiet: 'The code ran. There was nothing to show.',
    checks: (n: number) =>
      n
        ? `The code ran and ${n === 1 ? 'its check' : `all ${n} of its checks`} (assert) passed. It ended with:`
        : 'The code ran. It ended with:',
    output: 'Output',
  },
  zh: {
    run: '运行',
    stop: '停止',
    edit: '改一改代码',
    back: '恢复原来的代码',
    label: '可以修改的 Python 代码',
    loading: '正在启动 Python，第一次需要几秒钟……',
    running: '正在运行……',
    long: (n: number) => `正在运行……这段程序在笔记本电脑上大约要 ${n} 秒。`,
    failed: 'Python 启动失败，请刷新页面重试。',
    stopped: '已停止。',
    quiet: '代码已运行，没有要显示的内容。',
    checks: (n: number) =>
      n ? `代码已运行，里面的 ${n} 处检查（assert）全部通过。最后得到：` : '代码已运行，最后得到：',
    output: '输出',
  },
};

/** `seconds`: how long the program takes, measured by scripts/check-article-run.mjs. */
export function addRunButton(pre: HTMLPreElement, locale: Locale, seconds: number) {
  const t = copy[locale];
  const running = seconds >= 8 ? t.long(Math.round(seconds / 5) * 5) : t.running;
  // Read before the copy button is added to the listing.
  const code = (pre.querySelector('code')?.textContent ?? '').trimEnd();
  const button = (text: string, className = '') => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = text;
    b.className = className;
    return b;
  };
  const bar = document.createElement('div');
  bar.className = 'run-bar';
  bar.dataset.pagefindIgnore = '';
  const run = button(t.run, 'button primary');
  const edit = button(t.edit, 'button');
  bar.append(run, edit);
  const out = document.createElement('div');
  out.className = 'run-out';
  out.dataset.pagefindIgnore = '';
  out.setAttribute('role', 'region');
  out.setAttribute('aria-live', 'polite');
  out.setAttribute('aria-label', t.output);
  out.hidden = true;
  pre.after(bar, out);

  const area = document.createElement('textarea');
  area.className = 'run-edit';
  area.setAttribute('aria-label', t.label);
  area.spellcheck = false;
  area.autocapitalize = 'off';
  area.value = code;
  edit.addEventListener('click', () => {
    const editing = area.isConnected;
    if (editing) {
      area.replaceWith(pre);
      area.value = code;
    } else {
      area.rows = code.split('\n').length + 1;
      pre.replaceWith(area);
      area.focus({ preventScroll: true });
    }
    edit.textContent = editing ? t.edit : t.back;
  });

  let worker: Worker | undefined;
  let warm = false;
  let busy = false;
  let ran = code;
  const show = (text: string, error = '') => {
    out.hidden = false;
    out.replaceChildren();
    for (const [content, name] of [
      [text, ''],
      [error, 'is-error'],
    ]) {
      if (!content) continue;
      const block = document.createElement('pre');
      block.textContent = content;
      block.className = name!;
      out.append(block);
    }
  };
  /** Many programs check themselves and print nothing; then the numbers they reached are the answer. */
  const values = (rows: [string, string][]) => {
    const said = document.createElement('p');
    said.textContent = t.checks(ran.match(/^\s*assert\b/gm)?.length ?? 0);
    const list = document.createElement('dl');
    for (const [name, value] of rows) {
      const term = document.createElement('dt');
      const held = document.createElement('dd');
      term.textContent = name;
      held.textContent = value;
      list.append(term, held);
    }
    out.replaceChildren(said, list);
  };
  const rest = () => {
    busy = false;
    run.textContent = t.run;
  };
  const end = (message: string, error = false) => {
    worker?.terminate();
    worker = undefined;
    warm = false;
    rest();
    if (error) show('', message);
    else show(message);
  };
  const start = () => {
    if (!worker) {
      worker = new Worker('/py-worker.js', { type: 'module' });
      worker.addEventListener('error', () => end(t.failed, true));
      worker.addEventListener('message', ({ data }) => {
        if (data.type === 'failed') return end(t.failed, true);
        warm = true;
        if (data.type === 'ready') {
          if (busy) show(running);
          return;
        }
        rest();
        if (data.values?.length) values(data.values);
        else show(data.text || (data.error ? '' : t.quiet), data.error);
      });
    }
    busy = true;
    run.textContent = t.stop;
    show(warm ? running : t.loading);
    ran = area.isConnected ? area.value : code;
    worker.postMessage({ code: ran, values: true });
  };
  run.addEventListener('click', () => (busy ? end(t.stopped) : start()));
  area.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey) && !busy) start();
  });
}
