import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,writeFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
function check(aliases){
 const dir=mkdtempSync(join(tmpdir(),'aiwiki-aliases-'));
 try{const path=join(dir,'metadata.json');writeFileSync(path,JSON.stringify({example:{aliases}}));return spawnSync(process.execPath,['scripts/check-draft-aliases.mjs',path],{encoding:'utf8'});}
 finally{rmSync(dir,{recursive:true,force:true});}
}
test('rejects case duplicates before freezing',()=>{
 const result=check(['fastText','fasttext']);assert.notEqual(result.status,0);assert.match(result.stderr,/Duplicate aliases example/);
});
test('preserves valid bilingual aliases and rejects whitespace or nonstrings',()=>{
 assert.equal(check(['fastText','字符子词向量','FNV-1a']).status,0);
 for(const invalid of [[],['fastText '],['fastText',3],['']])assert.notEqual(check(invalid).status,0);
});
