import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'machine-oriented-logic-based-resolution',
  edition: 'Journal of the ACM, 1965',
  question: t(
    'How can deleting two opposite statements prove a conclusion?',
    '消去两个相反的文字，怎么能证明结论？',
  ),
  baseline: t(
    'You know that every robin is a bird and that Pip is a robin. To check whether Pip is a bird, temporarily assume the opposite. Robinson’s method looks for a contradiction by combining clauses. A clause is a disjunction of literals, each a statement or its negation. An empty clause has no way to be true. The display uses CNF for conversion to an equisatisfiable clause set and a square for the empty clause.',
    '已知知更鸟都是鸟，皮普是知更鸟。要验证皮普是不是鸟，先暂时假设它不是。罗宾逊的方法合并子句来寻找矛盾。子句是若干文字的析取，每个文字是一个原子命题或其否定。空子句没有任何能使它为真的项。式中 CNF 表示转为等可满足的子句集，方框表示空子句。',
  ),
  mechanism: t(
    'Rename variables in different clauses apart. Find a substitution σ that makes one positive atom and the atom of a negative literal identical. Remove the complementary pair and apply σ to the union of the remaining literals. A most general unifier leaves every other unifier obtainable by further substitution. Unification checks a local match. Resolution search chooses the next clauses.',
    '先把不同子句的变量改成互不冲突的名字。找替换 σ，让一个正文字的原子与一个负文字的原子相同。去掉这对互补文字，对剩余文字的并集应用 σ。最一般合一子允许通过进一步替换得到其他任何合一子。合一只检查局部匹配，归结搜索负责选下一对子句。',
  ),
  formula: String.raw`\begin{aligned}\frac{C\lor P(x)\qquad D\lor\neg P(a)}{(C\lor D)\sigma}&\quad \sigma=\{x\mapsto a\}\\S\models G&\iff S\cup\{\neg G\}\text{ is unsatisfiable}\\&\iff\operatorname{CNF}(S\cup\{\neg G\})\vdash_{\rm res}\Box\end{aligned}`,
  walk: t(
    'Write the rule as ¬Robin(x) ∨ Bird(x). Resolving it with Robin(Pip) sets x to Pip and leaves Bird(Pip). Resolve that unit with the temporary assumption ¬Bird(Pip). Nothing remains. The empty clause witnesses a contradiction in the enlarged set.',
    '把规则写成 ¬Robin(x) ∨ Bird(x)。与 Robin(Pip) 归结，令 x 为 Pip，剩 Bird(Pip)。再和临时假设 ¬Bird(Pip) 归结，什么也不剩。空子句见证扩充后的集合有矛盾。',
  ),
  experiment: t(
    'For finite first-order clause sets the Resolution Theorem ties unsatisfiability to a finite derivation of the empty clause under the full calculus. The Unification Theorem supplies a terminating local procedure. On p. 18 the paper presents six simplification stages and a final resolution. A reported 21-minute unsuccessful run belongs to an earlier program.',
    '对有限一阶子句集，归结定理把不可满足性和完整演算中有限步推出空子句联系起来。合一定理给出可终止的局部程序。第 18 页展示六个简化阶段和最后一次归结。文中的 21 分钟未成功运行属于早先的程序。',
  ),
  comparison: {
    kind: 'example',
    title: t('How many candidate pairs can a naive pass face?', '一次朴素扫描要面对多少候选对子？'),
    metric: t('Unordered pairs of distinct clauses', '不同子句的无序对数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('2 clauses', '2 个子句'), 1.0],
      [t('4 clauses', '4 个子句'), 6.0],
      [t('8 clauses', '8 个子句'), 28.0],
      [t('16 clauses', '16 个子句'), 120.0],
      [t('32 clauses', '32 个子句'), 496.0],
    ],
    pair: [0, 4],
    at: t(
      'Enumerate pairs once before checking signs, predicate names or substitutions',
      '检查正负、谓词名和替换之前，把每一对枚举一次',
    ),
  },
  interpretation: t(
    'Doubling from 16 to 32 more than quadruples the pairs. Most may be useless. The count describes one pass through distinct parents, without new resolvents, factoring or repeated work.',
    '从 16 翻到 32，候选对数增至四倍以上。多数对子可能无用。这里只数遍历不同父子句的一轮，没有计入新归结式、因子化或重复工作。',
  ),
  caveat: t(
    'A fair search can find a finite refutation when one exists. It can run forever on a satisfiable first-order set. A time limit without a proof cannot establish satisfiability. The single binary example omits the factoring needed in a general completeness treatment.',
    '公平搜索在存在有限反驳时能找到它。对可满足的一阶集合却可能永远运行。超时没找到证明不代表可满足。这个二元例子还省略了一般完备性论证需要的因子化。',
  ),
  next: {
    title: 'On Computable Numbers, with an Application to the Entscheidungsproblem',
    url: 'https://www.cs.ox.ac.uk/activities/ieg/e-library/sources/tp2-ie.pdf',
    guide: 'computable-numbers-application-entscheidungsproblem',
    where: t('On Computable Numbers, Section 11', '《论可计算数》第 11 节'),
    lesson: t(
      'Turing rules out a universal terminating decision procedure for the relevant first-order problem. Resolution can still find every finite refutation with a fair search. Notice which side has a finite witness.',
      '图灵排除了相关一阶问题上总能终止的通用判定程序。归结仍可借公平搜索找出每个有限反驳。注意哪一侧有有限见证。',
    ),
  },
  checks: [
    [
      t('Why apply the substitution to the part left behind?', '为什么剩下的部分也要应用替换？'),
      t(
        'The same x occurs in the premise and conclusion of the robin rule. Leaving Bird(x) would assert a universal fact about all objects after learning only about Pip.',
        '知更鸟规则的前提和结论里出现同一个 x。若留下 Bird(x)，就会把只针对皮普的事实误说成关于全部对象的全称结论。',
      ),
    ],
    [
      t('Is the empty clause the same as an empty set of clauses?', '空子句和空子句集一样吗？'),
      t(
        'The empty disjunction is false. An empty conjunction of clauses is true. A set containing the empty clause is therefore unsatisfiable.',
        '空析取为假。子句的空合取为真。因此包含空子句的集合不可满足。',
      ),
    ],
  ],
  locations: t(
    'Clauses on p. 3, Resolution Theorem on p. 8, Unification Theorem on p. 11 and Section 7, especially p. 18.',
    '第 3 页子句、第 8 页归结定理、第 11 页合一定理与第 7 节，特别是第 18 页。',
  ),
  model: trace(
    'proof',
    t('How fast can the candidate pool grow?', '候选对子增加有多快？'),
    t('Stored clauses', '已存子句数'),
    t(
      'Count unordered pairs of different parent clauses in a single pass. Remove self-pairs and divide out the duplicate order. A possible pair may have no unifiable literals.',
      '只数一轮中不同父子句的无序对。剔除自配对，再消去顺序造成的重复。候选对子未必有可以合一的文字。',
    ),
    6,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0, 24.0, 32.0, 48.0, 64.0, 100.0],
    { label: t('Other partners', '其余搭档数'), tex: String.raw`@x-1`, compute: (x) => x - 1 },
    {
      label: t('Ordered pairs', '有序对数'),
      tex: String.raw`@x\cdot @a`,
      compute: (x, a) => x * a,
    },
    {
      label: t('Unordered pairs', '无序对数'),
      tex: String.raw`\frac{@b}{2}`,
      compute: (_x, _a, b) => b / 2,
    },
  ),
} satisfies Review;
