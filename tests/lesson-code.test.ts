import { beforeAll, describe, expect, it } from 'vitest';
import { errorCases, fitTurns, pythonNumber, runningTotals, tally } from '../src/lib/lesson-code';
import { codeKey } from '../src/lib/code-key.mjs';
import { tell, type Trace } from '../src/lib/steps';
import { lessonCells, recorder } from '../scripts/lesson-steps.mjs';

let run: (code: string) => Trace;
beforeAll(async () => {
  const record = await recorder();
  run = (code) => JSON.parse(record(code)) as Trace;
}, 60000);

describe('recorded steps', () => {
  it('shows boxes, filled-in values and list places', () => {
    const t = run(
      'temps = [10, 15]\ntotal = 0\nfor i in range(2):\n    total = total + temps[i]\nprint(total)',
    );
    expect(t.steps.map((s) => s.kind).join()).toBe('line,line,turn,line,turn,line,end,line');
    expect(t.steps[5]!.code).toBe('total = 10 + 15');
    expect(t.steps[5]!.used).toEqual([['temps', 1]]);
    expect(t.steps[5]!.frames[0]!.vars.find(([n]) => n === 'total')![1]).toEqual({
      k: 'number',
      v: '25',
    });
    expect(t.text).toBe('25\n');
    expect(tell(t, 6, 'en')).toBe('Put 25 into total; the old 10 is gone.');
  });
  it('goes into a function and comes back', () => {
    const t = run('def f(x):\n    return x * 2\ny = f(4)');
    expect(t.steps.map((s) => s.kind)).toEqual(['def', 'call', 'return', 'line']);
    expect(t.steps[1]!.frames[1]).toEqual({ name: 'f', vars: [['x', { k: 'number', v: '4' }]] });
    expect(tell(t, 3, 'zh')).toContain('交回 8');
    expect(tell(run('def f(x):\n    print(x)\nf(1)'), 4, 'en')).toContain('hands back None');
  });
  it('says which way a question went, and when nothing new was stored', () => {
    const t = run('a = 2\nif a > 5:\n    a = 0\nelse:\n    a = 2');
    expect(t.steps[1]).toMatchObject({ kind: 'ask', value: false, code: 'if 2 > 5' });
    expect(tell(t, 3, 'en')).toBe('Put 2 into a, the same as before.');
  });
  it('stops at an error and at an endless loop', () => {
    const bad = run('a = [1]\nprint(a[3])');
    expect(bad.steps.at(-1)).toMatchObject({ kind: 'error', line: 2 });
    expect(bad.error).toBe('IndexError: list index out of range');
    const long = run('n = 0\nwhile True:\n    n = n + 1');
    expect(long.more).toBe(true);
    expect(long.steps).toHaveLength(300);
  });
  it('does not change what any lesson program prints', async () => {
    const { loadPyodide } = await import('pyodide');
    let text = '';
    const py = await loadPyodide({ stdout: (line) => (text += `${line}\n`) });
    const seen = new Set<string>();
    for (const { name, code } of lessonCells() as { name: string; code: string }[]) {
      if (code.includes('numpy') || seen.has(codeKey(code))) continue;
      seen.add(codeKey(code));
      text = '';
      let failed = '';
      try {
        py.runPython(code, { globals: py.globals.get('dict')() });
      } catch (e) {
        failed = String(e).trim().split('\n').at(-1)!;
      }
      if (/SyntaxError|IndentationError/.test(failed)) continue;
      const t = run(code);
      if (!t.more) expect([t.text, t.error], name).toEqual([text, failed]);
    }
    expect(seen.size).toBeGreaterThan(50);
  }, 60000);
});

