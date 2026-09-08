/** Compile explicitly named JSON-frontmatter MDX drafts without publishing them.
 * Usage: node scripts/check-draft-mdx.mjs editorial/pending-NNN/topic/{en,zh}.mdx
 * Checks syntax and KaTeX only; not factual accuracy, translation, or browser layout.
 */
import { readFile } from 'node:fs/promises';
import { compile } from '@mdx-js/mdx';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
const files=process.argv.slice(2);
if (!files.length) throw new Error('Pass one or more explicit draft MDX paths.');
for (const path of files) {
  const text=await readFile(path,'utf8');
  const front=text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!front) throw new Error(`Missing frontmatter: ${path}`);
  JSON.parse(front[1]);
  const result=await compile({value:text.slice(front[0].length),path}, {
    remarkPlugins:[remarkMath],rehypePlugins:[[rehypeKatex,{strict:'error',throwOnError:true}]],
  });
  if (result.messages.length) throw new Error(result.messages.map(String).join('\n'));
  console.log(`MDX and KaTeX compiled: ${path}`);
}
