import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'recursive-functions-symbolic-expressions-their',
  edition: 'Communications of the ACM, 1960',
  fullText: 'https://www-formal.stanford.edu/jmc/recursive.pdf',
  question: t(
    'Why does joining a short list to a long one cost less than reversing their order?',
    '把短表接在长表前，为什么可能比反过来便宜？',
  ),
  baseline: t(
    'Imagine two chains of cards. Each card points to the next, and the original chains must remain intact. To attach the second chain after the first, the last pointer in the first chain needs a new destination. Changing that card by copying it makes its predecessor need a new pointer too. The change propagates back to the front.',
    '想象两串卡片，每张都指向下一张，原来的卡片串还得保持不动。把第二串接到第一串尾部，就得给第一串末张卡换个指向。若靠复制这张卡来改动，它前面的卡也需要新指针。变化一路传回开头。',
  ),
  mechanism: t(
    'McCarthy builds symbolic expressions from atoms and pairs. The predicates atom and eq test atomicity and atomic equality. The operations car and cdr take a pair apart and cons builds a pair. On a proper list the first part is the head and the second the remaining list. The empty list ends the recursion for append.',
    '麦卡锡用原子与序对构造符号表达式。谓词 atom 判断是否为原子，eq 比较原子是否相等。car 和 cdr 拆开序对，cons 构造序对。对正规列表，前一部分是表头，后一部分是余下的表。遇到空表，append 的递归就结束。',
  ),
  formula: String.raw`\begin{aligned}\operatorname{append}([],y)&=y\\\operatorname{append}(a::x,y)&=a::\operatorname{append}(x,y)\\C(0)&=0,\quad C(n)=1+C(n-1)=n\end{aligned}`,
  walk: t(
    'Append [A,B] to the front of [C,D,E]. The empty tail returns the second list. Build a new B cell pointing to C, then a new A cell pointing to B. There are two new cells and three reused ones. Reversing the arguments needs three new cells and changes the item order.',
    '把 [A,B] 放到 [C,D,E] 前。递归到空尾表就返回第二张表。先新建指向 C 的 B 单元，再新建指向 B 的 A 单元。共新建两格，复用三格。对调参数要新建三格，元素顺序也改变。',
  ),
  experiment: t(
    'The paper goes further by representing functions themselves as symbolic expressions. Its universal apply evaluates a represented function on arguments. The implementation discussion reports compiled functions running about 60 times as fast as interpreted ones in that system. This comparison concerns execution strategy, separate from the recurrence for allocated cells.',
    '论文还把函数本身表示成符号表达式。通用函数 apply 对给定参数求出所表示函数的值。实现部分报告在当时的系统里，编译函数的运行速度约为解释执行的 60 倍。这是执行方式的比较，和新分配单元数的递推分属两个问题。',
  ),
  comparison: {
    kind: 'example',
    title: t('How many pairs must append allocate?', 'append 要分配多少个序对？'),
    metric: t('New pair cells', '新建序对单元'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('Left length 0', '左表长 0'), 0.0],
      [t('Left length 1', '左表长 1'), 1.0],
      [t('Left length 2', '左表长 2'), 2.0],
      [t('Left length 5', '左表长 5'), 5.0],
      [t('Left length 10', '左表长 10'), 10.0],
    ],
    pair: [0, 4],
    at: t(
      'Direct recursive append, fixed right list, one allocation per cons',
      '直接递归的 append，右表固定，每次 cons 分配一格',
    ),
  },
  interpretation: t(
    'The result can grow when the right list grows without adding allocations inside append. Runtime is linear in the length of the left list under constant-time pair operations. A direct recursive evaluation also keeps pending calls.',
    '右表增长会让结果变长，却不增加 append 内部分配。在序对操作为常数时间时，运行时间和左表长度成正比。直接递归求值还会保留未完成的调用。',
  ),
  caveat: t(
    'Sharing relies on keeping the shared tail intact. Mutating a shared pair can alter what several lists appear to contain. Cyclic structures would also defeat the empty-tail stopping argument. The historical timing ratio is specific to one implementation.',
    '共享依赖共用尾部保持不变。修改共享序对可能改变多个列表呈现的内容。循环结构也会破坏遇空即停的论证。历史速度比只属于当时那种实现。',
  ),
  next: {
    title: 'On Computable Numbers, with an Application to the Entscheidungsproblem',
    url: 'https://www.cs.ox.ac.uk/activities/ieg/e-library/sources/tp2-ie.pdf',
    guide: 'computable-numbers-application-entscheidungsproblem',
    where: t('On Computable Numbers, Section 6', '《论可计算数》第 6 节'),
    lesson: t(
      'A universal machine reads an encoded rule table. Here apply consumes an expression representing a function. Trace the point where one computation takes the description of another as data.',
      '通用机读取编码的规则表。这里的 apply 接受代表函数的表达式。可以追踪一个计算何时把另一个计算的描述当作数据。',
    ),
  },
  checks: [
    [
      t('What is shared when the left list is empty?', '左表为空时共享了什么？'),
      t(
        'The base case returns the right list directly. Every existing pair in that list is reused and no new pair is needed.',
        '基例直接返回右表。右表里所有原有序对都能复用，无需新建序对。',
      ),
    ],
    [
      t(
        'Why can repeatedly appending one item become expensive?',
        '为什么反复往尾部追加一个元素会变贵？',
      ),
      t(
        'Each new append copies the growing prefix. Starting empty and adding n singleton lists requires 0 + 1 + … + (n − 1) copied pairs, or n(n − 1)/2.',
        '每次追加都要复制越来越长的前缀。从空表开始接入 n 个单元素表，复制量为 0 + 1 + … + (n − 1)，即 n(n − 1)/2 对。',
      ),
    ],
  ],
  locations: t(
    'Section 3 on symbolic functions, append on p. 14, universal apply on p. 16, storage and compilation on pp. 27–30.',
    '第 3 节符号函数、第 14 页 append、第 16 页通用 apply、第 27–30 页存储与编译。',
  ),
  model: trace(
    'system',
    t('How much copying does repeated append do?', '反复追加要复制多少次？'),
    t('Final list length', '最终表长'),
    t(
      'Start empty. Append one existing singleton at a time. Count only fresh copies of earlier prefixes. The final step adds the next item to a prefix one shorter than the final list.',
      '从空表开始，每次接入一个现成的单元素表。只数复制过的旧前缀单元。最后一步所接的前缀比终表短一格。',
    ),
    4,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0, 30.0, 50.0, 100.0],
    {
      label: t('Last prefix length', '末次前缀长度'),
      tex: String.raw`@x-1`,
      compute: (x) => x - 1,
    },
    {
      label: t('Mean copied per append', '每次平均复制'),
      tex: String.raw`\frac{@a}{2}`,
      compute: (_x, a) => a / 2,
    },
    {
      label: t('Total copies', '总复制量'),
      tex: String.raw`@b\cdot @x`,
      compute: (x, _a, b) => b * x,
    },
  ),
} satisfies Review;
