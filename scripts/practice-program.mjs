/** Assemble each solution from the same learner starter and the answer
 * in the local MDX. This is a build-only transformation. A changed exercise
 * must fail loudly until its answer, hints and output test have been checked. */
export function practiceProgram(text, lesson, locale) {
  const exercise = locale === 'en' ? '## Your turn' : '## 试一试';
  const part = text.split(exercise);
  if (part.length !== 2) throw Error(lesson + ' needs a single practice section');
  const cells = (body) =>
    [...body.matchAll(/<PythonCell\b[^`]*code=\{`((?:[^`\\]|\\.)*)`\}/g)].map((m) =>
      m[1].replace(/\\(.)/gs, (_, c) => ({ n: '\n', t: '\t' })[c] ?? c).trim(),
    );
  const [request, answer] = part[1].split('</details>')[0].split('<details>');
  const tasks = cells(request);
  if (tasks.length !== 1 || !answer) throw Error('Check exercise in ' + lesson);
  const starter = tasks[0];
  let program = starter;
  let suffix = answer.match(/```python\n([\s\S]+?)\n```/)?.[1];
  const edit = (pattern, replacement) => {
    const updated = program.replace(pattern, replacement);
    if (updated === program) throw Error(lesson + ' could not match ' + pattern);
    program = updated;
  };
  switch (lesson) {
    case 'first-code':
      suffix = 'print(6 * 84)';
      break;
    case 'variables':
      suffix = 'price = 6\nprint(cups * price)';
      break;
    case 'lists':
      suffix = 'temps.append(28)\nprint(sum(temps) / len(temps))';
      break;
    case 'training-loop': {
      const full = cells(part[0]).find((c) => c.includes('for epoch in range(801):'));
      if (!full) throw Error('Training loop missing');
      suffix = full.slice(full.indexOf('for epoch in range(801):'));
      break;
    }
    case 'sequences':
      edit(/^    #.*$/m, '    state = 0.8 * state + x');
      break;
    case 'next-word':
      edit('default_rng(0)', 'default_rng(1)');
      break;
    case 'tokens':
      suffix = 'print(merge_pairs(["cat", "cats", "car"]))';
      break;
    case 'embeddings':
      edit(/^    #.*$/m, '    [1, 4],');
      break;
    case 'attention':
      edit('[2.0, 1.0, 0.0]', '[0.0, 1.0, 2.0]');
      break;
    case 'qkv':
      edit('np.exp(scores / np.sqrt(2))', 'np.exp(scores)');
      break;
    case 'no-peeking':
      suffix = 'print(np.round(weights[2], 3))';
      break;
    case 'transformer-block':
      suffix = 'print(run_block(X5).shape)';
      break;
    case 'chat-assistant':
      edit(/^    #.*$/m, '    ("User", "And 3 + 3?"),');
      break;
    case 'using-llms':
      edit('query = np.array([0, 3, 1])', 'query = np.array([0, 0, 3])');
      break;
  }
  // Keep the page's instructions intact. In the completed version, remove
  // the source's blank markers so they cannot look like unfinished lines.
  program = program.replace(/^#.*(?:\n|$)/gm, '').trimEnd();
  const solution = [program, suffix].filter(Boolean).join('\n').trim();
  if (!solution || starter === solution || !solution.includes('print('))
    throw Error(lesson + ' needs a solution');
  return { starter, solution };
}
