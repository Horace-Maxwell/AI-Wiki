# fuzzy-logic — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04.

## Scope

**This article answers:** what a fuzzy set is (a class with graded membership, a membership function into [0, 1]); the standard operations (complement 1 − μ, union as max, intersection as min, product, concentration and dilation); other conjunctions and disjunctions (triangular norms and co-norms); linguistic variables and hedges ("very" as squaring); how a degree of membership differs from a probability, as attributed positions; which classical laws fail with min/max/1 − x; and the main critique (Elkan 1993) with the fuzzy-logic community's replies, presented as a contested exchange.

**Neighbouring topics (catalogue IDs):**
- Published, link these: `propositional-logic` (two-valued connectives and truth tables, which min/max/1 − x reproduce on {0, 1}), `boolean-logic-history`, `probability-axioms` and `conditional-probability` (the probability reading the article contrasts with), `aleatoric-epistemic` (other kinds of uncertainty), `mycin` (another rule system with fixed numeric combination rules; useful next to Elkan's critique), `bayesian-networks` (Elkan contrasts truth-functional combination with Pearl-style reasoning, one sentence only).
- Batch-020 siblings, write as inline code only: `fuzzy-control` (owns fuzzy controllers, Mamdani/Sugeno inference, defuzzification and applications — this article gives at most two sentences and the inline mention), `rough-sets` (a different model of vagueness; name only), `neurosymbolic-ai` (name only, optional in research section).
- Do not discuss fuzzy controllers in depth, possibility theory beyond one attributed sentence, or fuzzy clustering.

## Kind and level

`concept`, level `intermediate` (it assumes basic propositional logic and probability).

## Proposed titles and descriptions

- en title: "Fuzzy logic: degrees of truth, fuzzy sets and the probability question"
- zh title: "模糊逻辑：真值的程度、模糊集与概率之辨"
- en description: "Fuzzy sets give each element a membership grade between 0 and 1: how union, intersection, complement, t-norms and hedges like 'very' work, which classical laws break, how a grade differs from a probability, and what Elkan's critique and its replies argued."
- zh description: "模糊集给每个元素一个 0 到 1 之间的隶属度：并、交、补、三角范数和“很”这样的语言算子如何计算，哪些经典定律不再成立，隶属度与概率有何不同，以及 Elkan 的批评与回应各说了什么。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `zadeh-outline-erl-m342-1972-scoped-020` | L. A. Zadeh, "Outline of a New Approach to the Analysis of Complex Systems and Decision Processes", UC Berkeley ERL Memorandum M342, 24 July 1972 (scanned memo, 72 PDF pages; the journal version is IEEE Trans. SMC 3:28–44, 1973, per Lee's and Elkan's reference lists; journal text not compared). Locators are printed memo page numbers (PDF page = printed + 4). Shared with `fuzzy-control`. | https://www2.eecs.berkeley.edu/Pubs/TechRpts/1972/ERL-m-342.pdf |
| `zadeh-linguistic-variable-erl-m411-1973-scoped-020` | L. A. Zadeh, "The Concept of a Linguistic Variable and its Application to Approximate Reasoning", UC Berkeley ERL Memorandum M411, 15 October 1973 (228 PDF pages; published as three parts in Information Sciences vol. 8–9, 1975, per Lee's reference [147]; journal text not compared). Locators are printed memo pages. | https://www2.eecs.berkeley.edu/Pubs/TechRpts/1973/Archive/ERL-m-411.pdf |
| `zadeh-fuzzy-sets-citation-classic-1980-scoped-020` | L. A. Zadeh, "This Week's Citation Classic" commentary on "Fuzzy sets" (Inform. Contr. 8:338–53, 1965), Current Contents no. 47, 24 Nov 1980, one page, dated 25 Sep 1980. | https://garfield.library.upenn.edu/classics1980/A1980KP91500001.pdf |
| `lee-flc-part2-erl-m8991-1989-scoped-020` | C.-C. Lee, "Fuzzy Logic in Control Systems: Fuzzy Logic Controller – II", UC Berkeley ERL Memorandum M89/91, 31 July 1989 (tech-report version of IEEE Trans. SMC 20(2), 1990; journal text not compared). Used here only for the t-norm/t-conorm definitions. Printed page = PDF page − 4. Shared with `fuzzy-control`. | https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/Archive/ERL-89-91.pdf |
| `elkan-paradoxical-success-1993-scoped-020` | C. Elkan, "The Paradoxical Success of Fuzzy Logic", revised version of the AAAI-93 paper, dated 26 July 1993, 15 pages, from the CMU AI Repository (PostScript converted to PDF). The final version with replies appeared in IEEE Expert in 1994 (per the repository page); that version was not read. Shared with `fuzzy-control`. | https://www.cs.cmu.edu/Groups/AI/util/areas/fuzzy/doc/elkan/elkan2.ps |
| `elkan-replies-ruspini-dubois-prade-1993-scoped-020` | Two 1993 replies collected in the same CMU repository folder: E. H. Ruspini (SRI), "On the purportedly paradoxical nature of fuzzy logic" (posted 3 Aug 1993), and D. Dubois & H. Prade, "Elkan's AAAI paper: an example of common misunderstanding about fuzzy logic" (9 Sep 1993). Plain text, no page numbers; locate by author. The repository's index page (0.html) summarises the controversy. Shared with `fuzzy-control`. | https://www.cs.cmu.edu/Groups/AI/util/areas/fuzzy/doc/elkan/response.txt |

**Not read (do not cite):** Zadeh's 1965 "Fuzzy sets" itself (ScienceDirect returned HTTP 403 to ordinary requests; the TU Delft course copy now redirects to a department page). The 1965 definitions are therefore reported as Zadeh restates them in the 1972 and 1973 memos. Also not read: the IEEE Expert 1994 final version of Elkan with its published replies, Zadeh 1975 journal version, Klir & Folger, Dubois & Prade 1980/1988, Kosko 1990, Gaines 1983.

## Key claims

### Origin
1. Zadeh recalls that the idea of graded membership, with grades in the unit interval (or more generally a partially ordered set), occurred to him in July 1964; the paper "Fuzzy sets" appeared in Information and Control 8:338–353 in 1965. [citation-classic, single page, left column; Crossref date June 1965 not needed]
2. Zadeh's one-line informal definition: a fuzzy set is a class with unsharp boundaries, and an object's grade of membership is a number in the unit interval. [citation-classic, abstract block]
3. Zadeh wrote in 1980 that he chose the adjective "fuzzy" knowing it was pejorative, because it best described imprecision from unsharp class boundaries; he reported over 2,000 papers on fuzzy sets by 1980 and that the journal Fuzzy Sets and Systems started in 1978. [citation-classic, right column]
4. In the same note Zadeh lists the critics' objections: that fuzzy sets are a disguised form of subjective probability, that grades of membership lack an operational definition, and doubt that the theory beats conventional techniques. [citation-classic, right column]

### Fuzzy sets and operations
5. A fuzzy subset A of a universe U is characterized by a membership function μ_A: U → [0, 1] that gives each element its grade of membership. [M342 pp. 9–10]
6. The support of A is the set of points where μ_A is positive; a crossover point has grade 0.5; a fuzzy singleton has a one-point support. [M342 p. 10]
7. Zadeh writes finite fuzzy sets as sums like "several = 0.5/3 + 0.8/4 + 1/5 + 1/6 + 0.8/7 + 0.5/8", where "+" means union, not addition. [M342 pp. 10–11, Eqs. 2.3–2.10]
8. A ⊆ B if and only if μ_A(y) ≤ μ_B(y) for all y (example: 0.6/1 + 0.3/2 is a subset of 0.8/1 + 0.5/2 + 0.6/3). [M342 p. 11]
9. Complement: ¬A has grade 1 − μ_A(y); it corresponds to the word "not". [M342 p. 15, Eq. 2.26; M411 p. 33, Eq. 3.33]
10. Union: A + B has grade max(μ_A, μ_B) (written ∨) and corresponds to "or"; intersection A ∩ B has grade min(μ_A, μ_B) (∧) and corresponds to "and". [M342 pp. 15–16, Eqs. 2.27–2.30; M411 p. 33, Eqs. 3.34–3.36]
11. Product AB has grade μ_A·μ_B; powers A^α raise grades to α; concentration is CON(A) = A² and dilation DIL(A) = A^0.5. [M342 pp. 16–18, Eqs. 2.36, 2.40, 2.44, 2.45; M411 pp. 34–35, Eqs. 3.37–3.41]
12. Zadeh's worked example (M411 Example 3.8): on U = 1 + … + 10, with A = 0.8/3 + 1/5 + 0.6/6 and B = 0.7/3 + 1/4 + 0.5/6, he gives A + B = 0.8/3 + 1/4 + 1/5 + 0.6/6, A ∩ B = 0.7/3 + 0.5/6, AB = 0.56/3 + 0.3/6, A² = 0.64/3 + 1/5 + 0.36/6, 0.4A = 0.32/3 + 0.4/5 + 0.24/6, CON(B) = 0.49/3 + 1/4 + 0.25/6, DIL(B) = 0.84/3 + 1/4 + 0.7/6. The same A, B and the union/intersection results appear in M342 (Eqs. 2.31–2.35). [M411 p. 35; M342 p. 16]
13. Zadeh notes that max and min are not the only possible definitions of union and intersection; min is a "hard" and that allows no trade-off between operands, while the product acts as a "soft" and, and which fits depends on context. [M411 p. 34, Comment 3.7]
14. Lee lists four triangular norms (t-norms) for conjunction — intersection min{x, y}, algebraic product xy, bounded product max{0, x + y − 1}, drastic product (x if y = 1, y if x = 1, else 0) — and states the intersection is the greatest t-norm and the drastic product the least. [Lee II p. 3, Definition 1]
15. Lee lists triangular co-norms for disjunction — union max{x, y}, algebraic sum x + y − xy, bounded sum min{1, x + y}, drastic sum (x if y = 0, y if x = 0, else 1), and a disjoint sum — and says t-norms define conjunctions and co-norms disjunctions in approximate reasoning. [Lee II p. 3, Definition 2]

### Linguistic variables and hedges
16. Zadeh defines a linguistic variable as a variable whose values are sentences in a natural or artificial language: if tall, not tall, very tall, very very tall are values of height, height is a linguistic variable. [M342 summary p. i]
17. Formally, a linguistic variable is a quintuple (name, term set T, universe U, syntactic rule G that generates the terms, semantic rule M that gives each term its meaning as a fuzzy subset of U). [M411 pp. 75–76, Definition 5.1]
18. Values are built from primary terms (e.g. young, old), the negation not and connectives and/or, hedges (very, more or less, slightly…), and markers such as parentheses. [M342 p. 22]
19. Zadeh proposes "very x" = x² (concentration): if John's grade in "old men" is 0.8, his grade in "very old men" is 0.64; "very very x" = x⁴. [M342 pp. 24–25, Eqs. 3.2–3.10]
20. Worked hedge example: small = 1/1 + 0.8/2 + 0.6/3 + 0.4/4 + 0.2/5 gives very small = 1/1 + 0.64/2 + 0.36/3 + 0.16/4 + 0.04/5, and not very small = 0.36/2 + 0.64/3 + 0.84/4 + 0.96/5 (Zadeh then rounds this to one decimal). [M342 p. 24, Eqs. 3.7–3.8; pp. 27–28, Eqs. 4.1–4.5]
21. Zadeh notes "not very exact" (complement of the square) differs from "very inexact" (square of the complement), so the order of hedges and negation matters. [M342 p. 25, Eqs. 3.13–3.14]
22. Zadeh writes that in some contexts "more or less" may be approximated by dilation, x^0.5, but in many instances it acts instead as a fuzzifier — the hedge definitions are context-dependent approximations. [M411 p. 89, Eq. 5.48 and following text]

### Degree versus probability (attributed positions)
23. Zadeh: the compatibility of 28 with "young" being 0.7 has no relation to the probability of age 28; it is a subjective indication of how well 28 fits the label, and the rules for compatibilities differ from those for probabilities, with some parallels. [M411 p. 6]
24. Zadeh repeats that compatibility measures how far a value satisfies a restriction and "has no relation to how probable or improbable" it is. [M411 p. 60, Comment 4.2] (quote is 9 words)
25. Ruspini argues fuzzy logic is not a substitute for probability but represents how far a statement matches or resembles another — roots in similarity rather than likelihood; his example is a purple object being half red. [Ruspini reply, opening section]
26. Dubois and Prade distinguish two meanings: a logic of vague (gradual) predicates under complete information, which can be fully truth-functional, and possibilistic logic, which grades uncertainty about classical propositions and is compositional only for some connectives. [Dubois–Prade reply, sections 1–2]
27. Dubois and Prade note that probability is compositional for negation but P(A ∧ B) and P(A ∨ B) are not functions of P(A) and P(B) without extra assumptions; possibility measures satisfy Π(A ∨ B) = max, and necessity N(A ∧ B) = min. [Dubois–Prade reply, section 2]
28. Elkan states the same point as a critique: there is no function f with t(A ∧ B) = f(t(A), t(B)) valid for every kind of uncertainty; for probabilities the product rule holds only for independent events. [Elkan pp. 5–6]

### What fails, and the Elkan controversy
29. Elkan's Definition 1: t(A ∧ B) = min, t(A ∨ B) = max, t(¬A) = 1 − t(A), and t(A) = t(B) whenever A and B are logically equivalent in classical two-valued logic. [Elkan p. 2]
30. Elkan's Theorem 1: under these four postulates, for any A and B, either t(B) = t(A) or t(B) = 1 − t(A) — so only two truth values are possible; his proof uses the classically equivalent sentences ¬(A ∧ ¬B) and B ∨ (¬A ∧ ¬B), whose fuzzy values differ when t(A) < t(B) < 0.5. [Elkan p. 2; appendix pp. 14–15]
31. Elkan says the theorem does not necessarily apply to systems that modify or drop a postulate, names the fourth postulate as the most controversial, and notes fuzzy logics always reject the law of excluded middle. [Elkan p. 3]
32. Elkan reports a literature search (INSPEC and Computer Articles, over 1.3 million articles since 1988) that found no deployed expert system using fuzzy logic as its main formalism for uncertain reasoning, and argues fixed, domain-independent combination operators do not work for uncertain knowledge (his melon example: min{0.5, 0.8} = 0.5 although the two pieces of evidence reinforce each other). [Elkan pp. 4–5]
33. Elkan concludes that fuzzy logic's success is in heuristic control, that the controllers succeed because they are small, shallow and tuned rather than because of fuzzy logic, and calls the opposite assumption post hoc, ergo propter hoc. [Elkan pp. 6–10] (details belong to `fuzzy-control`)
34. Ruspini replies that Elkan's "equivalent" means classical equivalence, which is bound to fail because many classical tautologies are not valid in fuzzy logic; with min/max/1 − x, excluded middle max(t, 1 − t) = 1 already forces t ∈ {0, 1}, and Elkan's chosen equivalence implicitly assumes excluded middle. [Ruspini reply, middle section]
35. Ruspini adds that Łukasiewicz-style operators (bounded sum and product) keep excluded middle and contradiction but lose idempotence, and they collapse too if idempotence is demanded: min(2t, 1) = t forces t ∈ {0, 1}; he cites Klir & Folger that logics satisfying excluded middle and contradiction cannot be idempotent or distributive. [Ruspini reply]
36. Dubois and Prade make the same structural point: no operations give [0, 1] a Boolean lattice structure; min/max keep idempotence but not excluded middle, bounded operators keep excluded middle but not idempotence; they add that assuming excluded middle or contradiction alone is enough for the triviality result. [Dubois–Prade reply, section 1]
37. The CMU repository's summary describes the dispute as being about the relevance of the premises (the logical-equivalence axiom), not the validity of the proof. [CMU repository index page https://www.cs.cmu.edu/Groups/AI/util/areas/fuzzy/doc/elkan/0.html, read as part of `elkan-replies-ruspini-dubois-prade-1993-scoped-020`]

## Equations

Display equations (identical in both languages):

$$
\mu_{\neg A}(u) = 1 - \mu_A(u), \qquad \mu_{A \cup B}(u) = \max\{\mu_A(u), \mu_B(u)\}, \qquad \mu_{A \cap B}(u) = \min\{\mu_A(u), \mu_B(u)\}
$$
Plain reading: "not" flips the grade; "or" takes the larger grade; "and" takes the smaller. [M342 Eqs. 2.26–2.29]

$$
x \ast y \in \Big\{\min\{x,y\},\; xy,\; \max\{0,\,x+y-1\}\Big\}, \qquad x \dotplus y \in \Big\{\max\{x,y\},\; x+y-xy,\; \min\{1,\,x+y\}\Big\}
$$
Plain reading: three common ways to say "and" (min, product, bounded product) and their partner ways to say "or". The drastic pair is given in words. [Lee II Defs 1–2] (If `\dotplus` is a problem in KaTeX, use `\oplus`; it must be identical in both languages.)

$$
\mu_{\text{very }A}(u) = \mu_A(u)^2, \qquad \mu_{\text{more or less }A}(u) \approx \mu_A(u)^{1/2}
$$
Plain reading: "very" squares the grade, so middling grades fall fastest; "more or less" (in some contexts) takes the square root. [M342 Eq. 3.2; M411 Eq. 5.48]

$$
t(\neg(A \wedge \neg B)) = \max\{1 - t(A),\, t(B)\}, \qquad t(B \vee (\neg A \wedge \neg B)) = \max\{t(B),\, \min\{1 - t(A),\, 1 - t(B)\}\}
$$
Plain reading: two sentences that classical logic treats as the same get different fuzzy values when t(A) < t(B) < 0.5. [Elkan appendix p. 14]

Symbols: μ_A(u) membership grade of u in A; t(·) degree of truth; ∗ a t-norm, ∔ a t-conorm.

## Worked example (example.py → example.stdout.txt)

Synthetic, original, deterministic, no randomness. Shapes of "warm" (triangle 15–22–29 °C) and "hot" (trapezoid rising 25→32 °C, flat to 50) are the example's own choice, not from a source.

Numbers the prose should quote (all printed):
- Part 1: at 26 °C, warm = 0.429 (= 3/7), hot = 0.143 (= 1/7); very warm = 0.184; more or less warm = 0.655; not warm = 0.571; not very warm = 0.816. At 22 °C warm = 1.000; at 30 °C warm = 0.000, hot = 0.714.
- Part 2 (26 °C): AND — min 0.143, product 0.061, bounded product 0.000, drastic 0.000; OR — max 0.429, algebraic sum 0.510, bounded sum 0.571, drastic sum 1.000. Order min ≥ product ≥ bounded ≥ drastic, as Lee says (greatest/least t-norm).
- Part 3: excluded middle with max = 0.571 (not 1); with bounded sum = 1.000; contradiction with min = 0.429 (not 0); idempotence with min = 0.429 (holds), with bounded product = 0.000 (fails).
- Part 4: Elkan's pair with t(A) = 0.2, t(B) = 0.3: 0.800 vs 0.700.
- Part 5: reproduces Zadeh's M411 Example 3.8 (union 0.80/1.00/1.00/0.60; intersection 0.70/0/0/0.50; AB 0.56/…/0.30; A² 0.64/0/1.00/0.36; 0.4A 0.32/0/0.40/0.24; CON(B) 0.49/1.00/0/0.25; DIL(B) 0.84/1.00/0/0.71) and M342's very small / not very small (0.64 0.36 0.16 0.04; 0.36 0.64 0.84 0.96). Note: the program prints DIL(B) at element 6 as 0.71; Zadeh's memo prints 0.7 (√0.5 ≈ 0.707, rounded differently). Say so if quoting it.
- Part 6: same numbers 0.5 and 0.8 (Elkan's melon numbers): fuzzy min = 0.500; independent probability product = 0.400; over all joint distributions with those marginals P(A ∧ B) ranges 0.300 to 0.500 and P(A ∨ B) 0.800 to 1.000. Point: probability of a conjunction is not fixed by the marginals (Elkan p. 5–6; Dubois–Prade §2); the range bounds are computed by the program (Fréchet-type bounds max(0, p+q−1) to min(p, q)), not quoted from a source.
- Part 7: on {0, 1}, min/max/1 − x give the Boolean truth tables (link `propositional-logic`).

## Exercises (≥4, with full answers)

1. **Understanding.** Why is "warm AND not warm" = 0.429 at 26 °C not a contradiction in fuzzy logic? *Answer:* With min/max/1 − x the law of contradiction (A ∧ ¬A = 0) is not kept: min(0.429, 0.571) = 0.429. A grade of 0.429 says 26 °C is partly warm, so it is also partly not warm. Ruspini and Dubois–Prade say this is expected: no operations on [0, 1] keep all Boolean laws; min/max keep idempotence, bounded operators keep excluded middle and contradiction instead (claims 34–36).
2. **Hand calculation.** With M342's small = 1/1 + 0.8/2 + 0.6/3 + 0.4/4 + 0.2/5 and large = 0.2/1 + 0.4/2 + 0.6/3 + 0.8/4 + 1/5, compute "very small" at 3 and "small and very large" at 4. *Answer:* very small(3) = 0.6² = 0.36. very large(4) = 0.8² = 0.64; small(4) = 0.4; min(0.4, 0.64) = 0.4.
3. **Boundary/counterexample.** Take t(A) = 0.2, t(B) = 0.3. Show that ¬(A ∧ ¬B) and B ∨ (¬A ∧ ¬B) get different values under min/max/1 − x, and say what each side of the debate concluded. *Answer:* 1 − min(0.2, 0.7) = 0.8; max(0.3, min(0.8, 0.7)) = 0.7 (printed in Part 4). Elkan: if you also demand that classically equivalent sentences get equal values, only two truth values survive. Ruspini, Dubois–Prade: that demand imports classical laws such as excluded middle, which fuzzy logic rejects, so the result is expected and harmless. Present both.
4. **Transfer/method choice.** A sensor fusion system must combine "the melon is red inside" (0.5) and "green outside" (0.8) into "it is a watermelon". Should you use min? *Answer:* Elkan argues fixed operators ignore the relation between the pieces of evidence: they reinforce each other here, so min (0.5) understates. If the numbers are probabilities, the conjunction is anywhere from 0.3 to 0.5 depending on dependence (0.4 only if independent; Part 6). If they are degrees of a vague property, a t-norm is a modelling choice; product or min give different answers (Zadeh's hard vs soft and, claim 13). Choose based on what the numbers mean, and test.
5. (Optional) **Hand calculation.** Bounded product and bounded sum for x = 0.429, y = 0.143. *Answer:* max(0, 0.572 − 1) = 0; min(1, 0.572) = 0.572 (printed 0.571 because exact values are 3/7 and 1/7: 4/7 = 0.571).

## Chinese terminology

| English | 中文 |
|---|---|
| fuzzy set | 模糊集 |
| fuzzy logic | 模糊逻辑 |
| membership function | 隶属函数 |
| grade of membership | 隶属度 |
| universe of discourse | 论域 |
| support | 支撑集 |
| crossover point | 交叉点 |
| fuzzy singleton | 模糊单点 |
| complement / union / intersection | 补 / 并 / 交 |
| algebraic product / algebraic sum | 代数积 / 代数和 |
| bounded product / bounded sum | 有界积 / 有界和 |
| drastic product / drastic sum | 强积 / 强和（drastic） |
| triangular norm (t-norm) | 三角范数（t-范数） |
| triangular co-norm (t-conorm) | 三角余范数（t-余范数） |
| linguistic variable | 语言变量 |
| linguistic hedge | 语言算子（修饰词） |
| primary term | 原始词项 |
| term set | 词项集 |
| concentration / dilation | 集中 / 扩张 |
| very / more or less | 很 / 多少有些 |
| compatibility | 相容度 |
| degree of truth | 真值程度 |
| law of excluded middle | 排中律 |
| law of contradiction | 矛盾律 |
| idempotence | 幂等性 |
| truth-functional | 真值函数的 |
| possibility / necessity measure | 可能性测度 / 必然性测度 |
| possibilistic logic | 可能性逻辑 |
| subjective probability | 主观概率 |

## Outline of the six sections

1. **intuition** — Plain summary: an ordinary set says yes or no; a fuzzy set gives a grade between 0 and 1 (Zadeh 1965, per his 1980 note). Example: 26 °C is warm to grade 0.429 in the toy. "And" takes the smaller grade, "or" the larger, "not" flips it. On 0 and 1 this is ordinary logic (link `propositional-logic`). One sentence: fuzzy rules drive controllers, see `fuzzy-control`.
2. **theory** — Membership function, support, crossover, Zadeh notation (claims 5–8); complement/union/intersection display (9–10); product, CON, DIL and Example 3.8 (11–12); hard vs soft and, t-norms/t-conorms display (13–15); linguistic variables and hedges with "very" display (16–22); degree versus probability as attributed positions (23–28).
3. **implementation** — The example: shapes are invented; Parts 1–7 with the numbers above; disclose DIL(B) rounding difference.
4. **limitations** — Classical laws that fail (Part 3, claims 34–36); Elkan's theorem and argument (29–33) and the replies (34–37), framed as a contested exchange; the critics Zadeh himself listed (claim 4); hedge definitions are context-dependent (22); choice of operator matters (Part 2) and membership shapes are subjective (Zadeh calls compatibility subjective, claim 23).
5. **exercises** — the ones above.
6. **research** — possibilistic logic (claim 26, one sentence); Zadeh's later "computing with words" is NOT read: do not mention; fuzzy control `fuzzy-control`; other models of vagueness `rough-sets`; links `aleatoric-epistemic`, `mycin`, `bayesian-networks`; `neurosymbolic-ai` optional.

## Pitfalls for the writer

- Do not quote or paraphrase Zadeh's 1965 paper text: it was not read. Say "Zadeh introduced fuzzy sets in 1965" (claim 1) and attribute definitions to his 1972/1973 memos.
- Do not say fuzzy logic "is" or "is not" a kind of probability; give Zadeh's, Ruspini's and Dubois–Prade's positions and Zadeh's list of critics (subjective-probability objection) as attributed views.
- Elkan's theorem is correct as mathematics per both sides; the dispute is over the fourth postulate. Do not say "Elkan disproved fuzzy logic" or "Elkan was wrong".
- Elkan's literature-search finding is about deployed expert systems with fuzzy logic as the main formalism, up to 1993; do not generalise to today.
- "very = squaring" and "more or less = square root" are Zadeh's proposed approximations, not laws of language; he says more or less often acts as a fuzzifier instead.
- Ruspini's reply has a sharp tone; keep the content, not the tone. Do not mention that Elkan's paper won a best-paper award (only Ruspini states it; not needed).
- Lee's t-norm list is from a 1989 control survey; present the definitions only.
- The Part 6 probability bounds are the program's computation, not a quoted result.
- Toy membership shapes are invented; no claim about real temperatures.

## Checker corrections (independent Claude check, 2026-12-10)

Re-read against the sources themselves; these refine the claims above.

- Claim 31: Elkan's wording is that intuitive descriptions of fuzzy logics always reject at least one classical tautology, namely excluded middle (p. 3); not that every fuzzy logic rejects it. Ruspini's reply notes that Łukasiewicz's logic keeps excluded middle.
- Claim 32: the literature-search finding is narrower: no published report of an expert system that uses fuzzy logic as its primary formalism for uncertain reasoning and is clearly stated, in the online abstract, to be deployed and in routine use (p. 4). The melon example and the "fixed operators do not work" remark, which Elkan bases on his IBM team's experience, are on p. 5.
- Claim 33: Elkan hedges both points: it "appears" that the first four controller traits are vital while fuzzy logic is not essential (a "tentative conclusion"), and the opposite assumption "appears to be" a post hoc fallacy (pp. 2, 7, 10).
- Claims 35–36 and exercise 1: "no operations give [0, 1] a Boolean lattice structure" is Dubois and Prade's statement; Ruspini's related point is the Klir & Folger result and the min(2t, 1) = t example. Attribute separately.
- Claim 13: Zadeh's Comment 3.7 speaks of the arithmetic product as a "soft" and; M342 and M411 call AB the "product", not the "algebraic product" (Lee's term).
- Claim 23: Zadeh says the compatibility value is "merely a subjective indication"; he does not contrast it with objective frequencies.
- Claim 37: the index page says the proof is correct in the sense that the conclusion follows from the premises, and the disagreement concerns the relevance of the premises (the logical-equivalence axioms) to fuzzy logic.
- Example Part 4: the values t(A) = 0.2, t(B) = 0.3 were chosen to satisfy Elkan's condition t(A) < t(B) < 0.5; the article now says so.
- Exercise 2: "large" is also Zadeh's set (M342 p. 28, Eq. 4.7).
