import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'computable-numbers-application-entscheidungsproblem',
  edition: 'Proc. London Math. Soc. 1936',
  question: t(
    'A machine can imitate any other machine. Can it also tell what each one will eventually do?',
    '一台机器能模拟其他任何机器，它也能判定每台机器最终会做什么吗？',
  ),
  baseline: t(
    'A person working a long calculation reads a mark, remembers a small amount and writes another mark. Turing separated the finite rules for those actions from a tape that can keep growing. Once the rules themselves can be written on tape, a single machine can follow many different rule tables.',
    '人做长计算时看一个记号，记住少量信息，再写下一个记号。图灵把规定动作的有限规则和可以不断延伸的纸带分开。规则本身一旦能写到纸带上，同一台机器就能执行许多不同的规则表。',
  ),
  mechanism: t(
    'In a modern notation the state q and scanned symbol s determine a new state, a written symbol and a head movement. The universal machine U reads an encoded machine and simulates its output. Turing calls a machine circle-free when it prints infinitely many output digits. A machine can keep working on scratch symbols forever while printing only finitely many digits.',
    '用今天的记号，状态 q 和读到的符号 s 决定新状态、写入符号和读写头移动。通用机 U 读取机器编码，模拟它的输出。图灵把能印出无穷多个输出数字的机器叫作无循环机。一台机器可能永远在草稿符号上忙碌，却只印出有限个输出数字。',
  ),
  formula: String.raw`\begin{aligned}\delta(q,s)&=(q',s',m),\quad m\in\{-1,0,1\}\\U(\langle M\rangle)&\sim M\quad\text{on output digits}\\b_n&=1-a_{nn},\quad a_{nn}\in\{0,1\}\end{aligned}`,
  walk: t(
    'Imagine listing infinite binary streams. The first three begin 001, 111 and 010. Read the first digit of row one, second of row two and third of row three. That diagonal is 010. Flip each digit to get 101. The new prefix already differs from each listed row in its own column.',
    '假设列出许多无限二进制流。前三行分别以 001、111、010 开头。取第一行第一位、第二行第二位、第三行第三位，得到对角线 010。逐位翻转得到 101。这个新前缀在每一行对应的那一列都和该行不同。',
  ),
  experiment: t(
    'Here is a diagonal proof of the obstruction. Suppose a decision procedure could select exactly the circle-free descriptions. Enumerate the selected machines and simulate the nth until it emits its nth digit. Each wait ends by assumption. Complement that digit to compute a stream missing from the supposedly complete list. Turing also shows that deciding whether a given symbol ever appears is impossible and connects that question to first-order provability.',
    '用对角线法可以看清障碍。假设有判定程序筛出全部且仅有的无循环机器描述。依次列出入选机器，模拟第 n 台，直到它印出第 n 位。按假设，每次等待都会结束。逐位取反就能算出一条不在这份完备清单里的流，产生矛盾。图灵还说明无法普遍判定某个符号是否会出现，并把它联系到一阶逻辑可证性。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'How often does 101 disagree with each three-digit prefix?',
      '101 和每个三位前缀有几处不同？',
    ),
    metric: t('Mismatched positions', '不同的位数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('001', '001'), 1.0],
      [t('111', '111'), 1.0],
      [t('010', '010'), 3.0],
    ],
    pair: [0, 2],
    at: t(
      'Count differing positions against 101 in the three illustrative prefixes',
      '三个示意前缀逐位和 101 比较',
    ),
  },
  interpretation: t(
    'One mismatch suffices to rule out equality. For a finite table one can append the missing row. The contradiction requires a purported effective list covering every infinite computable stream, including the one made from that list.',
    '一处不同就足以排除相等。有限表可以添上漏掉的行。要产生矛盾，需要假设有一份能有效枚举全部无限可计算流的清单，连根据它自身造出的那条流也要在内。',
  ),
  caveat: t(
    'The proof rules out one terminating procedure that always answers correctly for all descriptions. Particular machines can still be analyzed. The claim that this model captures every mechanical calculation also needs an argument about what a human calculator can do.',
    '证明排除的是一个对全部描述都停机且都答对的判定程序。具体机器仍然可以分析。若要主张这个模型涵盖所有机械计算，还要论证人类计算者能做哪些动作。',
  ),
  next: {
    title: 'Recursive Functions of Symbolic Expressions and Their Computation by Machine, Part I',
    url: 'https://www-formal.stanford.edu/jmc/recursive.pdf',
    guide: 'recursive-functions-symbolic-expressions-their',
    where: t(
      'Recursive Functions of Symbolic Expressions, the universal function apply',
      '《符号表达式的递归函数》中的通用函数 apply',
    ),
    lesson: t(
      'Turing writes a machine description on tape. McCarthy represents a function as symbolic data that another function can interpret. Both make the instructions themselves available as input.',
      '图灵把机器描述写在纸带上。麦卡锡把函数表示成另一个函数可以解释的符号数据。两者都让指令本身成为输入。',
    ),
  },
  checks: [
    [
      t(
        'Does a repeating output make a machine circular in Turing’s sense?',
        '输出反复重复，按图灵的说法就算循环机吗？',
      ),
      t(
        'A machine printing 010101 forever emits infinitely many figures. It is circle-free under the paper’s definition despite the periodic output.',
        '永远打印 010101 的机器会发出无穷多个数字。按论文定义它是无循环机，尽管输出有周期。',
      ),
    ],
    [
      t(
        'Why not stop a simulation after a million steps and declare failure?',
        '模拟一百万步就停下来判失败，为什么不行？',
      ),
      t(
        'Silence during a fixed prefix does not rule out another digit later. A timeout is a resource policy, not a proof about every future step.',
        '有限前缀里没有输出，排除不了稍后再印一位。超时是资源管理约定，无法证明未来每一步都会怎样。',
      ),
    ],
  ],
  locations: t(
    'Sections 1–2 on machines and circularity, Section 6 on universal simulation, Sections 8–9 and Section 11.',
    '第 1–2 节机器与循环性、第 6 节通用模拟、第 8–9 节及第 11 节。',
  ),
  model: trace(
    'proof',
    t('Can any diagonal escape a flipped bit?', '对角线上有哪一位能逃过取反？'),
    t('Diagonal code', '对角线编码'),
    t(
      'Encode three diagonal bits as an integer from 0 to 7, most significant bit first. Keep leading zeros. Flip all three. The final integer is the new three-bit prefix. Try 2, which encodes 010.',
      '把三位对角线按高位在前编码为 0 至 7 的整数，保留前导零。将三位全部取反。末项整数表示新的三位前缀。试试代表 010 的 2。',
    ),
    2,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
    {
      label: t('Flipped high bit', '取反后的高位'),
      tex: String.raw`1-\lfloor @x/4\rfloor`,
      compute: (x) => 1 - Math.floor(x / 4),
    },
    {
      label: t('Flipped lower pair', '取反后的低两位'),
      tex: String.raw`3-(@x\bmod4)`,
      compute: (x, _a) => 3 - (x % 4),
    },
    {
      label: t('New prefix code', '新前缀编码'),
      tex: String.raw`4\cdot @a+@b`,
      compute: (_x, a, b) => 4 * a + b,
    },
  ),
} satisfies Review;
