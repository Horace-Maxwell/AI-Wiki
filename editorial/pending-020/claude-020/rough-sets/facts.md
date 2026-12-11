# rough-sets — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04.

## Scope

**This article answers:** what Pawlak's rough set theory is: an approximation space built from an indiscernibility (equivalence) relation; an information system and a decision table (condition and decision attributes); the indiscernibility relation I(B) and its classes (elementary sets); the lower and upper approximation of a set, the boundary region, crisp versus rough sets; the accuracy of approximation; the positive region and the degree of dependency γ; reducts and the core; the rough membership function; how the authors themselves contrast rough sets with fuzzy sets; and the stated computational limits (reduct and rule problems are NP-hard, handled by heuristics).

**Neighbouring topics (catalogue IDs):**
- Published, link these:
  - `decision-trees` (another way to turn a decision table into IF–THEN rules; one sentence, no comparison claims beyond that).
  - `propositional-logic` (decision rules are propositional formulas over descriptors a = v; Pawlak & Skowron §3.3).
  - `interpretable-models` (rules from lower approximations are readable models; one sentence).
  - `expert-systems-boom` and `mycin` (the 1982 paper's examples are about patients, symptoms and experts; rough sets were proposed as a tool for knowledge acquisition — CACM 1995 lists expert systems among target areas).
  - `inductive-logic-programming` (another symbolic learning approach; optional, research section).
  - `bayes-theorem` (optional: rough membership is read by some researchers as a conditional probability; Pawlak & Skowron p. 13).
- Batch-020 siblings, write as inline code only (not yet published): `fuzzy-logic` (owns fuzzy sets, membership functions, t-norms — here only the authors' contrast, see claims 22–25), `fuzzy-control` (name only, optional), `neurosymbolic-ai` (name only, optional in research section).
- Do not duplicate: feature selection in general is not a catalogue article; reducts may be described as "a kind of attribute (feature) reduction" in Pawlak & Skowron's sense only.

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Rough sets"
- zh title: "粗糙集"
- en description: "Pawlak's rough sets: when the attributes we record cannot tell some objects apart, a concept is described by a lower and an upper approximation, with dependency, reducts and core computed from a decision table."
- zh description: "Pawlak 的粗糙集：当记录下的属性无法区分某些对象时，用下近似和上近似描述一个概念，并从决策表计算属性依赖度、约简和核。"

## Sources (all read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `pawlak-rough-sets-1982-scoped-020` | Zdzisław Pawlak, "Rough Sets", *International Journal of Computer and Information Sciences* 11(5):341–356, 1982 (received June 1981, revised September 1982, as printed). Scanned journal copy hosted on the University of Granada KEEL dataset site; read as OCR text, formulas checked against the text only. | https://sci2s.ugr.es/keel/dataset/includes/catImbFiles/1982%20-%20Pawlak.pdf |
| `pawlak-skowron-rudiments-2007-scoped-020` | Zdzisław Pawlak and Andrzej Skowron, "Rudiments of rough sets", *Information Sciences* 177(1):3–27, 2007, DOI 10.1016/j.ins.2006.06.003 (as printed on p. 3). Journal PDF hosted by the Warsaw University of Technology digital library. Cited by printed journal page. | https://bcpw.bg.pw.edu.pl/Content/1968/download |
| `pawlak-grzymala-slowinski-ziarko-cacm-1995-scoped-020` | Zdzisław Pawlak, Jerzy Grzymala-Busse, Roman Slowinski, Wojciech Ziarko, "Rough Sets", *Communications of the ACM* 38(11):88–95, November 1995 (issue and pages from the printed page footers; the first page's running head misprints "June 1995/Vol. 38, No. 6" in this copy — use November 1995, 38(11)). Copy hosted on a York University course archive. | https://wiki.eecs.yorku.ca/course_archive/2011-12/F/4403/_media/p88-pawlak.pdf |

Not read: Pawlak's 1991 book *Rough Sets: Theoretical Aspects of Reasoning about Data*; Ziarko's variable precision model (only mentioned by Pawlak & Skowron p. 10); Pawlak 2002 JTIT paper (downloaded but not used); Pawlak & Skowron's companion papers "Rough sets: some extensions" and "Rough sets and Boolean reasoning" (2007). Do not cite them.

## Key claims

### Origin and aim

1. Pawlak's 1982 paper studies approximate operations on sets, approximate equality and approximate inclusion; its abstract presents the approach as one that "may be considered as an alternative to fuzzy sets theory and tolerance theory" (quote, 12 words). [pawlak-1982 abstract, p. 341]
2. Pawlak (1982) says the aim is mathematical foundations for artificial intelligence (inductive reasoning, automatic classification, pattern recognition, learning algorithms), not a new set theory; he says some ideas are shared with fuzzy set theory, tolerance theory and nonstandard analysis, and that the ideas were inspired by Michalski's work on automatic classification. [pawlak-1982 §1, pp. 341–342]
3. Pawlak & Skowron (2007) date the basic notions to the early 1980s, call the theory "a new mathematical approach to vagueness", and say it is embedded in classical set theory rather than an alternative to it. The CACM 1995 overview likewise says it was introduced in the early 1980s. [rudiments p. 4 §1, p. 6 §3.1; cacm-1995 p. 88]
4. The 2007 paper (written after Pawlak's death on 7 April 2006, as its footnote states) commemorates his work. [rudiments p. 3 footnote]

### Approximation space and indiscernibility

5. In 1982 an approximation space is a pair A = (U, R) of a universe U and an equivalence relation R ⊆ U × U called the indiscernibility relation; its equivalence classes are elementary sets (atoms); finite unions of elementary sets are composed sets, which form a Boolean algebra. [pawlak-1982 §1 p. 341; §2.1 p. 342]
6. Pawlak & Skowron define an information system as a pair (U, A) of non-empty finite sets: objects U and attributes A, each attribute a function a: U → V_a; it is a data table with objects as rows and attributes as columns. (Their footnote: statistics and machine learning call such a table a sample.) [rudiments p. 7 §3.2]
7. For any B ⊆ A, the indiscernibility relation I(B) holds between x and y iff a(x) = a(y) for every a in B; it is an equivalence relation, its classes are B-elementary sets (granules), written B(x) for the class containing x, and unions of them are B-definable sets. [rudiments pp. 7–8 §3.2, Eq. 1]
8. The 1982 paper builds the same relation from an information system (objects with equal information vectors are related) and says that, in general, an arbitrary subset of objects cannot be defined by the attributes; only describable sets (unions of classes) can. [pawlak-1982 §2.5 Example 3, pp. 347–348]
9. Pawlak & Skowron tie indiscernibility to Leibniz's identity of indiscernibles, but relative to a given set of attributes, and describe knowledge as granular: some objects "appear as the same" given the data. [rudiments p. 6 §3.1]

### Lower and upper approximation, boundary

10. 2007 definitions: the B-lower approximation of X ⊆ U is the set of x whose class B(x) is contained in X; the B-upper approximation is the set of x whose class meets X; the B-boundary region is upper minus lower. [rudiments p. 8, Eqs. 2–4]
11. Reading, per Pawlak & Skowron: lower = objects that are certainly X given B; upper = objects that are possibly X; boundary = objects that can be classified neither as X nor as not-X using B. [rudiments p. 8, bullet list]
12. The 1982 paper defines the same pair as the greatest composed set inside X and the least composed set containing X, calls the difference the boundary, interprets them as interior and closure in a topology, and as counterparts of necessity and possibility in modal logic. [pawlak-1982 §2.1 pp. 342–343; §2.2 pp. 343–344]
13. A set is crisp (exact) with respect to B if its boundary region is empty, and rough otherwise. Pawlak & Skowron say rough set theory expresses vagueness "not by means of membership" but by a boundary region, following Frege's idea of a concept with a boundary. [rudiments p. 6 §3.1; p. 9]
14. Properties listed in both papers include lower ⊆ X ⊆ upper; lower(X ∩ Y) = lower(X) ∩ lower(Y); upper(X ∪ Y) = upper(X) ∪ upper(Y); but lower(X ∪ Y) ⊇ lower(X) ∪ lower(Y) and upper(X ∩ Y) ⊆ upper(X) ∩ upper(Y), and Pawlak & Skowron note these inclusions cannot in general be replaced by equalities. [rudiments p. 8, list (5); pawlak-1982 §2.3 p. 344, Eqs. 1–13]
15. Pawlak & Skowron add that the definition of a rough set "refers to data" and is subjective, unlike the classical definition of a set. [rudiments p. 9]
16. CACM 1995 worked example (Table 3, eight patients, attributes Headache and Temperature, decision Flu): two pairs of patients have identical attributes but different decisions, so the table is inconsistent; for the flu concept {e2, e3, e6, e7} the lower approximation is {e2, e3} and the upper is {e2, e3, e5, e6, e7, e8}; rules from the lower approximation are "certain", rules from the upper approximation "possible". [cacm-1995 pp. 90–91, Table 3 and Fig. 1] (Note: the next sentence of that page repeats the same concept where the other concept was apparently meant; do not quote that sentence.)

### Accuracy

17. 2007: accuracy of approximation α_B(X) = card(lower)/card(upper), between 0 and 1; α_B(X) = 1 means X is crisp with respect to B. Other measures exist (1 − α, entropy-based, Ziarko's variable precision model), and which to choose "depends on a particular data set". [rudiments p. 9 Eq. 7, p. 10]
18. 1982: the accuracy is defined with the number of atoms (elementary sets) in the lower approximation over the number of atoms in the upper approximation, not the number of objects. Example 1 there: a partition of the non-negative reals into unit intervals gives accuracy n/(n + 1) for an interval (0, r) with n < r ≤ n + 1 (as reconstructed from the OCR; the printed inequality is partly illegible in the scan — keep the example out of the article unless needed). [pawlak-1982 §2.4 pp. 345–346; §2.5 Example 1 p. 346]
    *Writer note:* the toy prints both forms (5/7 vs 3/4); say the 1982 paper counts classes and the 2007 survey counts objects.

### Decision tables, dependency, reducts, core

19. A decision system is (U, C, D): the attributes are split into condition attributes C and decision attributes D; each object induces a decision rule "IF conditions THEN decision"; the table is consistent (deterministic) if indiscernible objects never have different decisions, otherwise inconsistent. [rudiments pp. 10–11 §3.3, Eqs. 8–9]
20. Dependency: D depends on C to degree k = γ(C, D) = card(POS_C(D))/card(U), where the positive region POS_C(D) is the union of the C-lower approximations of all decision classes; k = 1 means total dependency (a functional dependency, as in relational databases), k < 1 partial. The authors call this "only one of possible measures". [rudiments p. 11 §3.4, Eqs. 10–11]
21. A D-reduct of C is a minimal subset C′ ⊆ C with γ(C′, D) = γ(C, D); the D-core is the intersection of all D-reducts; the authors say no core attribute can be removed without affecting classification power, and that the core can be empty. Other kinds of reducts exist (preserving the generalized decision, distances, entropy). [rudiments pp. 11–12 §3.5, Eq. 12]
22. CACM 1995 uses an indiscernibility-preserving notion: a set of attributes is a reduct of another if it is minimal and both define the same indiscernibility relation; in their Table 1, Muscle_pain is redundant and {Headache, Temperature} is a reduct. [cacm-1995 p. 89] (So "reduct" has more than one definition in the sources; the article and example use the 2007 γ-preserving one.)
23. Reducts are used to build data models and are linked to the minimum description length principle (model size versus quality). [rudiments p. 12 §3.5; p. 10 end of §3.2]

### Computation and limits

24. Pawlak & Skowron say most problems of generating reducts, decision rules and related objects are NP-complete or NP-hard, and that efficient heuristics based on discernibility matrices and Boolean reasoning (prime implicants) return suboptimal solutions; they describe the experimental results of these heuristics as "very promising" (authors' own assessment). [rudiments pp. 12–13 §3.6]
25. They also say rule generation, reduct computation and discretisation of continuous variables are important issues "not discussed here", i.e. a plain rough set analysis needs discrete attribute values. [rudiments p. 17 §6]
26. Pawlak (1982 §6.2) argues that if the expert's set Y is not a composed set, a "student" can learn only an approximate description (symptoms of the lower and upper approximations), and that an expert's undecided cases do not affect learning only if they are bottom-equal to the empty set. [pawlak-1982 §6.1–6.2 pp. 353–354]

### Rough membership and the contrast with fuzzy sets (authors' positions)

27. Rough membership: μ_X^B(x) is the degree to which the class B(x) is included in X; it equals 1 exactly on the lower approximation, 0 outside the upper approximation and is strictly between 0 and 1 on the boundary; for unions it is only bounded below by the max, and for intersections only bounded above by the min. [rudiments p. 13 §3.7, Eq. 13 and properties 1–6]
    *Writer note (important):* in this copy, Eq. 13's denominator is printed as card(X), but with that denominator property (1) fails (e.g. a singleton class inside a 6-object X would get 1/6, not 1). The text's own reading ("the degree to which the elementary granule B(x) is included in the set X") and properties (1)–(3) require card(B(x)). Use card(B(x)) in the display and do not claim the printed equation says so; one short clause such as "consistent with the properties the authors list" is enough. The example computes it with card(B(x)).
28. Pawlak & Skowron: because of properties (5)–(6), rough membership of a union or intersection cannot in general be computed from the members' degrees, as it is in fuzzy set theory; rough membership depends on available knowledge (the attributes B) and has a "probabilistic flavor"; several researchers read it as the conditional probability that x is in X given B, and it equals the data-mining confidence coefficient. [rudiments p. 13 §3.7]
29. Pawlak & Skowron: rough sets distinguish vagueness (a property of sets, described by approximations) from uncertainty (a property of elements, expressed by rough membership); fuzzy sets address gradualness of knowledge, rough sets its granularity — attributing to Dubois and Prade the image-processing illustration that fuzzy sets are about grey levels and rough sets about pixel size. [rudiments pp. 13–14]
30. Position over time: the 1982 abstract calls the approach an alternative to fuzzy set theory (claim 1); CACM 1995 says rough set theory "does not compete with fuzzy set theory ... but rather complements it"; Pawlak & Skowron (2007) call the two "not competing but ... rather complementary" and mention rough–fuzzy hybrids. Present this as the authors' own framing, not as a settled verdict. [pawlak-1982 abstract; cacm-1995 p. 88; rudiments p. 14]
31. Both CACM 1995 and Pawlak & Skowron claim the main advantage of rough set data analysis is that it needs no extra information about data such as probability distributions, basic probability assignments or grades of membership. Attribute as the authors' claim. [cacm-1995 p. 88; rudiments p. 7]
32. Pawlak & Skowron list application areas (medicine, bioinformatics, signal and image processing, decision analysis, and more) by citation only; this article should not make application or performance claims. [rudiments pp. 16–17 §5]

## Equations

Use identical displays in en and zh.

Indiscernibility relation:

$$
x \, I(B) \, y \iff a(x) = a(y) \ \text{for every } a \in B
$$

Plain reading: two objects are indiscernible under B when every attribute in B gives them the same value.

Lower approximation, upper approximation, boundary:

$$
\underline{B}(X) = \{x \in U : B(x) \subseteq X\}, \qquad \overline{B}(X) = \{x \in U : B(x) \cap X \neq \varnothing\}, \qquad BN_B(X) = \overline{B}(X) \setminus \underline{B}(X)
$$

Plain reading: an object is surely in X when its whole class lies in X, possibly in X when its class touches X, and undecidable when its class is split. (Pawlak & Skowron write B_*(X) and B^*(X); underline/overline is a notation choice — the writer may mention the paper's notation once.)

Accuracy of approximation:

$$
\alpha_B(X) = \frac{|\underline{B}(X)|}{|\overline{B}(X)|}
$$

Plain reading: the share of the "possibly X" objects that are also "surely X"; 1 means no boundary.

Positive region and degree of dependency:

$$
POS_C(D) = \bigcup_{X \in U/D} \underline{C}(X), \qquad \gamma(C, D) = \frac{|POS_C(D)|}{|U|}
$$

Plain reading: γ is the fraction of objects whose decision is fixed by their condition-attribute values alone.

Reduct (Pawlak & Skowron Eq. 12):

$$
C' \subseteq C \ \text{is a } D\text{-reduct} \iff \gamma(C', D) = \gamma(C, D) \ \text{and no proper subset of } C' \text{ has this property}
$$

Plain reading: a reduct keeps exactly as much decision power as all attributes, with nothing left to drop.

Rough membership (form consistent with the authors' properties; see claim 27 note):

$$
\mu_X^B(x) = \frac{|B(x) \cap X|}{|B(x)|}
$$

Plain reading: what fraction of the objects that look like x belong to X.

## Worked example (example.py → example.stdout.txt)

Synthetic and original, standard library only (fractions, itertools), deterministic, runs in well under a second. A 12-row decision table of invented machine-inspection records: condition attributes Vibration (low/high), Temp (normal/hot), Noise (quiet/loud), Age (new/old); decision Fault (yes/no).

**Must disclose in the article:** the 12 rows were chosen (by a seeded random search the author ran on the side, not part of example.py) so that the table has one conflicting pair, two reducts of different sizes and a one-attribute core. It is a teaching table, not data.

Printed numbers to quote:
- Part 1: 9 indiscernibility classes under all four attributes; three classes have two members: {u3, u12} (high/hot/quiet/new), {u5, u9}, {u6, u7}. u3 and u12 look identical but u3 is Fault = no and u12 is Fault = yes (the conflict).
- Part 2 (X = Fault yes = {u1, u5, u6, u7, u9, u12}): lower = {u1, u5, u6, u7, u9} (5 objects); upper = {u1, u3, u5, u6, u7, u9, u12} (7 objects); boundary = {u3, u12} (2 objects); outside = {u2, u4, u8, u10, u11} (5 objects). Accuracy |lower|/|upper| = 5/7 = 0.714; counted in classes (1982 form) = 3/4 = 0.750. Rough membership: u1 → 1, u3 → 1/2, u12 → 1/2, u4 → 0. For Fault = no: lower = {u2, u4, u8, u10, u11}, upper = {u2, u3, u4, u8, u10, u11, u12}.
- Part 3 (γ for all 15 non-empty subsets; letters V, T, N, A): V 5/12 = 0.417; T 0; N 0; A 0; V+T 3/4 = 0.750; V+N 5/6 = 0.833; V+A 2/3 = 0.667; T+N 1/12 = 0.083; T+A 0; N+A 1/12 = 0.083; V+T+N 5/6; V+T+A 5/6; V+N+A 5/6; T+N+A 1/3 = 0.333; V+T+N+A 5/6 = 0.833. POS_C = {u1, u2, u4, u5, u6, u7, u8, u9, u10, u11} (10 of 12; only the conflicting pair is outside).
- Part 4: reducts {Vibration, Noise} and {Vibration, Temp, Age}; core {Vibration}; dropping Vibration lowers γ to 1/3 (0.333), dropping any one of the other three keeps 5/6; 15 subsets checked.

Readings:
- γ = 5/6 < 1 because of the one indiscernible conflicting pair; no choice of these attributes can fix it (only new information can).
- Two reducts of different sizes show that a reduct is minimal (nothing can be removed) but not necessarily minimum (smallest).
- Vibration is in every reduct, so it is the core; this matches the "drop one attribute" check.
- Brute force over 2^4 − 1 = 15 subsets is fine here; with m attributes it is 2^m − 1 subsets, which is why the sources point to NP-hardness and heuristics (claim 24). The example does not measure runtime.
- The 1982 and 2007 accuracy definitions give different numbers (0.750 vs 0.714) on the same table because class sizes differ.

## Exercises (≥4, with full answers)

1. **Understanding.** Why can no algorithm, however clever, put u3 and u12 into the lower approximation of either decision class using these four attributes?
   *Answer:* u3 and u12 have identical values on all four condition attributes, so they are in the same class of I(C). That class contains one Fault = yes and one Fault = no object, so it is contained in neither decision class; both objects fall in the boundary of each class. Only a new attribute that tells them apart (or a different model of the data) could change this. The lower approximation is defined by the data, not by the learning method.

2. **Hand calculation.** Using only B = {Vibration, Temp}, compute the classes, the lower and upper approximation of Fault = yes, its accuracy, and γ(B, Fault). Check against the printout.
   *Answer:* Classes: high/hot {u1, u3, u12} (yes, no, yes), high/normal {u5, u6, u7, u9} (all yes), low/normal {u2, u4} (both no), low/hot {u8, u10, u11} (all no). Lower(yes) = {u5, u6, u7, u9} (4 objects); upper(yes) = {u1, u3, u5, u6, u7, u9, u12} (7); accuracy 4/7 ≈ 0.571. Lower(no) = {u2, u4, u8, u10, u11} (5). POS = 4 + 5 = 9 objects, γ = 9/12 = 3/4 = 0.750, which matches the "V+T" line.

3. **Boundary / counterexample.** Show with B = {Vibration, Temp} that rough membership is not computed like fuzzy max/min. Let X = {Fault = yes} and Y = {Fault = no}.
   *Answer:* u3's class is {u1, u3, u12}: μ_X(u3) = 2/3 and μ_Y(u3) = 1/3. X ∪ Y = U, so μ_{X∪Y}(u3) = 1, but max(2/3, 1/3) = 2/3. X ∩ Y = ∅, so μ_{X∩Y}(u3) = 0, but min(2/3, 1/3) = 1/3. The union degree is strictly above the max and the intersection degree strictly below the min, as Pawlak & Skowron's properties (5)–(6) allow; the degrees of X and Y alone do not determine them.

4. **Boundary / definitions.** A student says: "{Vibration, Noise} is the reduct because it is the smallest; {Vibration, Temp, Age} is not a reduct because it has three attributes." Is that right?
   *Answer:* No. A reduct is a minimal subset with the same γ: no attribute can be removed without lowering γ. Check {V, T, A}: γ = 5/6; dropping T gives V+A = 2/3, dropping A gives V+T = 3/4, dropping V gives T+A = 0, all lower. So it is minimal and therefore a reduct, even though it is larger than {V, N}. The core is what all reducts share: {Vibration}.

5. **Transfer / method choice.** You have a table of 30 numeric sensor readings and a fault label, 500 rows, and you want a short, readable rule set. What does rough set analysis need first, and what would you not do?
   *Answer:* Classical rough sets work with discrete values, so continuous readings need discretisation first (the 2007 survey names this an important issue it does not cover). Brute force over 2^30 − 1 ≈ 1.07 × 10^9 attribute subsets is not practical; the sources say reduct and rule problems are NP-complete or NP-hard and point to heuristics (discernibility and Boolean reasoning). Then check γ: if γ < 1, some identical-looking rows disagree, and certain rules can cover only the lower approximations. A decision tree (`decision-trees`) is another route to readable rules; compare both on held-out rows rather than assuming one is better.

## Chinese terminology

| English | 中文 |
|---|---|
| rough set | 粗糙集 |
| rough set theory | 粗糙集理论 |
| approximation space | 近似空间 |
| universe | 论域 |
| information system | 信息系统 |
| decision table / decision system | 决策表 / 决策系统 |
| attribute | 属性 |
| condition attribute / decision attribute | 条件属性 / 决策属性 |
| indiscernibility relation | 不可分辨关系 |
| equivalence relation / equivalence class | 等价关系 / 等价类 |
| elementary set (atom, granule) | 基本集（原子、信息粒） |
| definable (composed) set | 可定义集（组合集） |
| lower approximation / upper approximation | 下近似 / 上近似 |
| boundary region | 边界域 |
| crisp (exact) set | 精确集（清晰集） |
| accuracy of approximation | 近似精度 |
| positive region | 正域 |
| degree of dependency | 依赖度 |
| reduct | 约简 |
| core | 核 |
| rough membership function | 粗糙隶属函数 |
| consistent / inconsistent table | 一致的 / 不一致的决策表 |
| certain rule / possible rule | 确定规则 / 可能规则 |
| discernibility matrix | 可分辨矩阵 |
| Boolean reasoning | 布尔推理 |
| prime implicant | 本原蕴涵项 |
| discretisation | 离散化 |
| vagueness / uncertainty | 含糊性 / 不确定性 |
| granularity / gradualness | 粒度 / 渐变性 |
| fuzzy set / membership | 模糊集 / 隶属度 |
| minimum description length | 最小描述长度 |

## Outline of the six sections

1. **intuition** — Plain summary: when the attributes you record cannot tell two objects apart, you cannot always say whether a concept contains them; rough sets keep two crisp sets instead, "surely in" and "possibly in". Start from the toy: u3 and u12 look identical but one is a fault. Then lower/upper/boundary in words (claims 10–11, 13). Mention Pawlak 1982 as the origin (claims 1–3).
2. **theory** — information system and decision table (6, 19); I(B) and classes (5, 7–9); approximations and properties (10, 12, 14); accuracy in both forms (17–18); positive region and γ (20); reducts and core (21–23, noting CACM's different definition); rough membership (27–28) with the denominator note handled as in claim 27; the authors' fuzzy contrast (29–31) as attributed positions. Display equations as above, each followed by its plain reading.
3. **implementation** — the code and output; walk through Parts 1–4 with the quoted numbers; disclose that the table was chosen by a side search for its properties; note 15 subsets by brute force and 2^m growth.
4. **limitations** — discrete values needed (25); NP-hardness of reducts/rules and reliance on heuristics (24); the result depends entirely on which attributes were recorded ("refers to data", 15) — a conflicting pair cannot be resolved by analysis alone; several non-equivalent definitions (accuracy 1982 vs 2007, reduct via γ vs via indiscernibility, other measures 17, 21–22); no noise model in the classical form — one mislabelled row can move objects into the boundary (this is a reading of the definitions, say "in the classical definitions above"; variable precision model only named, claim 17); no application or performance claims.
5. **exercises** — the five above.
6. **research** — extensions named by Pawlak & Skowron (variable precision model, other reduct types, rough mereology, rough–fuzzy hybrids, Boolean reasoning) only as names; links: `decision-trees`, `propositional-logic`, `interpretable-models`, `inductive-logic-programming`, `expert-systems-boom`/`mycin`; inline code `fuzzy-logic`, optional `neurosymbolic-ai`.

## Pitfalls for the writer

- Do not say rough sets "outperform" or "are better than" fuzzy sets, decision trees or statistics; the sources make no such measured claim. "Needs no extra information" (claim 31) is the authors' claim.
- Do not put the printed Eq. 13 (card(X) denominator) in the article; see claim 27 note.
- The 1982 paper does not define reducts, cores, dependency or decision tables; those come from the 2007 survey (and CACM 1995). Do not attribute them to 1982.
- The 1982 accuracy counts classes, the 2007 one counts objects; do not merge them.
- "Reduct" has more than one definition in the sources (claims 21–22).
- The 1982 abstract says "alternative to fuzzy sets theory"; later papers say "complementary". Present both, dated and attributed.
- Do not describe the toy table as real data; it is synthetic and selected for its properties (disclose).
- NP-hardness is stated generally ("most of the problems ... NP-complete or NP-hard"); do not attach it to a specific reduct variant beyond what claim 24 says.
- No dates after 2026-09-04; no claims about current software packages.

## Checker corrections (independent check, 2026-12-10)

- Claim 25: the 2007 survey (p. 17 §6) lists discretisation of continuous variables as an important issue "not discussed here"; it does not state that rough set analysis requires discrete values, and p. 7 says attribute values can also be numerical. The article now says indiscernibility needs exactly equal values and that the survey leaves discretisation out, not that discrete values are required by the sources.
- Claim 17: Pawlak & Skowron (p. 10) only name Ziarko's variable precision model as another approach to accuracy of approximation; they do not say it was introduced to handle noise or mislabelled rows.
- Claim 2: the 1982 paper itself says rough sets were "introduced in Ref. 7" and investigated in other references, so it should not be called the first or foundational paper; the 2007 survey says "proposed by Pawlak in 1982".
- Claim 21: the 2007 survey says no core attribute can be removed "without affecting" classification power (not "reducing").
