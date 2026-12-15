import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import mdx from '@astrojs/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { unified } from '@astrojs/markdown-remark';
import remarkDisplayMath, { rehypeMathFocus } from './scripts/remark-display-math.mjs';
import remarkEnglishSpacing from './scripts/remark-english-spacing.mjs';

export default defineConfig({
  output: 'static',
  integrations: [react(), mdx()],
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMath, remarkDisplayMath, remarkEnglishSpacing],
      rehypePlugins: [rehypeKatex, rehypeMathFocus],
    }),
    shikiConfig: { theme: 'github-light' },
  },
  vite: { build: { sourcemap: false } },
});
