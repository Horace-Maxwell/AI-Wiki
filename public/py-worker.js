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
onmessage = async ({ data }) => {
  const py = await ready;
  text = '';
  const scope = py.globals.get('dict')();
  let error = '';
  try {
    await py.loadPackagesFromImports(data.code, { messageCallback: () => {} });
    await py.runPythonAsync(data.code, { globals: scope, filename: 'lesson.py' });
  } catch (e) {
    // Keep the part a learner can act on: the line in their code and the reason.
    const lines = String(e.message).trimEnd().split('\n');
    const at = lines.findLastIndex((line) => line.includes('"lesson.py"'));
    error = (at < 0 ? lines.slice(-1) : lines.slice(at)).join('\n').trim();
  }
  scope.destroy();
  postMessage({ type: 'done', text, error });
};
