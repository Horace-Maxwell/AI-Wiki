const $ = (s, r = root) => r.querySelector(s),
  all = (s, r = root) => [...r.querySelectorAll(s)];
let zh = location.hash.startsWith('#zh'),
  root = document.getElementById(zh ? 'zh' : 'en');
let step = 0,
  mode = 0,
  head = 1,
  col = 0,
  rate = 0.03,
  playing = false,
  loop,
  notice;
const say = (en, cn) => (zh ? cn : en);
const data = readData(corpora[0]),
  net = createModel(data.vocab.length),
  frames = [];
const starts = ['red ball rolls', 'blue ball rolls'];
const prompts = starts.map((s) => promptTokens(data, s));
const round = (x, d = 3) => x.toFixed(d).replace('-', '−'),
  pct = (x, d = 1) => round(x * 100, d) + '%';
function capture() {
  const values = measure(net, data);
  const passes = prompts.map((ids) => forward(net, ids));
  const rows = passes.map((pass) => Array.from(pass.probabilities.at(-1)));
  const distance = rows[0].reduce((a, x, i) => a + Math.abs(x - rows[1][i]), 0) * 0.5;
  const grad = probe(net, data.train, 'output', 4, rate);
  const testRows = data.test.map((r) =>
    Array.from(forward(net, r.slice(0, -1), r.slice(1)).losses),
  );
  frames.push({
    testRows,
    ...values,
    rows,
    distance,
    grad,
    heads: passes.map((pass) => pass.heads.map((h) => h.map((t) => Array.from(t.prob)))),
  });
}
capture();
for (let i = 0; i < 40; i++) {
  trainOne(net, data.train, rate);
  capture();
}
const best = frames.reduce((a, b) => (b.test < a.test ? b : a)).step;
const choices = [];
for (const [sentence, row] of data.test.entries()) {
  const costs = frames[20].testRows[sentence];
  for (let j = 0; j < costs.length; j++) {
    const a = costs[j],
      b = frames[40].testRows[sentence][j];
    choices.push({
      token: data.vocab[row[j + 1]],
      prefix:
        row
          .slice(1, j + 1)
          .map((x) => data.vocab[x])
          .join(' ') || '↵',
      a: Math.exp(-a),
      b: Math.exp(-b),
      delta: b - a,
    });
  }
}
const sum = choices.reduce((n, c) => n + c.delta, 0);
if (Math.abs(sum / choices.length - frames[40].test + frames[20].test) > 1e-10)
  throw Error('Loss decomposition mismatch');
let selected = 3;
const signed = (x) => (x > 0 ? '+' : '') + round(x, 3);
function inspectChoice(i) {
  selected = i;
  const c = choices[i];
  all('[data-case]').forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
  $('.detail').innerHTML =
    `<h3>${c.prefix} → <em>${c.token}</em></h3><p>${say('The chance of the correct word', '正确词的概率')}</p>
 <div class="field"><span>${say('Step 20', '第 20 步')}</span><b>${pct(c.a, 2)}</b></div>
 <div class="field"><span>${say('Step 40', '第 40 步')}</span><b>${pct(c.b, 2)}</b></div>
 <div class="field"><span>${say('Cost change', '代价变化')}</span><b>${signed(c.delta)} ${say('nats', '纳特')}</b></div>`;
}
function showChoices() {
  const unit = choices.map(
    (c, j) =>
      `<button class="${c.delta < 0 ? 'less' : 'more'}" data-case="${j}" title="${c.prefix} → ${c.token}"><strong>${c.token}</strong><span>${signed(c.delta)}</span></button>`,
  );
  $('.tokens').innerHTML = [0, 1]
    .map(
      (n) =>
        `<div role="group" aria-label="${say('Sentence ', '句子 ')}${n + 1}">${unit.slice(n * 5, n * 5 + 5).join('')}</div>`,
    )
    .join('');
  inspectChoice(selected);
}

