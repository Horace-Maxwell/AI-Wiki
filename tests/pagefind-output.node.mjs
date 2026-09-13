import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync,mkdirSync,writeFileSync,readFileSync,existsSync,rmSync,symlinkSync,realpathSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { preparePagefind } from '../scripts/prepare-pagefind.mjs';
function fixture(t) {
 const root=realpathSync(mkdtempSync(join(tmpdir(),'aiwiki-pagefind-')));
 t.after(()=>rmSync(root,{recursive:true,force:true}));return root;
}
test('successive builds discard copied old indexes and preserve every page',t=>{
 const root=fixture(t);writeFileSync(join(root,'index.html'),'current article');
 for(const old of ['old-language.pf_index','new-language.pf_index']) {
  mkdirSync(join(root,'pagefind'));writeFileSync(join(root,'pagefind',old),'previous');
  preparePagefind(root);assert.equal(existsSync(join(root,'pagefind')),false);
  assert.equal(readFileSync(join(root,'index.html'),'utf8'),'current article');
 }
 preparePagefind(root); // no previous index is a valid first build
});
test('linked search directory cannot redirect deletion',t=>{
 const root=fixture(t),other=join(root,'protected');mkdirSync(other);writeFileSync(join(other,'keep'),'keep');
 symlinkSync(other,join(root,'pagefind'),'dir');assert.throws(()=>preparePagefind(root),/symlinked/);
 assert.equal(readFileSync(join(other,'keep'),'utf8'),'keep');
});
test('linked build directory is rejected',t=>{
 const root=fixture(t),site=join(root,'site'),link=join(root,'link');mkdirSync(site);symlinkSync(site,link,'dir');
 assert.throws(()=>preparePagefind(link),/symlinked/);
});
