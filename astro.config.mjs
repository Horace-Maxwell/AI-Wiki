import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import mdx from '@astrojs/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { unified } from '@astrojs/markdown-remark';
import remarkDisplayMath, { rehypeMathFocus } from './scripts/remark-display-math.mjs';
import remarkEnglishSpacing from './scripts/remark-english-spacing.mjs';

/** MDX drops two spaces from every line of a code={`…`} cell, and in Python those count. */
const keepCellIndents = {
  name: 'keep-cell-indents',
  enforce: 'pre',
  transform(text, id) {
    if (!/\/content\/lessons\/.*\.mdx$/.test(id)) return;
    return text.replace(
      /(<PythonCell\b[^`]*code=\{`)((?:[^`\\]|\\.)*)(`\})/g,
      (_, open, code, close) => open + code.replaceAll('\n', '\\n') + close,
    );
  },
};

export default defineConfig({
  site: 'https://ai-wiki.horace-maxwell-dong.workers.dev',
  output: 'static',
  integrations: [react(), mdx()],
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMath, remarkDisplayMath, remarkEnglishSpacing],
      rehypePlugins: [rehypeKatex, rehypeMathFocus],
    }),
    shikiConfig: { themes: { light: 'github-light-default', dark: 'github-dark-default' } },
  },
  vite: { plugins: [keepCellIndents], build: { sourcemap: false } },
});
