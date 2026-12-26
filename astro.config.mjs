import { lessonSections } from './scripts/lesson-sections.mjs';
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import mdx from '@astrojs/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { unified } from '@astrojs/markdown-remark';
import remarkDisplayMath, { rehypeMathFocus } from './scripts/remark-display-math.mjs';
import remarkDiagramAnchors from './scripts/remark-diagram-anchors.mjs';
import remarkEnglishSpacing from './scripts/remark-english-spacing.mjs';

/** MDX drops two spaces from every line of a code={`…`} cell, and in Python those count. */
const keepCellIndents = {
  name: 'keep-cell-indents',
  enforce: 'pre',
  transform(text, id) {
    if (!/\/content\/lessons\/.*\.mdx$/.test(id)) return;
    const fixed = text.replace(
      /(<PythonCell\b[^`]*code=\{`)((?:[^`\\]|\\.)*)(`\})/g,
      (_, open, code, close) => open + code.replaceAll('\n', '\\n') + close,
    );
    return lessonSections(fixed, id);
  },
};

/**
 * One letter per kind of word instead of a colour on every word: 2,000 articles with inline colours
 * for two themes used up the 8 GB of Cloudflare's build machine. The colours are in global.css.
 */
const kinds = {
  keyword: 'k',
  string: 's',
  'string-expression': 's',
  constant: 'n',
  comment: 'c',
  function: 'f',
  parameter: 'p',
  link: 's',
};
const shortCode = {
  name: 'short-code',
  span(node) {
    const kind = /--astro-code-token-([a-z-]+)/.exec(String(node.properties.style ?? ''))?.[1];
    delete node.properties.style;
    if (kinds[kind]) node.properties.class = kinds[kind];
  },
  // Words without a colour need no tag.
  line(node) {
    const parts = [];
    for (const child of node.children) {
      const plain = child.properties && !child.properties.class ? child.children : [child];
      for (const part of plain) {
        const last = parts.at(-1);
        if (part.type === 'text' && last?.type === 'text') last.value += part.value;
        else parts.push(part);
      }
    }
    node.children = parts;
  },
  pre(node) {
    delete node.properties.style;
  },
};

export default defineConfig({
  // The fixed toolbar covers the bottom row of controls on small touch screens.
  devToolbar: { enabled: false },
  site: 'https://ai-wiki.horace-maxwell-dong.workers.dev',
  output: 'static',
  // Keep the parts that never change as plain HTML: a formula is hundreds of elements, and 2,000 articles
  // of them as program objects need more memory than the build machine has.
  integrations: [react(), mdx({ optimize: true })],
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMath, remarkDisplayMath, remarkEnglishSpacing, remarkDiagramAnchors],
      rehypePlugins: [rehypeKatex, rehypeMathFocus],
    }),
    shikiConfig: { theme: 'css-variables', transformers: [shortCode] },
  },
  vite: {
    // A running dev server must not see the production React bundle after a
    // parallel editor check or static build (jsxDEV is absent in production).
    cacheDir: process.env.AI_WIKI_DEV_CACHE === '1' ? 'node_modules/.vite-reader-dev' : 'node_modules/.vite',
    plugins: [keepCellIndents], build: { sourcemap: false },
  },
});
