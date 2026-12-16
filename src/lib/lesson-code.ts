import type { Locale } from './types';

/** A number the way Python prints it. Division always gives a decimal point. */
export const pythonNumber = (v: number, divided = false) =>
  divided && Number.isInteger(v) ? `${v}.0` : String(v);

/** The miss and the total after each turn, with total = 0 above or inside the loop. */
export function runningTotals(
  temps: readonly number[],
  sold: readonly number[],
  knob: number,
  inside: boolean,
) {
  let total = 0;
  return temps.map((t, i) => {
    if (inside) total = 0;
    const miss = Math.abs(knob * t - sold[i]!);
    total += miss;
    return { i, miss, total };
  });
}

/** The dictionary after reading the first `at` words. With `after`, only words that follow it count. */
export function tally(words: readonly string[], at: number, after?: string) {
  const counts = new Map<string, number>();
  let key: string | undefined;
  let fresh = false;
  words.slice(0, at).forEach((word, i) => {
    key = after === undefined || words[i - 1] === after ? word : undefined;
    if (key === undefined) return;
    fresh = !counts.has(key);
    counts.set(key, (counts.get(key) ?? 0) + 1);
  });
  return { counts: [...counts], key, fresh };
}

/** How many of the oldest turns must go so that the rest fit. The newest always stays. */
export function fitTurns(sizes: readonly number[], room: number) {
  let cut = 0;
  let total = sizes.reduce((a, b) => a + b, 0);
  while (total > room && cut < sizes.length - 1) total -= sizes[cut++]!;
  return cut;
}

type Text = Record<Locale, string>;
interface ErrorCase {
  code: string;
  line: number;
  /** The last line Python shows; a test runs the code and compares. */
  error: string;
  say: Record<Locale, [string, string, string]>;
  /** Replacements for the failing line (or the line the text names). */
  fixes: { code: string; at: number; why: Text }[];
  right: number;
}
export const errorCases: ErrorCase[] = [
  {
    code: 'temperature = 28\nprint(3 * tempreture)',
    line: 2,
    error: "NameError: name 'tempreture' is not defined. Did you mean: 'temperature'?",
    say: {
      en: [
        'NameError: Python does not know a name. The message even tells you which one: tempreture.',
        'Line 2. So look at line 2, not line 1.',
        'There is one box, temperature, with 28 in it. No box is called tempreture: an a is missing, and r and e have swapped places.',
      ],
      zh: [
        'NameError：有个名字 Python 不认识。后面还写了是哪一个：tempreture。',
        '是第 2 行，所以去看第 2 行，不是第 1 行。',
        '现在只有一个盒子 temperature，里面是 28。没有叫 tempreture 的盒子：少了一个 a，r 和 e 也写反了。',
      ],
    },
    fixes: [
      {
        code: 'print(3 * temperature)',
        at: 2,
        why: {
          en: 'The name now matches the box. It shows 84.',
          zh: '名字和盒子对上了，显示 84。',
        },
      },
      {
        code: 'print("3 * tempreture")',
        at: 2,
        why: {
          en: 'No error, but it only shows the text 3 * tempreture. Nothing is calculated.',
          zh: '不报错了，但只会原样显示 3 * tempreture 这串文字，没有计算。',
        },
      },
    ],
    right: 0,
  },
  {
    code: 'knob = "3"\nprint(knob + 4)',
    line: 2,
    error: 'TypeError: can only concatenate str (not "int") to str',
    say: {
      en: [
        'TypeError: two kinds of value do not go together. str means text and int means a whole number.',
        'Line 2 fails, where knob and 4 are added.',
        'The box knob holds "3" with quotation marks. That is text. 4 is a number. The cause is on line 1, although line 2 fails.',
      ],
      zh: [
        'TypeError：两种不同的东西合不到一起。str 是文字，int 是整数。',
        '出错的是第 2 行，那里把 knob 和 4 相加。',
        '盒子 knob 里是带引号的 "3"，是文字；4 是数字。虽然第 2 行才出错，原因在第 1 行。',
      ],
    },
    fixes: [
      {
        code: 'print(knob + "4")',
        at: 2,
        why: {
          en: 'No error, but text plus text joins them: it shows 34, not 7.',
          zh: '不报错了，但文字加文字是接在一起：显示 34，不是 7。',
        },
      },
      {
        code: 'knob = 3',
        at: 1,
        why: { en: 'Now both are numbers. It shows 7.', zh: '现在两边都是数字，显示 7。' },
      },
    ],
    right: 1,
  },
  {
    code: 'sold = [32, 43, 62, 74, 91]\nprint(sold[5])',
    line: 2,
    error: 'IndexError: list index out of range',
    say: {
      en: [
        'IndexError: a position is outside the list. “Index” is another word for position.',
        'Line 2, where sold[5] is read.',
        'sold has five items, at positions 0, 1, 2, 3 and 4. There is no position 5.',
      ],
      zh: [
        'IndexError：位置超出了列表。index 就是“位置”的意思。',
        '是第 2 行，那里要读 sold[5]。',
        'sold 里有五个数，位置是 0、1、2、3、4，没有位置 5。',
      ],
    },
    fixes: [
      {
        code: 'print(sold[4])',
        at: 2,
        why: {
          en: 'Position 4 is the fifth and last item. It shows 91.',
          zh: '位置 4 就是第五个，也是最后一个，显示 91。',
        },
      },
      {
        code: 'print(sold(5))',
        at: 2,
        why: {
          en: 'Round brackets call a function. A list is not one, so this gives a TypeError.',
          zh: '圆括号是用来调用函数的。列表不是函数，所以会报 TypeError。',
        },
      },
    ],
    right: 0,
  },
];
