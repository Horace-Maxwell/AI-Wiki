import { memo, type ReactNode } from 'react';
import Formula from './Formula';

/** Only these exact, authored fragments have a math rendering. Code, learner
 * responses and other text are never parsed as TeX. Keep the source wording
 * for screen readers and the quiz bank. */
const literals: Record<string, string> = {
  'f(x) = 2x + 1': 'f(x)=2x+1',
  'f(3)': 'f(3)',
  '2x + 1': '2x+1',
  '2x + 10': '2x+10',
  'x²': 'x^2',
  'x = 3': 'x=3',
  'x = 2': 'x=2',
  'y = (3 × x)²': 'y=(3x)^2',
  'a = 2': 'a=2',
  'b = 1': 'b=1',
  'a² + b²': 'a^2+b^2',
  'a = b = 1': 'a=b=1',
  'w = 3': 'w=3',
  'w = 2': 'w=2',
  'b = 0': 'b=0',
  '900w − 2714': '900w-2714',
  'w₁ × x': 'w_1 x',
  'w₂ × h': 'w_2 h',
  'w₂': 'w_2',
  'h = w₁ × x': 'h=w_1 x',
  'h = w1 × x': 'h=w_1 x',
  'out = w₂ × h': String.raw`\mathrm{out}=w_2 h`,
  'out = w2 × h': String.raw`\mathrm{out}=w_2 h`,
  '∂out/∂w₂ = h': String.raw`\frac{\partial\,\mathrm{out}}{\partial w_2}=h`,
  'h1 = ReLU(a + b)': String.raw`h_1=\operatorname{ReLU}(a+b)`,
  'h2 = ReLU(a + b − 1)': String.raw`h_2=\operatorname{ReLU}(a+b-1)`,
  'out = h1 − 2h2': String.raw`\mathrm{out}=h_1-2h_2`,
  'ReLU(−5)': String.raw`\operatorname{ReLU}(-5)`,
  'ReLU(1 + 1)': String.raw`\operatorname{ReLU}(1+1)`,
  'ReLU(1 + 1 − 1)': String.raw`\operatorname{ReLU}(1+1-1)`,
  '3 × (2x + 1) + 4': String.raw`3(2x+1)+4`,
  '6x + 7': '6x+7',
  'Q · K': String.raw`Q\cdot K`,
  '√d': String.raw`\sqrt{d}`,
  '−∞': String.raw`-\infty`,
  '−log(p)': String.raw`-\log(p)`,
  'exp(−3.841)': String.raw`e^{-3.841}`,
  'exp(0)': String.raw`e^{0}`,
  'exp(2)': String.raw`e^{2}`,
  'exp(10)': String.raw`e^{10}`,
  'log(0)': String.raw`\log(0)`,
  'log(0.5)': String.raw`\log(0.5)`,
  'log(7.389)': String.raw`\log(7.389)`,
  '3 × 3': String.raw`3\times 3`,
  '4 × 4': String.raw`4\times 4`,
  '14 ÷ 5': String.raw`\frac{14}5`,
  '8 ÷ 5': String.raw`\frac85`,
  '2 × 3 + 1': String.raw`2\cdot 3+1`,
  '2 × 5 + 3 × 1': String.raw`2\cdot5+3\cdot1`,
  '3 × 12': String.raw`3\cdot12`,
  '3 × 6': String.raw`3\cdot6`,
  '2 × 3': String.raw`2\cdot3`,
  '12 ÷ 4': String.raw`\frac{12}{4}`,
  '20 × 3 + 1 × 10 + 1': String.raw`20\cdot3+1\cdot10+1`,
  '−3 + 0 + 3': '-3+0+3',
  '2 + 4 = 6': '2+4=6',
  '3 + 1 = 4': '3+1=4',
  '[2, 3]': '[2,3]',
  '[3, 2]': '[3,2]',
  '[4, 1]': '[4,1]',
  '[5, 1]': '[5,1]',
  '[3, 10]': '[3,10]',
  '[20, 1]': '[20,1]',
  '[−1, 0, 1]': '[-1,0,1]',
  '[1, 0, 0]': '[1,0,0]',
  '[2, 1, 0]': '[2,1,0]',
  '[12, 11, 10]': '[12,11,10]',
  '(2, 3)': '(2,3)',
  '(3, 4)': '(3,4)',
  '(2, 2)': '(2,2)',
  '(2, 4)': '(2,4)',
  '(4, 2)': '(4,2)',
  '(6, 4)': '(6,4)',
};
const chunks = Object.keys(literals).sort((a, b) => b.length - a.length);
const code =
  /^(?:first-code|variables|lists|decisions|loops|functions|counting-words|errors|numpy)-\d$/;
const inWord = (s: string | undefined) => s !== undefined && /[a-zA-Z0-9._]/.test(s);
export const QuestionText = memo(function QuestionText({ id, text }: { id: string; text: string }) {
  if (code.test(id)) return text;
  const out: ReactNode[] = [];
  let start = 0;
  for (let i = 0; i < text.length; i++) {
    const fragment = chunks.find(
      (f) =>
        text.startsWith(f, i) &&
        !(inWord(f[0]) && inWord(text[i - 1])) &&
        !(inWord(f.at(-1)) && inWord(text[i + f.length]) && text[i + f.length] !== '.'),
    );
    if (!fragment) continue;
    out.push(
      text.slice(start, i),
      <span key={i} className="quiz-inline" data-original={fragment}>
        <Formula tex={literals[fragment]!} />
      </span>,
    );
    start = i + fragment.length;
    i = start - 1;
  }
  if (!out.length) return text;
  return (
    <>
      {out}
      {text.slice(start)}
    </>
  );
});
