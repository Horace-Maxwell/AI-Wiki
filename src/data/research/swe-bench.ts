import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'swe-bench',
  edition: 'ICLR, 2024 · arXiv 2310.06770v3',
  question: t('A patch applied cleanly. Did it fix the bug?', '补丁能顺利打上，问题就修好了吗？'),
  baseline: t(
    'A generated change may edit exactly the right line and still break a neighboring case. Evaluating repository repairs needs the original issue, a particular revision and tests that distinguish broken behavior from a fix. Comparing a patch to the wording of a human patch would reject alternative solutions.',
    '模型可能改对了那行代码，却破坏了相邻情形。评估仓库修复需要原始问题、指定版本以及能区分故障与修复的测试。只对照人工补丁的写法会错杀其他正确实现。',
  ),
  mechanism: t(
    'Given the issue text, retrieve candidate files with BM25 and ask the model for a patch. Apply it to the specified checkout. For each instance let A denote successful application and T passage of all required tests. Count a resolution only when both hold. Previously failing cases should turn green and protected passing cases should stay green.',
    '给定问题描述，用 BM25 找候选文件，请模型生成补丁，在指定版本应用。令 A 表示应用成功，T 表示要求的测试全过。两项同时满足才算解决。原来失败的用例需要转绿，原来通过的受保护用例还得保持通过。',
  ),
  formula: String.raw`\begin{aligned}R&=\frac1n\sum_{i=1}^n A_i T_i\\&=P(A)\,P(T\mid A)\quad(P(A)>0)\end{aligned}`,
  walk: t(
    'In a fictional run with 100 issues, 60 patches apply and 12 pass all checks. The conditional pass rate is 12/60 = 20%. Multiply by the 60% apply rate to recover a 12% resolution rate. If no patch applies, the count is still zero but the conditional rate is undefined.',
    '假设测 100 个问题，60 份补丁能应用，12 份过完测试。条件通过率为 12/60 = 20%。乘以 60% 应用率，还原 12% 解决率。若没有补丁能应用，解决数仍为零，条件通过率则无定义。',
  ),
  experiment: t(
    'The full benchmark has 2,294 issue instances across 12 Python repositories. Use the full SWE-bench columns of Table 5 in v3, with BM25 retrieval. The same table lists a separate Lite evaluation. For Claude 3 Opus the full apply rate is 46.56% and the resolution rate 3.79%. The setup generates a patch without iterative execution and repair.',
    '完整基准有 12 个 Python 仓库的 2,294 个问题。这里读第 3 版表 5 的完整 SWE-bench 列，检索用 BM25。同表另列 Lite。Claude 3 Opus 在完整版应用率为 46.56%，解决率为 3.79%。这种设置生成一份补丁，没有反复运行和修正。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which patches actually resolve the issue?', '哪些补丁真能解决问题？'),
    metric: t('Full-set resolution rate', '完整集解决率'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('ChatGPT-3.5', 'ChatGPT-3.5'), 0.17],
      [t('GPT-4-turbo', 'GPT-4-turbo'), 1.31],
      [t('Claude 2', 'Claude 2'), 1.97],
      [t('Claude 3 Opus', 'Claude 3 Opus'), 3.79],
    ],
    pair: [0, 3],
    at: t('Table 5, first Resolved column, arXiv v3', '第 3 版表 5，第一个解决率列'),
  },
  interpretation: t(
    'On page 6 the paragraph below the table calls Claude 2 the best performer at 1.96%. Table 5 prints 1.97% for it and also lists Opus at 3.79%. The chart follows the labeled cells. The 4.8% result for Claude 2 comes from a separate oracle that reveals the files edited by the reference fix.',
    '第 6 页表下文字称 Claude 2 以 1.96% 领先。表 5 该行却是 1.97%，还列出 Opus 的 3.79%。图中按带列名的单元格取值。Claude 2 的 4.8% 来自另一项实验，提前给出参考修复改过的文件。',
  ),
  caveat: t(
    'A test suite has blind spots. Passing it need not guarantee maintainability, runtime cost or behavior on untested inputs. These results describe the named versions with a particular file-selection strategy, not later agent systems.',
    '测试套件有盲点，过关不保证可维护性、运行成本和未测输入行为。分数对应列出的版本和特定文件选择策略，不代表后来的智能体系统。',
  ),
  next: {
    title: 'Evaluating Large Language Models Trained on Code',
    url: 'https://arxiv.org/pdf/2107.03374v2',
    guide: 'evaluating-large-language-models-trained',
    where: t('Codex, Figure 1 and Section 2 on pass@k', 'Codex 图 1 与第 2 节的 pass@k'),
    lesson: t(
      'HumanEval asks whether at least one generated function passes its tests within a sampling budget. SWE-bench adds retrieval, repository state and patch application. A percentage point has a different denominator.',
      'HumanEval 问给定采样预算下，至少一个生成函数能否通过测试。SWE-bench 还涉及检索、仓库状态和应用补丁。两者的百分比分母不同。',
    ),
  },
  checks: [
    [
      t('Can better formatting alone raise the apply rate?', '只改善格式能提高应用率吗？'),
      t(
        'Yes. A parseable diff can apply without changing the faulty behavior. Check the resolution column separately.',
        '能。可解析的差异文件能应用，却可能不改变故障行为。还要单看解决率列。',
      ),
    ],
    [
      t(
        'Is knowing the edited files the same as knowing the fix?',
        '知道要动哪些文件就知道怎么修了吗？',
      ),
      t(
        'No. It removes some search uncertainty. The model must still design a compatible change across the selected files.',
        '不是。它只减少了一部分查找的不确定性，模型仍需在相关文件之间设计兼容的改动。',
      ),
    ],
  ],
  locations: t(
    'Abstract, pp. 2–3 on tests, Section 4, Table 5 and the conflicting text on p. 6. Oracle in Table 18.',
    '摘要，第 2–3 页的测试，第 4 节，表 5 与第 6 页冲突文字。已知文件的实验见表 18。',
  ),
  model: trace(
    'experiment',
    t('Where do the patches disappear?', '补丁在哪一关被淘汰？'),
    t('Applicable patches', '可应用补丁数'),
    t(
      'Use 100 invented issues. Exactly one in five applicable patches passes the full test gate. Vary the number that apply in multiples of 5.',
      '虚构 100 个问题。能应用的补丁中恰好五分之一过完测试。每次以 5 为单位改变可应用数量。',
    ),
    6,
    [0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0],
    { label: t('Could not apply', '应用失败'), tex: String.raw`100-@x`, compute: (x) => 100 - x },
    {
      label: t('Applied but failed tests', '应用后测试失败'),
      tex: String.raw`4\cdot @x/5`,
      compute: (x, _a) => (4 * x) / 5,
    },
    {
      label: t('Issues resolved', '解决数'),
      tex: String.raw`100-@a-@b`,
      compute: (_x, a, b) => 100 - a - b,
    },
  ),
} satisfies Review;
