# AI Wiki editorial contract

Edition cutoff: 2026-09-04. This repository is a staged publication, not a claim that every planned topic is already written.

## Completion

- 24 volumes, 1,000 distinct topic IDs, 2 complete locale articles per topic.
- 300 evidence-backed timeline records, 200 paper guides, 24 computed labs, 12 reproducible projects.
- A catalog entry, translated counterpart, source card, or repeated template is not an additional completed topic.
- Only explicit article review records can advance review status. Structural validation is not factual verification or human review.
- Technical checks identify the reviewer and method. `src/data/reviews.json` records source locations, checked claims, and exact SHA-256 hashes for both locale files. A changed article invalidates that record. Re-read and recheck the change before updating a hash; never refresh hashes merely to make validation pass. AI checks must be labeled as AI checks, not independent human peer review.
- A full-edition release is blocked while any target is incomplete. Development builds may show clearly labeled staged content.

## Articles

Concept/algorithm: problem, intuition, assumptions, definitions, derivation, complexity, implementation, experiment, limitations, exercises with answers, sources.
History/person: context, dated evidence, contribution, contemporary work, disputed attribution, consequences, primary sources.
Engineering/application: problem, data, constraints, non-AI baseline, design, evaluation, cost/failure analysis, reproducible task.

Every substantive article cites at least two relevant sources. Prefer the original paper, official documentation, or archival record when available. Place citations beside the claim they support. Do not invent papers, dates, benchmarks, or source access records. Distinguish a proposed method from independently reproduced evidence.

Chinese and English articles share stable topic IDs, section anchors, equations, code, references, and exercises. Translate the argument, not just the title. A missing language is never silently replaced by the other language.

## References and reuse

Use existing projects to identify knowledge gaps and good teaching methods. Write original exposition. Keep third-party licenses and attribution for any reused code or asset. Public accessibility does not establish reuse permission. Record source identity and an actual access date separately from publication date.

## Batches

Twenty batches of fifty topics. The ten exemplar topics belong to batch one. Preserve editorial status and coverage after every batch. Do not relax release checks to make an unfinished edition appear complete.

## 公式的仓库写法

独立公式可写成单独一行的 `$$公式$$`，也可使用起止 `$$` 各占一行的形式。渲染管线会把前一种整段数学转换为显示模式；正文句子内的 `$公式$` 或 `$$公式$$` 仍按行内数学处理。代码示例中的美元符号保持字面含义。静态校验会逐篇比对独立公式数量，并拒绝 KaTeX 错误输出。
