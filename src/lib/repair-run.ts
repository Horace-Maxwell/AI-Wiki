import type { Repair } from '../data/repairs';

export type Verdict = { ok: boolean; actual: string; error?: string; mutated: boolean };
export function repairProgram(task: Repair, source: string) {
  // The displayed code runs only on request, in the site's Python worker.
  // Pass case data as JSON literals, independent of language and page content.
  const rows = JSON.stringify(task.tests.map(({ args, want }) => [args, want]));
  return (
    source +
    `

def __check(function):
    import json, math, copy
    def same(a, b):
        if isinstance(b, list):
            return (isinstance(a, list) and len(a)==len(b)
                    and all(same(x,y) for x,y in zip(a,b)))
        if b is None:
            return a is None
        return (type(a) in (float, int) and math.isfinite(a)
                and math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-8))
    results = []
    for args, expected in json.loads(${JSON.stringify(rows)}):
        before = copy.deepcopy(args)
        try:
            result = function(*args)
            mutated = args != before
            ok = same(result, expected) and not mutated
            results.append(dict(ok=ok, actual=repr(result)[:200], mutated=mutated))
        except Exception as error:
            results.append(dict(ok=False, actual="", mutated=False,
                                error=(type(error).__name__+": "+str(error))[:200]))
    print("__AIWIKI_CASES__"+json.dumps(results))

__check(${task.name})`
  );
}
export function parseVerdicts(output: string, count: number) {
  const tag = '__AIWIKI_CASES__';
  const at = output.lastIndexOf(tag);
  if (at < 0) throw Error('Missing check results');
  const results: Verdict[] = JSON.parse(output.slice(at + tag.length));
  if (
    !Array.isArray(results) ||
    results.length !== count ||
    results.some(
      (v) =>
        !v ||
        typeof v.ok !== 'boolean' ||
        typeof v.actual !== 'string' ||
        typeof v.mutated !== 'boolean' ||
        (v.error !== undefined && typeof v.error !== 'string'),
    )
  )
    throw Error('Unreadable result');
  return { results, printed: output.slice(0, at).trim() };
}
