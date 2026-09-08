import { cpSync, mkdirSync, rmSync } from 'node:fs';
// A generated, ignored copy lets the live development preview use full-text search.
rmSync('public/pagefind', { recursive: true, force: true });
mkdirSync('public/pagefind', { recursive: true });
cpSync('dist/pagefind', 'public/pagefind', { recursive: true });

rmSync('public/han-search', { recursive: true, force: true });
cpSync('dist/han-search', 'public/han-search', { recursive: true });