function plot() {
  const W = 414,
    H = 190,
    x = (n) => 32 + n * 9.1,
    y = (v) => 165 - 60 * v;
  const lines = [0, 1, 2].map(
    (v) => `<path d="M32 ${y(v)}H396" stroke="#dfe6f4"/><text x="19" y="${y(v) + 4}">${v}</text>`,
  );
  const ticks = [0, 10, 20, 30, 40].map((n) => `<text x="${x(n)}" y="185">${n}</text>`);
  const coords = (key) => frames.map((f, i) => x(i) + ',' + y(f[key])).join(' ');
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${say('Training and validation loss in nats by step. Lowest validation loss at step 20.', '每步的训练和验证损失，单位为纳特。验证损失在第 20 步最低。')}"><defs><clipPath id="cp-${zh}"><rect class="clip" width="32" height="180"/></clipPath></defs>${lines.join('')}${ticks.join('')}<path d="M${x(best)} 9V165" stroke="#7989a3" stroke-dasharray="3 4"/><text x="${x(best)}" y="10">${say('Best', '最低')}</text><g fill="none" stroke-width="3" stroke-linejoin="round"><g class="curves"><polyline points="${coords('train')}" stroke="#2348ec"/><polyline points="${coords('test')}" stroke="#b9670a" stroke-dasharray="6 3"/></g></g><line class="cursor" y1="17" y2="165" stroke="#1e325c"/><circle class="trainDot" r="5" stroke="white" stroke-width="2" fill="#2348ec"/><circle class="testDot" r="5" stroke="white" stroke-width="2" fill="#b9670a"/></svg>`;
}
function format(key) {
  const [html, s] = equations[key];
  return `<div class="equ"><div class="scroll" tabindex="0">${html}</div><button class="copy tex" data-key="${key}" title="${say('Copy LaTeX', '复制 LaTeX')}">TeX</button></div>`;
}
function details() {
  const f = frames[step],
    arr = f.rows[col],
    g = f.grad;
  const glossary = [
    [
      say('A probability for every word', '每个词都有一个概率'),
      say('Read one row of attention', '读一行注意力权重'),
      say('Check a single weight', '检查一个权重'),
      say('Add up thirty guesses', '把三十次预测加起来'),
    ][mode],
  ];
  const text = [
    say(
      'Scores become probabilities through softmax. Each probability is positive, and the ten add up to one. The model can give a familiar sentence a high score and still struggle with a new one.',
      '用 softmax 把分数转成概率。十个概率都大于零，总和为一。模型也许很有把握地猜对熟悉的句子，遇到新组合却失手。',
    ),
    say(
      'The query at “rolls” compares itself with four keys, including the start token ↵. These four weights mix value vectors. They describe one head. A big weight alone does not explain a prediction.',
      '“rolls” 位置的查询向量要与四个键比较，包括起始标记 ↵。这四个权重用来混合值向量。你看到的是一个头的分配。单凭某一项权重大，推不出模型为什么选这个词。',
    ),
    say(
      'Track the first feature feeding the score for “away”. Add a tiny amount, measure the loss, subtract the same amount from the original, then measure again. Does this slope agree with backpropagation?',
      '跟踪参与计算 “away” 分数的第一个特征。先把这个权重增加一点，算一次损失。再把它从原值减去同样大小，重新计算。两次测出的斜率与反向传播一致吗？',
    ),
    say(
      'Each four-word sentence gives five targets including the stop marker. Each correct token gets a cost equal to minus the natural logarithm of its probability. Average those costs over six lines.',
      '每个四词句有五个预测目标，最后一个是终止符。对正确词的概率取自然对数再取负，得到一次预测的代价。把六句话里的代价取平均。',
    ),
  ][mode];
  const buttons = (l) =>
    l
      .map(
        ([key, name, on]) => `<button data-option="${key}" aria-pressed="${on}">${name}</button>`,
      )
      .join('');
  const choose =
    mode < 2
      ? buttons([
          [0, 'red', col === 0],
          [1, 'blue', col === 1],
        ]) +
        (mode === 1
          ? buttons([
              [2, say('Head 1', '头 1'), head === 0],
              [3, say('Head 2', '头 2'), head === 1],
            ])
          : '')
      : '';
  const line = (n, v) =>
    `<div class="row"><span>${n}</span><div class="meter"><i style="width:${v * 100}%"></i></div><strong>${pct(v, 2)}</strong></div>`;
  const field = (k, v) => `<div class="field"><span>${k}</span><b>${v}</b></div>`;
  let numbers,
    after = '';
  if (mode === 0) {
    numbers = data.vocab.map((name, i) => line(name, arr[i])).join('');
    after =
      say(
        'Change only the colour. Total variation between the two probability distributions',
        '只改颜色，两组概率分布之间的总变差距离',
      ) +
      ' = ' +
      round(f.distance, 5) +
      format('D');
  }
  if (mode === 1) {
    const w = f.heads[col][head].at(-1);
    numbers = w.map((v, i) => line(data.vocab[prompts[col][i]], v)).join('');
    after = say(
      'How much does the colour receive at steps 0 and 40? Compare both heads.',
      '第 0 步和第 40 步，颜色词各分到多少权重？比较两个头。',
    );
  }
  if (mode === 2) {
    numbers =
      field(equations.w[0], round(g.value, 8)) +
      field(say('Backpropagation', '反向传播'), round(g.gradient, 8)) +
      field(say('Measured slope', '实测斜率'), round(g.slope, 8)) +
      field(
        say('Absolute difference', '绝对误差'),
        Math.abs(g.slope - g.gradient).toExponential(2),
      ) +
      field(say('Adam change at the next step', '下一步的 Adam 改变量'), round(g.update, 8));
    after = say(
      'The perturbation is 0.00001. This checks one coordinate. The notebook checks one from each of nine matrices.',
      '扰动量是 0.00001。这里检查一个坐标，笔记本会从九个矩阵中各挑一个。',
    );
  }
  if (mode === 3) {
    numbers =
      field(say('Training predictions', '训练预测次数'), 30) +
      field(say('Mean cost in nats', '平均代价（纳特）'), round(f.train, 6)) +
      field(say('Perplexity', '困惑度'), round(Math.exp(f.train), 4)) +
      field(say('Uniform guess, nats', '均匀猜测（纳特）'), round(Math.log(10), 6)) +
      field(say('Validation cost in nats', '验证代价（纳特）'), round(f.test, 6));
    after = say(
      'A ten-way uniform guess has perplexity 10. The two validation sentences contribute ten predictions.',
      '十选一均匀猜测的困惑度为 10。两句验证数据一共提供十次预测。',
    );
  }
  const old = $('.inspect [data-option]:focus')?.dataset.option;
  $('.inspect').innerHTML =
    `<div><h3>${glossary[0]}</h3><p>${text}</p>${format(['p', 'a', 'g', 'L'][mode])}<div class="toggle">${choose}</div></div><div class="numbers">${numbers}<div class="after">${after}</div></div>`;
  if (old !== undefined) $('[data-option="' + old + '"]')?.focus({ preventScroll: true });
  all('[data-mode]').forEach((b, i) => b.setAttribute('aria-pressed', String(mode === i)));
}
function refresh() {
  const f = frames[step];
  all('.step').forEach((el) => (el.textContent = step));
  $('input').value = step;
  $('input').style.setProperty('--pct', step * 2.5 + '%');
  all('.one').forEach((b) => (b.disabled = step >= 40));
  $('.dec').disabled = step <= 0;
  $('.play').textContent = playing
    ? 'Ⅱ  ' + say('Pause', '暂停')
    : step === 40
      ? '↻  ' + say('Replay', '重播')
      : '▶  ' + say('Train', '训练');
  $('.train').textContent = round(f.train);
  $('.val').textContent = round(f.test);
  $('.caption').textContent =
    step === 0
      ? say(
          'One model makes both guesses. Press Train and watch for the first time they differ.',
          '这两次预测来自同一个模型。按下“训练”，找找它第一次给出不同答案的时刻。',
        )
      : step < best
        ? say(
            'Try pausing at step 20. Which loss will start rising first?',
            '试试停在第 20 步。哪条损失曲线会先上升？',
          )
        : step === best
          ? say(
              'The two new sentences have their lowest average cost here. Try another 20 steps.',
              '两句新话的平均代价在这里最低。接着再试 20 步。',
            )
          : say('Since step 20, training cost fell by ', '从第 20 步起，训练代价下降了 ') +
            round(frames[best].train - f.train) +
            say(' while validation cost rose by ', '，验证代价却上升了 ') +
            round(f.test - frames[best].test) +
            say('.', '。');
  for (let i = 0; i < 2; i++) {
    const p = f.rows[i];
    const bestWord = data.vocab[p.indexOf(Math.max(...p))];
    $('.choice' + i).textContent = bestWord;
    const position = (p[4] - p[6]) * 0.44 + 0.5;
    $('[data-ball="' + i + '"]').style.setProperty('--x', position * 100 + '%');
    $('[data-ball="' + i + '"]').style.setProperty('--turn', (position - 0.5) * 440 + 'deg');
    const chart = $('[data-dist="' + i + '"]');
    if (!chart.children.length)
      chart.innerHTML = ['back', 'away']
        .map(
          (w) =>
            `<div class="row"><span>${w}</span><div class="meter"><i></i></div><strong></strong></div>`,
        )
        .join('');
    [p[6], p[4]].forEach((v, j) => {
      const part = chart.children[j];
      $('i', part).style.width = 100 * v + '%';
      $('strong', part).textContent = pct(v);
    });
  }
  const x = 32 + step * 9.1;
  $('.cursor').setAttribute('x1', x);
  $('.cursor').setAttribute('x2', x);
  $('.clip').setAttribute('width', x + 1);
  for (const k of ['train', 'test']) {
    const el = $('.' + k + 'Dot');
    el.setAttribute('cx', x);
    el.setAttribute('cy', 165 - f[k] * 60);
  }
  details();
}
function select(n) {
  step = Math.min(40, Math.max(0, n));
  if (step === 40) stop();
  refresh();
}
function stop() {
  playing = false;
  clearInterval(loop);
}
function show() {
  root = document.getElementById(zh ? 'zh' : 'en');
  document.getElementById('en').hidden = zh;
  document.getElementById('zh').hidden = !zh;
  document.documentElement.lang = zh ? 'zh-Hans' : 'en';
  document.title = say('Change one word · AI Wiki', '只换一个词 · AI Wiki');
  showChoices();
  $('.plot').innerHTML = plot();
  $('.data pre').textContent =
    say('TRAINING', '训练集') +
    '\n' +
    corpora[0].train +
    '\n\n' +
    say('VALIDATION', '验证集') +
    '\n' +
    corpora[0].test;
  refresh();
}
document.addEventListener('input', (e) => {
  if (e.target.matches('input[type="range"]')) {
    stop();
    select(+e.target.value);
  }
});
document.addEventListener('click', async (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.matches('.copy')) {
    const s = b.dataset.copy || equations[b.dataset.key][1];
    try {
      await navigator.clipboard.writeText(s);
    } catch {
      const el = document.createElement('textarea');
      el.value = s;
      document.body.append(el);
      el.select();
      const ok = document.execCommand('copy');
      el.remove();
      b.focus({ preventScroll: true });
      if (!ok) return window.prompt(say('Select and copy', '请选择后复制'), s);
    }
    const n = document.getElementById('toast');
    n.textContent = say('Copied', '已复制');
    clearTimeout(notice);
    notice = setTimeout(() => (n.textContent = ''), 1500);
    return;
  }
  if (b.hasAttribute('data-case')) return inspectChoice(+b.dataset.case);
  if (b.matches('.play')) {
    if (playing) stop();
    else {
      if (step === 40) step = 0;
      playing = true;
      loop = setInterval(() => select(step + 1), 310);
    }
    return refresh();
  }
  stop();
  if (b.matches('.language')) {
    zh = !zh;
    let id = location.hash.slice(1).replace(/^zh-?/, '');
    if (!id || id === 'top') id = '';
    const target = (zh ? 'zh' + (id ? '-' : '') : '') + id;
    const before = [...root.querySelectorAll('h3[id],.board,.look,.mistakes')]
      .filter((el) => el.getBoundingClientRect().top < 120)
      .at(-1);
    const offset = before?.getBoundingClientRect().top;
    const anchor = before?.id.replace(/^zh-/, '');
    history.replaceState(null, '', '#' + target);
    show();
    if (anchor && offset !== undefined)
      window.scrollBy(
        0,
        document.getElementById((zh ? 'zh-' : '') + anchor).getBoundingClientRect().top - offset,
      );
    $('.language').focus({ preventScroll: true });
    return;
  }
  if (b.matches('.reset')) {
    mode = 0;
    head = 1;
    col = 0;
    return select(0);
  }
  if (b.matches('.one')) return select(step + 1);
  if (b.matches('.dec')) return select(step - 1);
  if (b.matches('.best')) return select(best);
  if (b.hasAttribute('data-mode')) mode = Number(b.dataset.mode);
  if (b.hasAttribute('data-option')) {
    let v = Number(b.dataset.option);
    if (v < 2) col = v;
    else head = v - 2;
  }
  refresh();
});
window.addEventListener('hashchange', () => {
  if (location.hash === '#top') return;
  const next = location.hash.startsWith('#zh');
  if (next !== zh) {
    zh = next;
    show();
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden && playing) {
    stop();
    refresh();
  }
});
show();
if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
