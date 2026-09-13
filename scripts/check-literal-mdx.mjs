/** Reject implicit JavaScript expressions in explicitly named literal-prose MDX.
 * This check is for authored articles without intentional JSX expressions.
 * It parses code/math/inline-code correctly; it does not execute arbitrary MDX.
 * Usage: node scripts/check-literal-mdx.mjs path.mdx [path.mdx ...]
 */
import { readFileSync } from 'node:fs';
import { unified } from 'unified';
import parse from 'remark-parse';
import mdx from 'remark-mdx';
import math from 'remark-math';
const files=process.argv.slice(2);
if(!files.length)throw Error('Pass explicit literal-prose MDX paths');
let count=0;
for(const path of files){
 const raw=readFileSync(path,'utf8');const front=raw.match(/^---\n[\s\S]*?\n---\n/);
 if(!front)throw Error(`Missing frontmatter: ${path}`);
 const body=raw.slice(front[0].length);const tree=unified().use(parse).use(math).use(mdx).parse(body);
 const expressions=[];
 function visit(node){
  if(['mdxTextExpression','mdxFlowExpression','mdxJsxAttributeValueExpression','mdxJsxExpressionAttribute','mdxjsEsm'].includes(node.type))expressions.push({line:node.position?.start.line,value:node.value});
  for(const child of node.children??[])visit(child);
  for(const attribute of node.attributes??[]){visit(attribute);if(attribute.value&&typeof attribute.value==='object')visit(attribute.value);}
 }
 visit(tree);
 if(expressions.length)throw Error(`Unexpected executable expression in literal prose: ${path}\n${JSON.stringify(expressions)}`);
 count++;
}
console.log(`Literal-prose MDX: ${count} files; no implicit executable expressions.`);
