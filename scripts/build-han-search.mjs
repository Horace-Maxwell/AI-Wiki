/** Build an exact contiguous-Han supplement from rendered, searchable text.
 * Sharded positional bigrams avoid loading all article text in the browser.
 */
import {fromHtml} from 'hast-util-from-html';
import {readFileSync,readdirSync,mkdirSync,writeFileSync,rmSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
const HAN=/\p{Script=Han}+/gu;
export function searchableRuns(html){
 const tree=fromHtml(html);const chunks=[];
 function walk(n,active=false){
  const p=n.properties??{};
  if(n.type==='element'&&(Object.hasOwn(p,'dataPagefindIgnore')||Object.hasOwn(p,'data-pagefind-ignore')||p.hidden||p.ariaHidden==='true'||['script','style','pre','svg'].includes(n.tagName)))return;
  active=active||Object.hasOwn(p,'dataPagefindBody')||Object.hasOwn(p,'data-pagefind-body');
  if(n.type==='text'&&active)chunks.push(n.value);
  for(const child of n.children??[])walk(child,active);
  if(active&&['p','li','h1','h2','h3','h4','div','td','th','section','br'].includes(n.tagName))chunks.push('\n');
 }
 walk(tree);return chunks.join('').match(HAN)??[];
}
export function shardKey(term){let h=0;for(const c of term)h=(Math.imul(h,31)+c.codePointAt(0))>>>0;return h%64;}
export function buildIndex(documents){
 const shards=Array.from({length:64},()=>Object.create(null));
 documents.forEach(({runs},id)=>{
  const terms=new Map();let offset=0;
  for(const run of runs){const chars=Array.from(run);
   for(let i=0;i<chars.length;i++){
    for(const term of [chars[i],...(i+1<chars.length?[chars[i]+chars[i+1]]:[])]){
     if(!terms.has(term))terms.set(term,[]);terms.get(term).push(offset+i);
    }
   }
   offset+=chars.length+1; // No phrase may bridge a non-Han boundary.
  }
  for(const [term,positions] of terms){const shard=shards[shardKey(term)];if(!shard[term])shard[term]=[];shard[term].push([id,positions]);}
 });
 return {version:1,documents:documents.map(d=>d.id),shards};
}
export function build(site){
 const articleDir=join(site,'zh/wiki');const names=readdirSync(articleDir).sort();
 const docs=names.map(id=>({id,runs:searchableRuns(readFileSync(join(articleDir,id,'index.html'),'utf8'))}));
 const data=buildIndex(docs);const folder=join(site,'han-search');rmSync(folder,{recursive:true,force:true});mkdirSync(folder,{recursive:true});let total=0;
 const files=data.shards.map((shard,i)=>{const text=JSON.stringify(shard);total+=Buffer.byteLength(text);const hash=createHash('sha256').update(text).digest('hex').slice(0,16);const name=`${i}-${hash}.json`;writeFileSync(join(folder,name),text);return name;});
 writeFileSync(join(folder,'manifest.json'),JSON.stringify({version:1,documents:data.documents,shards:files}));
 console.log(JSON.stringify({hanDocuments:docs.length,shards:files.length,bytes:total,maxShardBytes:Math.max(...files.map(f=>readFileSync(join(folder,f)).length))}));
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))build(resolve(process.argv[2]??'dist'));
