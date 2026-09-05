# AI Wiki writing standard

The site should read like a careful teacher wrote it: technically precise, understandable, and worth exploring. Humanizer is an editing aid, not a detector or a certificate of authorship.

## Pinned references

- `vendor/editorial/humanizer/SKILL.md`: blader/humanizer, English and reference-writing guidance.
- `vendor/editorial/humanizer-zh/SKILL.md`: op7418/Humanizer-zh, Chinese phrasing patterns.
- Exact commits, retrieval dates, and licenses are in `vendor/editorial/SOURCES.json`. Upstream scripts are not executed.

## How the guides apply here

Use the upstream reference/technical voice: neutral, concrete, and plain. Do not import the Chinese guide's personal-essay advice into factual encyclopedia articles. Never fabricate a memory, quotation, anecdote, source, reaction, or statistic to make the writing feel personal. The factual-preservation rule takes precedence over a more colorful example in an upstream guide.

1. Begin with a real question or a clearly labeled hypothetical example. Let the example do explanatory work.
2. Explain why a method behaves as it does. Replace general claims of importance with an equation, mechanism, comparison, or historical evidence.
3. Remove promotional adjectives, ceremonial introductions, rhetorical punchlines, and generic optimistic endings.
4. Keep terminology stable. Do not cycle through synonyms for a defined mathematical object.
5. Vary prose naturally, but preserve meaningful lists, mathematical definitions, technical hyphens, and standard Chinese punctuation. Never change an equation to satisfy a style rule.
6. Keep limitations that qualify an actual claim. Remove only unrelated defensive language or repeated disclaimers.
7. Make exercises interesting through predictions, counterexamples, and parameter changes. Do not award expertise for scrolling or use invented stories as evidence.
8. Edit prose in both languages. Keep code, frontmatter, URLs, formulas, numeric examples, and stable anchors aligned.

## Editing loop

Read the article; identify stock wording and weak explanations; rewrite the relevant paragraphs; compare every factual claim with the original and its references; check both languages; run content and code checks.

`npm run lint:prose` catches a small set of conspicuous stock phrases. Passing it does not replace editorial judgment or prove that writing was produced by a human. Automated flags must not remove valid technical usage.

中文习题答案请使用 `<strong>答案：</strong>`。紧贴中文的 `**答案：**` 在当前 MDX 管线中可能保留为字面符号；静态渲染检查会拒绝这种输出。答案内容、公式和数字不得因格式修正而改写。

同样检查以括号或句号结尾、紧接中文正文的强调，例如“智能体（agent）”。必要时使用显式`<strong>`标签。`check-links.py`会检查实际HTML中的残留双星号，跳过代码块和行内代码；单篇MDX语法编译成功仍需检查最终可见文字。
