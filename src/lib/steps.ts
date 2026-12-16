import type { Locale } from './types';

/** One value, ready to draw. Made by public/py-steps.py. */
export type Box =
  | {
      k: 'number' | 'text' | 'word' | 'other';
      v: string;
      n?: undefined;
      size?: number[];
      h?: string | number;
    }
  | { k: 'row'; v: Box[]; n: number; size?: number[]; h?: number }
  | { k: 'table'; v: Box[][]; n: number; size?: number[]; h?: number }
  | { k: 'pairs'; v: [Box, Box][]; n: number; size?: undefined; h?: number };
export interface Step {
  line: number;
  kind:
    | 'line'
    | 'def'
    | 'import'
    | 'ask'
    | 'turn'
    | 'end'
    | 'call'
    | 'return'
    | 'break'
    | 'continue'
    | 'pass'
    | 'caught'
    | 'error';
  frames: { name: string; vars: [string, Box][] }[];
  /** How much text had been printed after this step. */
  out: number;
  /** The line with its values filled in. */
  code?: string;
  /** List and dictionary places the line read. */
  used?: [string, number][];
  value?: Box | boolean;
  name?: string;
  /** The names an assignment or a loop wrote to. */
  to?: string[];
  /** The place inside a list, table or dictionary it wrote to. */
  place?: string;
  /** What follows when a question is answered with False. */
  other?: 'else' | 'elif' | 'while';
  /** A function that ended without return. */
  bare?: boolean;
}
export interface Trace {
  steps: Step[];
  text: string;
  more: boolean;
  error: string;
}

export const same = (a: Box | undefined, b: Box | undefined) =>
  a === b || JSON.stringify(a) === JSON.stringify(b);

const plain = (box: Box) => (typeof box.v === 'string' ? box.v : undefined);

/** How much a container holds, in words. */
const holds = (box: Box, zh: boolean) => {
  if (box.k === 'table') {
    const across = box.size?.[1] ?? Math.max(...box.v.map((row) => row.length));
    return zh ? `${box.n} 行 ${across} 列` : `${box.n} rows and ${across} columns`;
  }
  return zh ? `${box.n} 个` : `${box.n} ${box.n === 1 ? 'item' : 'items'}`;
};

