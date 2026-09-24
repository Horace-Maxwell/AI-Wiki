/** Audit every authored article through MDAST; report only inserted whitespace. */
import {readFileSync,readdirSync,writeFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {unified} from 'unified';
import remarkParse from 'remark-parse';
import remarkMdx from 'remark-mdx';
import remarkMath from 'remark-math';
import spacing from './remark-english-spacing.mjs';
const target=process.argv[2];
if(!target||existsSync(target))throw Error('Provide a fresh report path');
const parser=unified().use(remarkParse).use(remarkMdx).use(remarkMath);
const changes=[],files={};let articles=0;
const sha=value=>createHash('sha256').update(value).digest('hex');
for(const locale of ['en','zh'])for(const name of readdirSync(`src/content/articles/${locale}`).filter(n=>n.endsWith('.mdx')).sort()){
 const path=`src/content/articles/${locale}/${name}`,raw=readFileSync(path,'utf8');
 const match=raw.match(/^---\n([\s\S]*?)\n---\n/);if(!match)throw Error(path);
 const front=JSON.parse(match[1]);if(front.locale!==locale)throw Error('Locale mismatch');
 const tree=parser.parse(raw.slice(match[0].length)),before=structuredClone(tree);
 spacing()(tree,{data:{astro:{frontmatter:front}}});
 function compare(old,next){
  if(old.type==='text'&&old.value!==next.value){
   if(locale!=='en'||old.value.replace(/\s/g,'')!==next.value.replace(/\s/g,''))throw Error('Non-whitespace edit');
   changes.push({path,before:old.value,after:next.value,line:(old.position?.start.line??0)+3});
   old.value=next.value;
  }
  if(old.children)for(let i=0;i<old.children.length;i++)compare(old.children[i],next.children[i]);
 }
 compare(before,tree);
 if(JSON.stringify(before)!==JSON.stringify(tree))throw Error('Changed a non-text property: '+path);
 files[path]=sha(raw);articles++;
}
for(const p of ['scripts/remark-english-spacing.mjs','scripts/audit-english-spacing.mjs'])files[p]=sha(readFileSync(p));
const topics=[...new Set(changes.map(c=>c.path))];
const result={status:'passed',articles,changedEnglishArticles:topics.length,textNodes:changes.length,changes,files,
 scope:'Every production article parsed. Only whitespace inserted into English prose text nodes; all non-text AST properties, math, code, URLs and Chinese trees unchanged. Authored files were not written. Rendered HTML/browser checks are separate.'};
writeFileSync(target,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({articles,changedEnglishArticles:topics.length,textNodes:changes.length,status:result.status}));
