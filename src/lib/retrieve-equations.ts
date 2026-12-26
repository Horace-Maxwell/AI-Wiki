import { combined, coordinateAdds, type Result } from './retrieve-study';
import { SOFTEN, K1, B } from './retrieve-lab';
import { aligned as lines, pair, number as n, par } from './worked';
/** Query tokens stay in HTML. Pass only indexes and finite scores to KaTeX. */
export function lexicalMath(result: Result, index: number, term: number) {
  const hits = result.bm[index]!,
    p = hits.parts[term];
  if (!p) return;
  const N = result.words.length,
    len = result.words[index]!.length;
  const avg = result.words.reduce((a, w) => a + w.length, 0) / N;
  const scale = K1 * (1 - B + (B * len) / avg);
  return {
    rare: pair(
      String.raw`I=\ln\left(1+\dfrac{N-d+0.5}{d+0.5}\right)`,
      lines(String.raw`N&=${N},\ d=${p.holding}`, String.raw`I&\approx ${n(p.rare, 6)}`),
    ),
    length: pair(
      lines('b&=' + B + ',\\ k_1=' + K1, String.raw`C&=k_1(1-b+bL/\bar L)`),
      lines(
        String.raw`L&=${len},\ \bar L\approx ${n(avg, 3)}`,
        String.raw`C&\approx ${n(scale, 6)}`,
      ),
    ),
    term: pair(
      String.raw`F=\dfrac{f(k_1+1)}{f+C}`,
      lines(
        String.raw`F&\approx \dfrac{${p.times}\cdot ${n(K1 + 1)}}{${p.times}+${n(scale, 5)}}`,
        String.raw`&\approx ${n(p.often, 6)}`,
      ),
    ),
    sum: pair(
      lines('s_j&=I_jF_j', String.raw`S&=\sum_j s_j`),
      lines(
        String.raw`s_{${term + 1}}&\approx ${n(p.score, 6)}`,
        String.raw`S&\approx ${n(hits.score, 6)}`,
      ),
    ),
    scale,
  };
}
export function similarityMath(r: Result, i: number, j: number) {
  const a = r.q,
    b = r.each[i]!;
  if (!a.length || !b.length) return;
  const d = coordinateAdds(a, b)[j]!;
  const raw = a.v.reduce((s, x, k) => s + x * b.v[k]!, 0);
  return {
    raw,
    coordinate: pair(
      String.raw`c_j=\dfrac{q_j}{\|q\|}\dfrac{x_j}{\|x\|}`,
      lines(
        String.raw`c_{${j + 1}}&\approx${n(d.q, 6)}`,
        String.raw`&\quad\cdot${par(d.d, 6)}`,
        String.raw`&\approx${n(d.term, 7)}`,
      ),
    ),
    score: pair(
      String.raw`S=\sum_j c_j=\dfrac{q^\top x}{\|q\|\|x\|}`,
      lines(
        String.raw`q^\top x&\approx${n(raw)}`,
        String.raw`\|q\|&\approx${n(a.length)}`,
        String.raw`\|x\|&\approx${n(b.length)}`,
        String.raw`S&\approx${n(r.close[i]!, 7)}`,
      ),
    ),
  };
}
export function fusionMath(r: Result, i: number) {
  const votes = combined(i, r);
  const vote = (k: 'words' | 'meaning') =>
    votes[k] ? String.raw`\dfrac1{${SOFTEN}+${r.ranks[k].indexOf(i) + 1}}` : '0';
  return pair(
    String.raw`S=\sum_{j:i\in L_j}\dfrac{1}{${SOFTEN}+r_j(i)}`,
    lines(
      String.raw`S&=${vote('words')}+${vote('meaning')}`,
      String.raw`&\approx ${n(r.joint[i]!, 7)}`,
    ),
  );
}
