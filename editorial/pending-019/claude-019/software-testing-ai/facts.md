# software-testing-ai — fact sheet (batch 019)

## Scope

**This article answers:** how search, machine learning and language models are used to test ordinary software: generating test inputs and whole unit tests (search-based generation as in EvoSuite; LLM-based generation as in TestPilot), learning-guided fuzzing in outline (defensive framing only), measuring test-suite quality with mutation testing and the mutation score, flaky-test detection (reruns versus static vocabulary classifiers) and history-based test prioritization in continuous integration, and the oracle problem that sits under all of these (generated inputs are cheap; knowing the right output is not).

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-testing` (testing ML systems themselves: behavioural tests, metamorphic tests, flaky training tests — this article is the reverse direction, ML for testing software), `testing-numerical-code`, `stress-testing`, `coding-agents`, `program-synthesis`, `hill-climbing`, `local-search`, `reinforcement-learning`, `random-forests`, `benchmark-contamination` (memorization worry in LLM test generation), `ml-ci-cd`, `data-leakage`.
- Batch-019 siblings, inline code only: `code-generation` (LLMs writing code; here only tests), `cybersecurity-ai` (security uses of ML; fuzzing for vulnerability hunting belongs there).
- Unpublished catalogue topics, inline code: `genetic-algorithms`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `schafer-testpilot-2023-scoped-019` (new) | M. Schäfer, S. Nadi, A. Eghbali, F. Tip, "An Empirical Evaluation of Using Large Language Models for Automated Unit Test Generation", arXiv:2302.06527v4 (11 Dec 2023), 21 pp., pdftotext. Read: abstract, §1 introduction, §2 approach (Fig. 1 prompt/test structure, §2.1 architecture: API explorer, documentation miner, prompt generator, validator, refiner), §3.1 research questions RQ1–RQ5, §4.1 RQ1 (coverage), §4.2 RQ2 (vs Nessie), §4.3 RQ3 (non-trivial assertions), RQ4 opening, RQ6 memorization opening, threats to validity, conclusions. Not read: §2 prompt-refiner details beyond the overview, §4.4–4.7 tables in detail, related work body. The copy does not state the journal venue; I do not claim one. |
| `fraser-arcuri-evosuite-2011-scoped-019` (new) | G. Fraser, A. Arcuri, "EvoSuite: Automatic Test Suite Generation for Object-Oriented Software", ESEC/FSE'11 tool paper, 4 pp., evosuite.org copy. Read in full. |
| `jia-harman-mutation-survey-2011-scoped-019` (new) | Y. Jia, M. Harman, "An Analysis and Survey of the Development of Mutation Testing", IEEE TSE accepted manuscript (DOI 10.1109/TSE.2010.62), UCL CREST copy, 31 pp. Read: abstract, §I, §II A–C (competent programmer hypothesis, coupling effect, process, equivalent mutants, mutation score, problems), §III opening and §III-A 1–3 (mutant sampling, clustering, selective mutation), §IX (unresolved problems, barriers), §X conclusion. Not read: §III-B onwards (execution cost reduction), §IV–VIII. |
| `barr-oracle-survey-2015-scoped-019` (new) | E. T. Barr, M. Harman, P. McMinn, M. Shahbaz, S. Yoo, "The Oracle Problem in Software Testing: A Survey", IEEE TSE 41(5), May 2015, CC BY 3.0, UCL Discovery copy. Read: abstract, §1, §2 opening and Defs 2.1–2.5 (test oracle, probabilistic oracle), §5 opening (derived oracles), §5.1 opening, §5.2 metamorphic relations, §5.3 regression test suites, §6 implicit oracles incl. fuzzing paragraph, §7 human oracle problem opening, §8 conclusion. Not read: §3 history, §4 specified oracles, §5.4–5.5, most of §7. |
| `pinto-flaky-vocabulary-2020-scoped-019` (new) | G. Pinto, B. Miranda, S. Dissanayake, M. d'Amorim, C. Treude, A. Bertolino, "What is the Vocabulary of Flaky Tests?", MSR 2020, author copy at cin.ufpe.br. Read: abstract, §1–§5 (approach, data set, RQ1–RQ4 incl. Tables 2–5), §6.1 threats, §6.2 opening (efficiency). Not read: rest of §6.2 (feature selection onwards), §7 conclusion. |
| `she-neuzz-2019-scoped-019` (new) | D. She, K. Pei, D. Epstein, J. Yang, B. Ray, S. Jana, "NEUZZ: Efficient Fuzzing with Neural Program Smoothing", arXiv:1807.05620v4 (12 Jul 2019). Read: abstract, §I introduction, §II optimization basics (fuzzing as unconstrained optimization, neural program smoothing, gradient-guided optimization, incremental learning). Not read: §III–§VIII (design details, evaluation tables, bug descriptions). Used only for the outline of learning-guided fuzzing. |
| `spieker-retecs-2017-scoped-019` (new) | H. Spieker, A. Gotlieb, D. Marijan, M. Mossige, "Reinforcement Learning for Automatic Test Case Prioritization and Selection in Continuous Integration", ISSTA'17, arXiv:1811.04122v1. Read: abstract, §1, §2.1 opening, §3.1 opening and reward functions (Defs 3.1–3.2), §4 RQs and §4.1 NAPFD definition, §4.4 threats, §6 conclusion. Not read: §3.2–3.3, §4.2–4.3 results, §5 related work. |

Notes consulted: none from the user's Obsidian vault.

Not read (not cited): EvoSuite journal papers (whole-suite generation, TSE 2013); Luo et al. 2014 flaky-test study (only as cited inside Pinto); DeFlaker; AFL documentation; the Camara et al. replication of Pinto (search result only).

## Key claims

1. Unit tests check individual functions; writing them by hand is laborious, and research on automated generation includes fuzzing, feedback-directed random testing, dynamic symbolic execution and search-based/evolutionary techniques. [schafer §1]
2. Classical generated tests are often less readable than hand-written ones and often lack assertions, have only generic ones, or too many spurious ones. [schafer §1]
3. EvoSuite generates JUnit test suites with assertions for Java classes; it evolves whole test suites towards an entire coverage criterion rather than one goal at a time, because goals differ in difficulty, some are infeasible, and order matters. [evosuite abstract, §1, §2]
4. In EvoSuite a candidate solution is a test suite (a variable number of test cases, each a sequence of method calls); crossover swaps test cases, mutation adds/deletes/changes statements; fitness for branch coverage sums normalized branch distances; branch distance estimates how far a condition is from flipping, e.g. x == 42 with x = 10 has distance |42 − 10| = 32. [evosuite §2]
5. EvoSuite uses mutation testing to pick a small set of assertions that kills the most seeded defects; too many assertions overspecify tests and cause false alarms. [evosuite §3]
6. EvoSuite calls the test oracle problem one of the main problems of white-box test generation; generated assertions capture current behaviour, so they protect against regressions rather than prove correctness. [evosuite §1, §3]
7. TestPilot (Schäfer et al.) prompts an off-the-shelf LLM with the function's signature, doc comment, usage examples mined from documentation and its source code, with no fine-tuning; failing tests are re-prompted with the error message. [schafer abstract, §1, §2]
8. On 25 npm packages (1,684 API functions) with gpt3.5-turbo, TestPilot's passing tests reached median statement coverage 70.2% and branch coverage 52.8%, versus 51.3% and 25.6% for the feedback-directed generator Nessie; coverage is measured on passing tests only, while Nessie reports all generated tests. [schafer abstract, §4.2]
9. A median 48.0% of generated tests passed (range 9.9%–80.0% by package). [schafer §4.1]
10. A median 61.4% of generated tests contained a non-trivial assertion (one depending on the package under test); the authors call this a low bar and a lower bound. [schafer §1, §4.3, threats]
11. The most common failure cause was exceeding the 2-second timeout; the adaptive re-prompting fixed 15.6% of failing tests on average. [schafer §1]
12. 92.8% of generated tests had ≤ 50% similarity (normalized edit distance) to existing tests, none exact copies; GitLab-hosted packages assumed absent from training data still got 51.4%–78.3% coverage. Results rest on 25 JavaScript packages and may not generalize. [schafer abstract, §4.1, threats]
13. With StarCoder median statement coverage was 54.0%, with code-cushman-002 68.2%. [schafer abstract]
14. The authors expected LLMs to produce typical usage tests rather than unusual edge cases, since those are rare in training data — more suited to regression tests than bug finding. [schafer §1]
15. Mutation testing seeds small syntactic faults (mutants) into a program; a mutant is killed if some test's result differs from the original; the mutation score is killed mutants over non-equivalent mutants. [jia §I, §II-B]
16. Mutation testing rests on the competent programmer hypothesis and the coupling effect (DeMillo et al. 1978); empirical studies found tests killing first-order mutants also killed over 99% of second- and third-order mutants in small programs. [jia §II-A]
17. History: traced to a 1971 student paper by Lipton; the field's birth is identified with late-1970s papers by DeMillo et al. and Hamlet. [jia §I]
18. Equivalent mutants are syntactically different but behave identically; detecting them all is undecidable; they and computational cost are the main barriers. [jia §II-B, §II-C, §IX]
19. Cost reductions include mutant sampling (random 10% of mutants reported only 16% less effective in mutation score in Wong and Mathur's study) and selective mutation (omitting operators). [jia §III-A]
20. A test oracle distinguishes correct from incorrect behaviour; automating it lags far behind automating input generation and is a bottleneck. [barr abstract, §1]
21. Barr et al. group solutions into specified oracles, derived oracles (pseudo-oracles, metamorphic relations, regression suites, inferred models, documentation), implicit oracles (crashes, deadlocks, leaks) and ways to reduce human oracle cost. [barr §1, §5–§7]
22. A metamorphic relation constrains outputs across several executions of the same program; regression testing uses the previous version as an oracle for existing functionality. [barr §5.2, §5.3]
23. Fuzzing generates random inputs to find implicit anomalies such as crashes; it works because implicit specifications hold over all inputs. [barr §6]
24. Most graybox fuzzers maximize code coverage (e.g. edge coverage) as a proxy for bugs using evolutionary mutation; NEUZZ trains a neural network as a smooth surrogate of branching behaviour and uses its gradients to choose input bytes to mutate. Its authors report 31 previously unknown bugs and about 3× more edge coverage than ten graybox fuzzers over 24-hour runs. [neuzz abstract, §I, §II]
25. Flaky tests may pass or fail when rerun without changes; practitioners rerun failures to separate flakiness from regressions. [pinto §1]
26. Rerunning 24 projects' tests 100 times found 86 flaky tests; 55% of them passed 99 of 100 runs; about 70% passed more than 90% of runs; for a test passing under 10% of runs, three reruns after a failure would miss flakiness with probability 0.9^4 ≈ 66%. [pinto §5.1]
27. A classifier on test-code identifiers (balanced set of 1,403 flaky and 1,403 non-flaky tests, 80/20 split) reached F1 0.95 with Random Forest; tokens like "job", "table", "action" were most informative, but "job" appeared in 524 flaky tests from only two projects. [pinto abstract, §4, §5.2, §5.4, §6.1]
28. History-based prioritization assumes tests that failed recently are more likely to fail; Retecs learns priorities with reinforcement learning from duration, last execution and failure history; it needed about 60 CI cycles to match basic deterministic methods; rewards cannot penalise missed failures because unexecuted tests have no verdict. [spieker abstract, §1, §3.1, §6]
29. APFD measures how early failure-detecting tests run; NAPFD extends it for selection when not all failures are detected (equals APFD when all are). [spieker §4.1]

## Equations

Branch coverage:
$$C=\frac{|B_{\text{hit}}|}{|B|}$$
B: set of branch outcomes (each decision true and false); B_hit: those executed by the suite.

Mutation score (Jia and Harman):
$$\mathrm{MS}=\frac{K}{M-E}$$
K killed mutants, M mutants, E equivalent mutants.

Chance that k reruns expose a flaky test with pass probability p (independent runs; our derivation):
$$P_{\text{flag}}(k)=1-p^{k}-(1-p)^{k}$$

APFD (as in Spieker et al., p = 1):
$$\mathrm{APFD}=1-\frac{\sum_{i=1}^{m}\mathrm{TF}_i}{n\,m}+\frac{1}{2n}$$
n tests, m failing tests, TF_i the position of the i-th failing test in the order.

## Worked example (example.py; synthetic; < 1 s)

Function under test: `triangle(a, b, c)` with five decisions (invalid side, triangle inequality, equilateral, isosceles, right scalene) = 10 branch outcomes; integer inputs in [−20, 200].

1. Budget 2000 executions, 30 seeds:
   - random inputs: mean coverage 0.813; equilateral hit 0/30; right scalene hit 4/30.
   - coverage-guided mutation (keep inputs reaching new branches; mutations: ±1–10, copy a side, random value): 0.900; equilateral 30/30; right scalene 0/30.
   - search-based (EvoSuite-style approach level + normalized branch distance, hill climbing on one uncovered target at a time): 0.933; equilateral 30/30; right scalene 10/30.
2. Mutation testing, 10 hand-written mutants (mutant 5 `a == b and a == c` is equivalent):
   - Suite A (6 inputs covering all branches, oracle only checks the label is valid): branch coverage 1.0, killed 0/10, MS 0.00.
   - Suite B (same inputs, exact labels): killed 5/10, score 0.50, 0.56 excluding the equivalent mutant; alive [1, 2, 3, 5, 6].
   - Suite C (B + 4 boundary inputs): killed 8/10, 0.80 / 0.89; alive [1, 5]. Mutant 1 (`c <= 0` → `c <= 1`) is killable by e.g. (1, 1, 1).
3. Flaky reruns: 300 tests (270 always pass, 6 always fail, 8 each with pass probability 0.5, 0.9, 0.99); seed 19, not tuned. Flagged counts and theory: k=2: 3/8 (0.50), 2/8 (0.18), 0/8 (0.02); k=5: 8/8 (0.94), 4/8 (0.41), 1/8 (0.05); k=10: 8/8 (1.00), 7/8 (0.65), 1/8 (0.10); k=30: 8/8, 7/8 (0.96), 0/8 (0.26); k=100: 8/8, 8/8 (1.00), 6/8 (0.63). Stable tests flagged: 0 at every k. 0.9^4 = 0.66.
4. Prioritization, 50 tests, 200 cycles, about 20% fault-prone tests: 135 cycles with a failure; mean APFD random 0.504, most-past-failures-first 0.896, ideal 0.984.

## Exercises (with answers)

1. (Understanding) Suite A covers every branch yet kills no mutant. Why? Answer: its oracle only checks that the label is one of the six valid strings; every mutant still returns a valid label, so no assertion fails. Coverage measures what ran, not what was checked (oracle problem).
2. (Hand calculation) 20 mutants, 4 equivalent, suite kills 12. Mutation score? Raw 12/20 = 0.60; MS = 12/(20 − 4) = 0.75. A test with pass probability 0.95 rerun 5 times: P_flag = 1 − 0.95^5 − 0.05^5 ≈ 1 − 0.7738 − 0.0000003 ≈ 0.226. APFD for 5 tests where the 2 failing tests run 1st and 3rd: 1 − (1+3)/(5·2) + 1/10 = 0.70.
3. (Boundary) Mutant 1 survives suite C. Is the suite bad, or the mutant equivalent? Answer: not equivalent: (1, 1, 1) is equilateral in the original but "invalid" in the mutant. Add that test; the mutation score then reaches 9/9 of non-equivalent mutants. Mutant 5 can never be killed because a == b and b == c ⇔ a == b and a == c.
4. (Evidence judgment) A tool reports LLM-generated tests with 70% statement coverage. What else do you need? Answer: whether coverage counts passing tests only (TestPilot does; Nessie does not), how many tests have non-trivial assertions (median 61.4% in TestPilot), mutation score, flaky/failing share (median pass rate 48.0%), and whether the projects might be in the training data (similarity check, GitLab packages).
5. (Transfer) CI suite of 5,000 system tests, no coverage data, nightly budget for 1,000. What do you do? Answer: history-based prioritization/selection (Retecs-like or a simple failure-count rule), evaluate with APFD/NAPFD on held-out cycles, rerun new failures several times to separate flaky ones but remember low-failure-rate flaky tests need many reruns (k=100 caught 6/8 of p = 0.99 tests in the toy).

## Chinese terminology

| English | Chinese |
|---|---|
| unit test | 单元测试 |
| test generation | 测试生成 |
| search-based software testing | 基于搜索的软件测试 |
| branch coverage / statement coverage | 分支覆盖率 / 语句覆盖率 |
| branch distance | 分支距离 |
| approach level | 接近层级 |
| fitness | 适应度 |
| whole test suite generation | 整体测试套件生成 |
| assertion | 断言 |
| test oracle / oracle problem | 测试预言 / 测试预言问题（与 ml-testing 一致） |
| metamorphic relation | 蜕变关系 |
| regression test | 回归测试 |
| implicit oracle | 隐式预言 |
| fuzzing | 模糊测试 |
| surrogate model | 代理模型 |
| mutation testing / mutant / kill | 变异测试 / 变异体 / 杀死 |
| mutation score | 变异分数 |
| equivalent mutant | 等价变异体 |
| competent programmer hypothesis | 称职程序员假设 |
| coupling effect | 耦合效应 |
| flaky test | 不稳定测试（与 ml-testing 一致） |
| rerun | 重跑 |
| test case prioritization / selection | 测试用例优先级排序 / 选择 |
| continuous integration (CI) | 持续集成（CI） |
| APFD | 平均故障检测百分比（APFD） |
| non-trivial assertion | 非平凡断言 |

## Pitfalls for the writer

- TestPilot numbers are medians across 25 npm packages with gpt3.5-turbo in 2023; do not present them as current LLM performance. Coverage is passing tests only; Nessie counts all tests.
- The 0.9^4 = 66% figure is Pinto et al.'s arithmetic for a test that passes in under 10% of runs; keep that framing.
- Pinto's F1 0.95 is on a balanced, size-matched sample with an 80/20 split, not within-project or over time; "job" concentrates in two projects.
- NEUZZ: report only what the abstract/§I say; defensive framing; no exploit detail. Results are the authors' own.
- The rerun formula assumes independent runs with a fixed pass probability; real flakiness is often order- or environment-dependent.
- The toy's mutants, budgets and fault rates are invented; only the comparisons matter. Coverage-guided mutation's 0/30 on the right-triangle branch depends on our mutation operators.
- Mutation score definition in Jia & Harman excludes equivalent mutants; tools that cannot identify them report the raw ratio.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 24: the abstract and §I–II of NEUZZ say the gradients identify target mutation locations; "input bytes" appears only in later sections that were not read. The article now says the gradients suggest which parts of the input to mutate, and that evolutionary search becomes less efficient as the corpus grows (not that it stalls).
- Claim 19: Wong and Mathur's result, as Jia and Harman report it, is that a random 10% of mutants was only 16% less effective than the full set in terms of mutation score; the article wording now says this rather than "a mutation score 16% lower".
- Jia and Harman: Crossref gives IEEE TSE 37(5), 649–678, September 2011. The accepted manuscript read carries a 2010 copyright line and is marked for a future issue (online 2010, print 2011). The source row now records both dates.
- Barr et al.: the "since 1978" framing comes from §3 (the term "test oracle" first appeared in Howden's 1978 work), which the checker read; the citation now reads §1, §3.
- Pinto et al. did not attempt within-project classification (§6.1); the article now says so next to the caveat about project-specific tokens.
