import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
const script=new URL('../scripts/check-literal-mdx.mjs',import.meta.url).pathname;
function check(body){
 const dir=mkdtempSync(join(tmpdir(),'aiwiki-literal-mdx-'));
 try{const file=join(dir,'fixture.mdx');writeFileSync(file,'---\n{}\n---\n'+body);return spawnSync(process.execPath,[script,file],{encoding:'utf8'});}
 finally{rmSync(dir,{recursive:true,force:true});}
}
test('escaped sets, math, inline code and fenced code remain literal',()=>{
 const result=check('Set \\{a,b\\}. `set={a,b}`\n\n$$\n\\{x_i\\}_{i=1}^{n}\n$$\n\n```python\nx={1,2}\n```\n');assert.equal(result.status,0,result.stderr);
});
test('reject both crashing symbolic and silently evaluated numeric sets',()=>{
 for(const text of ['Gold is{a,b,c}.','The group is{0,1,2}.']){const r=check(text);assert.notEqual(r.status,0);assert.match(r.stderr,/Unexpected executable expression/);}
});
test('intentional JSX expressions require a separate reviewed authoring workflow',()=>{
 for(const text of ['<Widget count={3} />','export const answer = 3;']){const r=check(text);assert.notEqual(r.status,0);assert.match(r.stderr,/Unexpected executable expression/);}
});
test('all twelve published language-task articles have literal prose',()=>{
 const files=['semantic-role-labeling','coreference','information-extraction','relation-extraction','sentiment-analysis','text-classification'].flatMap(topic=>['en','zh'].map(lang=>new URL(`../src/content/articles/${lang}/${topic}.mdx`,import.meta.url).pathname));
 const result=spawnSync(process.execPath,[script,...files],{encoding:'utf8'});assert.equal(result.status,0,result.stderr);assert.match(result.stdout,/12 files/);
});