/** One or two sentences about what step `at` did (1 is the first). */
export function tell(trace: Trace, at: number, locale: Locale): string {
  const zh = locale === 'zh';
  if (!trace.steps.length)
    return zh
      ? '这里还没有可以运行的代码，先写一行吧。'
      : 'There is no code to run here yet. Write a line first.';
  const now = trace.steps[at - 1];
  if (!now)
    return zh
      ? '还没开始。按“下一步”，看每一行做了什么。'
      : 'Nothing has run yet. Press “Next line” to see what each line does.';
  const before = trace.steps[at - 2];
  const inner = now.frames.length - 1;
  const put: string[] = [];
  now.frames.forEach((frame, depth) => {
    const there = before?.frames[depth];
    const old = new Map(there?.name === frame.name ? there.vars : []);
    for (const [name, box] of frame.vars) {
      const was = old.get(name);
      const turn = now.kind === 'turn' && depth === inner && now.to?.includes(name);
      const written = depth === inner && now.to?.includes(name);
      if (same(box, was) && !written) continue;
      const v = plain(box);
      const outside = depth < inner ? (zh ? '外面的 ' : 'outside, ') : '';
      if (box.v === 'Generator')
        put.push(
          zh
            ? `${name} 准备好了，它用来产生随机数。`
            : `${name} is ready. It makes random numbers.`,
        );
      else if (v === undefined)
        put.push(
          turn && was
            ? zh
              ? `${name} 换成了下一个。`
              : `${name} now holds the next one.`
            : was
              ? same(box, was)
                ? zh
                  ? `重新放进 ${name} 的内容和原来一样。`
                  : `What went into ${name} is the same as before.`
                : zh
                  ? `${outside}${name} 里的内容变了。`
                  : `${outside ? 'Outside, the' : 'The'} contents of ${name} changed.`
              : zh
                ? `${name} 装好了，里面有 ${holds(box, zh)}。`
                : `${name} now holds ${holds(box, zh)}.`,
        );
      else {
        const gone = was && plain(was);
        const tail = !gone
          ? ''
          : same(box, was)
            ? zh
              ? '，和原来一样'
              : ', the same as before'
            : gone === v
              ? zh
                ? '，比原来只差一点点'
                : ', a tiny change'
              : zh
                ? `，原来的 ${gone} 没有了`
                : `; the old ${gone} is gone`;
        put.push(
          zh
            ? `把 ${v} 放进${outside}${outside ? '' : ' '}${name}${tail}。`
            : `Put ${v} into ${name}${tail}.`,
        );
      }
    }
  });
  const here = now.frames[inner]!;
  const printed = now.out > (before?.out ?? 0);
  const n = now.line;
  switch (now.kind) {
    case 'def':
      return zh
        ? `记住 ${now.name} 这个名字和它里面的做法。现在还没有运行里面的内容。`
        : `Remember the name ${now.name} and the steps inside it. Nothing inside has run yet.`;
    case 'import':
      return zh ? '把要用的工具准备好。' : 'Get the tools ready.';
    case 'break':
      return zh ? '马上离开这个循环。' : 'Leave this loop now.';
    case 'continue':
      return zh
        ? '跳过这一轮剩下的几行，直接去下一轮。'
        : 'Skip the rest of this turn and go to the next one.';
    case 'pass':
      return zh ? 'pass 什么也不做，只是占个位置。' : 'pass does nothing. It only fills the place.';
    case 'caught':
      return zh
        ? `第 ${n} 行出错了，但 except 接住了它，程序继续。`
        : `Line ${n} fails, but except catches it, so the program goes on.`;
    case 'ask':
      if (now.value)
        return zh
          ? '答案是 True，所以进入下面缩进的那几行。'
          : 'The answer is True, so go into the indented lines below.';
      if (now.other === 'while')
        return zh ? '答案是 False，所以循环结束。' : 'The answer is False, so the loop ends.';
      if (now.other)
        return zh
          ? `答案是 False，所以跳过这几行，去看 ${now.other}。`
          : `The answer is False, so skip these lines and go to ${now.other}.`;
      return zh
        ? '答案是 False，所以跳过下面缩进的那几行。'
        : 'The answer is False, so skip the indented lines below.';
    case 'turn':
      return `${zh ? '开始新的一轮。' : 'Start a new turn.'} ${put.join(' ')}`.trim();
    case 'end':
      return zh ? '没有下一个了，循环结束。' : 'There is no next one, so the loop ends.';
    case 'call': {
      const given = here.vars.map(([name, box]) => `${name} = ${plain(box) ?? '…'}`);
      return zh
        ? `第 ${n} 行用到 ${now.name}，所以先进到它里面。${given.length ? `放进去的是 ${given.join('，')}。` : ''}`
        : `Line ${n} uses ${now.name}, so go inside it first.${given.length ? ` It receives ${given.join(', ')}.` : ''}`;
    }
    case 'return': {
      const v = typeof now.value === 'object' ? plain(now.value) : undefined;
      if (now.bare)
        return zh
          ? `${now.name} 做完了，但没有 return，所以交回 None。`
          : `${now.name} is finished. It has no return, so it hands back None.`;
      return zh
        ? `${now.name} 做完了，交回${v === undefined ? '算好的结果' : ` ${v}`}。它里面的盒子随后就没有了。`
        : `${now.name} is finished and hands back ${v ?? 'its result'}. Its own boxes then disappear.`;
    }
    case 'error':
      return zh
        ? `第 ${n} 行出错，程序停在这里。${trace.error}`
        : `Line ${n} fails, and the program stops here. ${trace.error}`;
    default: {
      if (printed) put.push(zh ? '屏幕上多了新内容。' : 'Something new is on screen.');
      if (!put.length && now.place)
        return zh
          ? `放进 ${now.place} 的值和原来一样。`
          : `The value put into ${now.place} is the same as before.`;
      return (
        put.join(' ') ||
        (zh ? '这一行做完了，没有改变任何盒子。' : 'This line is done. No box changed.')
      );
    }
  }
}
