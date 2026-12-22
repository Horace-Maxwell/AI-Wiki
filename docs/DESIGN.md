# Approved design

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