describe('pictures in the code lessons', () => {
  it('shows the errors Python really gives, and repairs that do what they say', () => {
    for (const c of errorCases) {
      const t = run(c.code);
      expect(t.error).toBe(c.error);
      expect(t.steps.at(-1)!.line).toBe(c.line);
      const results = c.fixes.map((f) => {
        const lines = c.code.split('\n');
        lines[f.at - 1] = f.code;
        return run(lines.join('\n'));
      });
      expect(results[c.right]!.error).toBe('');
      expect(c.fixes[c.right]!.why.en).toContain(results[c.right]!.text.trim());
      results.forEach((r, i) => {
        if (i !== c.right)
          expect(c.fixes[i]!.why.en).toContain(r.error.split(':')[0] || r.text.trim());
      });
    }
  });
  it('matches the totals taught in lessons 6 and 7', () => {
    const temps = [10, 15, 20, 25, 30];
    const sold = [32, 43, 62, 74, 91];
    const end = (k: number, inside = false) => runningTotals(temps, sold, k, inside).at(-1)!.total;
    expect([2, 3, 4].map((k) => end(k) / 5)).toEqual([20.4, 1.6, 19.6]);
    expect(end(3, true)).toBe(1);
  });
  it('counts words like the lesson', () => {
    const words = 'the cat sat on the mat the cat ran'.split(' ');
    expect(tally(words, 9).counts).toEqual([
      ['the', 3],
      ['cat', 2],
      ['sat', 1],
      ['on', 1],
      ['mat', 1],
      ['ran', 1],
    ]);
    expect(tally(words, 9, 'the').counts).toEqual([
      ['cat', 2],
      ['mat', 1],
    ]);
  });
  it('prints numbers like Python and drops the oldest turns first', () => {
    for (const [a, b] of [
      [3, 28],
      [10, 2],
      [7, 3],
      [12, 40],
    ] as const)
      expect(run(`print(${a} / ${b})`).text.trim()).toBe(pythonNumber(a / b, true));
    expect(fitTurns([5, 5, 5], 10)).toBe(1);
    expect(fitTurns([5, 5, 50], 10)).toBe(2);
  });
});

describe('steps a reader might cause', () => {
  const codes = (code: string) => run(code).steps.map((s) => s.code);
  const said = (code: string, locale: 'en' | 'zh' = 'en') => {
    const t = run(code);
    return t.steps.map((_, i) => tell(t, i + 1, locale));
  };
  it('keeps brackets so that the filled-in line stays true', () => {
    expect(codes('x = -3\ny = x ** 2\nz = -x')).toEqual([undefined, 'y = (-3) ** 2', 'z = -(-3)']);
    expect(codes('x = 10\na = 5\nx -= a - 3')[2]).toBe('x = 10 - (5 - 3)');
    expect(codes('x = 5\ny = [x * 2 for x in [1, 2]]')[1]).toBeUndefined();
  });
  it('answers questions written on one line or over several', () => {
    expect(said('if 3 > 2: print("yes")')).toEqual(['Something new is on screen.']);
    expect(run('if (3 > 2 and\n        2 > 1):\n    a = 1').steps[0]!.value).toBe(true);
    expect(run('n = 0\nwhile n < 3: n += 1\nprint(n)').text).toBe('3\n');
    expect(said('def f(x): return x * 2\nprint(f(4))')[2]).toContain('hands back 8');
    expect(said('a = 1\nif a > 2:\n    a = 0\nelif a > 0:\n    a = 5')[1]).toContain('go to elif');
  });
  it('keeps going after a caught error', () => {
    const t = run(
      'def f(x):\n    return 10 / x\ntry:\n    print(f(0))\nexcept ZeroDivisionError:\n    print("no")\nprint(f(5))',
    );
    expect(t.steps.map((s) => s.kind)).toContain('caught');
    expect(t.steps.at(-1)!.frames).toHaveLength(1);
    expect(t.steps.at(-2)).toMatchObject({ kind: 'return', value: { v: '2.0' } });
    expect(t.error).toBe('');
  });
  it('shows where an error inside a function happened', () => {
    const t = run('def f(x):\n    return x + y\nf(1)');
    expect(t.steps.at(-1)).toMatchObject({ kind: 'error', line: 2 });
    expect(t.steps.at(-1)!.frames).toHaveLength(2);
  });
  it('notices changes outside a function, beyond the drawn part, and none at all', () => {
    expect(said('log = []\ndef f(n):\n    log.append(n)\nf(1)')[3]).toContain('contents of log');
    expect(said('b = list(range(30))\nb[20] = 99')[1]).toContain('contents of b changed');
    expect(said('b = [0, 1]\nb[0] = 0')[1]).toBe('The value put into b[0] is the same as before.');
    expect(said('for x in [0, 0]:\n    pass')[2]).toContain('Put 0 into x, the same as before');
    expect(said('# nothing')).toEqual([]);
  });
});
