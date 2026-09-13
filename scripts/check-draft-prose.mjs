/** Scan explicit MDX drafts with the current production prose patterns. */
import { readFileSync,writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';
import { resolve,relative } from 'node:path';
import { fileURLToPath } from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const args=process.argv.slice(2),i=args.indexOf('--report');
if(i<0||!args[i+1])throw Error('Supply a fresh --report path and explicit MDX files');
const report=args[i+1];args.splice(i,2);if(!args.length)throw Error('Supply explicit MDX files');
const source=readFileSync(resolve(root,'scripts/lint-prose.mjs'),'utf8');
const expression=source.match(/const patterns = (\[[\s\S]*?\]);/);
if(!expression)throw Error('Production scanner structure changed; review the extractor');
const patterns=runInNewContext(expression[1],{}, {timeout:1000});
const hash=value=>createHash('sha256').update(value).digest('hex');
const results=args.map(file=>{
 const raw=readFileSync(file,'utf8');
 const text=raw.replace(/^---[\s\S]*?\n---\n/,'').replace(/```[\s\S]*?```/g,'').replace(/\$\$[\s\S]*?\$\$/g,'').replace(/\$[^$\n]+\$/g,'');
 return {file:relative(root,resolve(file)),sha256:hash(raw),findings:patterns.flatMap(p=>[...text.matchAll(p)].map(m=>m[0]))};
});
const passed=results.every(r=>!r.findings.length);
writeFileSync(report,JSON.stringify({status:passed?'passed':'failed',patternsFile:'scripts/lint-prose.mjs',patternsSHA256:hash(source),results,scope:'Fixed stock-phrase patterns only; not factual, translation or human review.'},null,2)+'\n',{flag:'wx'});
console.log(`Draft prose patterns: ${results.length} files; ${passed?'passed':'failed'}`);
if(!passed)process.exitCode=1;
