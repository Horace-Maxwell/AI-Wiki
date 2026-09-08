import {describe,it,expect,vi} from 'vitest';
import {createHanSearch,hanShardKey,isHanQuery,matchHanPostings} from '../src/lib/han-search';
import {buildIndex,searchableRuns,shardKey} from '../scripts/build-han-search.mjs';
const docs=[{id:'glove',runs:['损失掩码之外','重复掩码']},{id:'split',runs:['掩','码']},{id:'scattered',runs:['甲乙','乙丙']},{id:'contiguous',runs:['甲乙丙','哈哈哈']},{id:'unicode',runs:['𠀀字码']}];
const index=buildIndex(docs);
function match(query:string){const chars=Array.from(query);const terms=chars.length===1?chars:chars.slice(0,-1).map((c,i)=>c+chars[i+1]);return matchHanPostings(query,terms.map(t=>index.shards[hanShardKey(t)]),index.documents);}
describe('Chinese substring supplement',()=>{
 it('finds words inside longer Han runs without crossing boundaries',()=>{
  expect(match('掩码')).toEqual(['glove']);expect(match('甲乙丙')).toEqual(['contiguous']);expect(match('哈哈哈')).toEqual(['contiguous']);expect(match('哈哈哈哈')).toEqual([]);
 });
 it('uses Unicode codepoint positions and shared deterministic shard keys',()=>{
  for(const term of ['掩码','𠀀字','甲','哈哈'])expect(hanShardKey(term)).toBe(shardKey(term));
  expect(match('𠀀字码')).toEqual(['unicode']);expect(match('码')).toEqual(['glove','split','unicode']);
  expect(isHanQuery(' 掩码 ')).toBe(true);expect(isHanQuery('"掩码"')).toBe(true);for(const q of ['','AI掩码','掩 码','<script>'])expect(isHanQuery(q)).toBe(false);
 });
 it('extracts rendered Han text, retaining inline continuity and excluding code, navigation, hidden and ignored content',()=>{
  const html='<nav>外部导航</nav><article data-pagefind-body><p>损失<strong>掩码</strong>之外</p><p>下一段</p><pre>秘密程序</pre><span hidden>隐藏词</span><div data-pagefind-ignore>排除词</div><script>恶意脚本</script><p>𠀀字&amp;尾字</p></article>';
  expect(searchableRuns(html)).toEqual(['损失掩码之外','下一段','𠀀字','尾字']);
 });
 it('loads only requested shards, deduplicates concurrent requests and skips non-Han queries',async()=>{
  const filenames=Array.from({length:64},(_,i)=>`${i}-${'a'.repeat(16)}.json`);
  const fetcher=vi.fn(async(input:RequestInfo|URL)=>{
   const url=String(input);const data=url.endsWith('manifest.json')?{version:1,documents:index.documents,shards:filenames}:index.shards[Number(url.split('/').at(-1)!.split('-')[0])];
   return new Response(JSON.stringify(data),{status:200});
  });
  const search=createHanSearch(fetcher as typeof fetch);
  expect(await search('SGNS')).toEqual([]);expect(fetcher).not.toHaveBeenCalled();
  const result=await Promise.all([search('掩码'),search('掩码')]);expect(result).toEqual([['glove'],['glove']]);expect(fetcher).toHaveBeenCalledTimes(2);
  expect(await search('"掩码"')).toEqual(['glove']);expect(fetcher).toHaveBeenCalledTimes(2);
 });
 it('evicts failed requests so a later search can recover',async()=>{
  let failures=1;const names=Array.from({length:64},(_,i)=>`${i}-${'b'.repeat(16)}.json`);
  const fetcher=vi.fn(async(input:RequestInfo|URL)=>String(input).endsWith('manifest.json')?new Response(JSON.stringify({version:1,documents:index.documents,shards:names})):failures-- >0?new Response('',{status:503}):new Response(JSON.stringify(index.shards[hanShardKey('掩码')])));
  const search=createHanSearch(fetcher as typeof fetch);await expect(search('掩码')).rejects.toThrow('unavailable');expect(await search('掩码')).toEqual(['glove']);expect(fetcher).toHaveBeenCalledTimes(3);
 });
});
