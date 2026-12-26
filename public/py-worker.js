// Runs lesson code away from the page, so a loop that never ends can be stopped.
import { loadPyodide } from '/pyodide/pyodide.mjs';
let text = '';
const write = (line) => {
  if (text.length < 20000) text += line + '\n';
};
const ready = loadPyodide({ indexURL: '/pyodide/', stdout: write, stderr: write });
ready.then(
  () => postMessage({ type: 'ready' }),
  () => postMessage({ type: 'failed' }),
);
// Written once for the page: the program that notes what every line does.
let recorder;
const record = async (py, code, initial) => {
  if (!recorder) {
    const response = await fetch('/py-steps.py');
    if (!response.ok) throw new Error('The step recorder could not be loaded.');
    const scope = py.globals.get('dict')();
    py.runPython(await response.text(), { globals: scope });
    py.runPython('import json\ndef record(code, initial=None):\n    return json.dumps(steps(code, initial))', {
      globals: scope,
    });
    recorder = scope.get('record');
    scope.destroy();
  }
  return JSON.parse(initial ? recorder(code, initial) : recorder(code));
};
// What a program worked out, for programs that print nothing: name and value, at most 16.
const valuesOf = (py, scope) => {
  py.globals.set('__scope', scope);
  const found = py.runPython(`
def __values(scope):
    import json, types
    np = __import__('sys').modules.get('numpy')
    old = np.get_printoptions() if np else None
    if np: np.set_printoptions(precision=4, suppress=True, threshold=24, linewidth=70)
    def short(v, deep=0):
        if isinstance(v, bool) or v is None: return repr(v)
        if isinstance(v, float) or (np and isinstance(v, np.floating)): return format(float(v), '.6g')
        if np and isinstance(v, np.generic): return str(v)
        if np and isinstance(v, np.ndarray): return str(v)
        if isinstance(v, (list, tuple, set, frozenset)) and deep < 3:
            a, b = '[]' if isinstance(v, list) else '()' if isinstance(v, tuple) else '{}'
            some = [short(x, deep + 1) for x in list(v)[:12]]
            return a + ', '.join(some) + (', …' if len(v) > 12 else '') + b
        if isinstance(v, dict) and deep < 3:
            some = [f'{short(k, 3)}: {short(x, deep + 1)}' for k, x in list(v.items())[:12]]
            return '{' + ', '.join(some) + (', …' if len(v) > 12 else '') + '}'
        return repr(v)
    shown = []
    for name, v in scope.items():
        if name.startswith('_') or isinstance(v, (type, types.ModuleType)) or callable(v): continue
        try: text = short(v)
        except Exception: continue
        if ' object at 0x' in text or '<' == text[:1]: continue
        shown.append([name, text if len(text) <= 240 else text[:240] + '…'])
    if old: np.set_printoptions(**old)
    return json.dumps(shown[:16])
__values(__scope)`);
  return JSON.parse(found);
};
onmessage = async ({ data }) => {
  const py = await ready;
  text = '';
  const scope = py.globals.get('dict')();
  // Use the same entry point as running the example as a Python script.
  scope.set('__name__', '__main__');
  let error = '';
  let trace;
  let at = 0;
  try {
    await py.loadPackagesFromImports(data.code, { messageCallback: () => {} });
    // The steps before this one on a project page. They run first, and only their mistakes are shown.
    for (const [i, part] of (data.before ?? []).entries()) {
      at = i + 1;
      await py.loadPackagesFromImports(part, { messageCallback: () => {} });
      // Give earlier code its own filename. The tracer records only lines in
      // the current editor, while earlier functions still use the shared scope.
      await py.runPythonAsync(part, { globals: scope, filename: `step-${at}.py` });
    }
    at = 0;
    text = '';
    if (data.steps) trace = await record(py, data.code, data.before?.length ? scope : undefined);
    else await py.runPythonAsync(data.code, { globals: scope, filename: 'lesson.py' });
  } catch (e) {
    // Keep the part a learner can act on: the line in their code and the reason.
    const lines = String(e.message).trimEnd().split('\n');
    const line = lines.findLastIndex((l) => /"(?:lesson|step-\d+)\.py"/.test(l));
    error = (line < 0 ? lines.slice(-1) : lines.slice(line)).join('\n').trim();
    if (at) text = '';
  }
  let values;
  if (data.values && !error && !text.trim()) {
    try {
      values = valuesOf(py, scope);
    } catch {
      // The checks still passed; there is only nothing more to show.
    }
  }
  scope.destroy();
  postMessage({ type: 'done', text, error, trace, values, step: at });
};
