# AI Wiki design

## Interactive edition · 2026-12-26

[Decision D018](governance/DECISIONS.md) updates the visual brief for this edition. The previous two briefs below document earlier revisions. Their rules for plain fills, thumbnail production and figure order have changed.

- Give the first screen one concrete question and an action with an observable result. On the course map, keep the same lesson numbers as the lesson rail. Give each link an accurate time estimate and a question that the page answers.
- A reader can try the illustration before tackling the notation. Keep all definitions, worked steps, source locations, runnable programs and fallback descriptions within the same document. On a wide screen keep the local outline in view when it fits. On mobile put controls next to their target, with the question above the fold. Wrap long controls without covering values.
- The shell and reader use the tokens in [identity.css](../src/styles/identity.css). Use indigo for calculation surfaces, cyan for selected values and amber for the point that changed. A label, marker or written value should carry the same information. Use gradients to separate planes inside a visualization. Keep reading surfaces quiet.
- Animate a transition when it explains a numerical change. Provide step, reset and a stationary way to inspect the result. Reduce motion for the operating system preference. A keyboard user should be able to find the current control, use the same operation and return to the previous position. Check focus after closing a panel or changing a module.
- Use local illustration sheets for subject identification and the reading mascot. Mark decorative images as such. Keep labels, coordinates and experiment results in the document. The locally bundled display face is Plus Jakarta Sans, with its [OFL](../public/licenses/plus-jakarta-sans.txt). Body text, code and Chinese fallbacks retain their own fonts.
- The [comparison log](../editorial/learning-studio/ART-DIRECTION.md) covers visual references. The [verification steps](governance/VALIDATION.md) specify keyboard, language and small-screen checks.

## Initial brief

Modern technology-tool direction approved in the planning conversation. Pure white main background, cool pale sidebar, blue accent, sans-serif type. No marketing illustrations or decorative hero badges.

Reference home: design/home.png. Reference article: design/article.png.

Desktop: approximately 72px header, 240px navigation, main reading area with generous line height, 200px article contents rail at wide widths. Header contains brand, encyclopedia/history/paths/labs, search, language switch. Main titles use bold sans-serif; body uses system sans-serif with Chinese fallbacks. Code uses a monospace stack.

Component families: navigation links, open directory rows, compact buttons, labeled input controls, tab-like section anchors, code blocks, bordered educational figures, contents rail, source rows. Shared colors/spacing live in CSS variables.

Responsive: sidebar becomes a menu below 960px; contents rail becomes an in-page disclosure; no page-wide horizontal overflow. Equations and code may scroll within their own bounds. Reduced-motion support and visible focus styles are required.

Intentional extensions: honest edition progress in the footer; additional pages for source references, project downloads, local learning progress and edition coverage. These support the approved plan and use the same design system.

## Revision of 2026-12-21 (decision D013)

The site is for a complete beginner first, and the encyclopedia is where that reader looks things up. This replaces the reference home above; the article reference still holds.

- **Order of the menu:** Learn, Explainers, Encyclopedia, Paths, History, Courses. The same menu opens from the phone menu.
- **Home** has no sidebar. It opens with one sentence, one main button and the site's own small language model, which the reader operates at once. Below: the six course parts, the explainers with drawn pictures, the encyclopedia fields. No slogans, no invented numbers, and a plain statement that AI wrote and checked the text.
- **Course** pages show the course outline in place of the encyclopedia menu, with ticks for finished lessons. Nothing is locked.
- **Articles** open with "In plain words": what it is, an everyday example, why it matters, the hard words, and the lesson to take first. The reviewed article below is unchanged.
- **Colours** come only from the variables at the top of `src/styles/global.css`; a hard-coded colour breaks the dark theme. Animations and code panels in lessons stay dark in both themes. Solid colours only, no gradients.
- **Text** is 16px or larger for reading, 17.5px in articles and 13px at the smallest.
- **Pictures** for cards are drawn in `src/lib/thumbs.ts` with the same variables. Each shows what the page does.
