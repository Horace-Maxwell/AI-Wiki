import {createRequire} from 'node:module';
import {resolve} from 'node:path';
import {readFile,writeFile} from 'node:fs/promises';
const require=createRequire(resolve(process.cwd(),'package.json'));
const {chromium}=require('playwright');
const source=await readFile(new URL('./example.mjs',import.meta.url),'utf8');
const browser=await chromium.launch({channel:'chrome',headless:true});
try {
  const page=await browser.newPage();
  await page.goto(process.env.AI_WIKI_PREVIEW_URL || 'http://127.0.0.1:4323/zh/');
  const report=await page.evaluate(async(source)=>{
    const adapter=await navigator.gpu?.requestAdapter();
    if(!adapter)throw new Error('This hardware check requires a real available WebGPU adapter.');
    const environment={vendor:adapter.info?.vendor ?? null,architecture:adapter.info?.architecture ?? null,
                       isFallbackAdapter:adapter.info?.isFallbackAdapter ?? null};
    const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
    try {
      const {multiplyCPU,multiplyGPU}=await import(url);const cases=[];
      for(const [m,k,n] of [[1,1,1],[4,4,4],[7,9,5],[5,3,7],[2,32,3],[32,2,1]]) {
        const a=Array.from({length:m},(_,i)=>Array.from({length:k},(_,j)=>(i*3+j*5)%17-8));
        const b=Array.from({length:k},(_,i)=>Array.from({length:n},(_,j)=>(i*7+j*2)%17-8));
        const reference=multiplyCPU(a,b),result=await multiplyGPU(a,b);
        if(JSON.stringify(reference)!==JSON.stringify(result.matrix))throw new Error('Mismatch at '+[m,k,n]);
        cases.push({shape:[m,k,n],workgroups:result.workgroups,outputs:m*n});
      }
      const a=[[2]],pending=multiplyGPU(a,[[3]]);a[0][0]=8;
      if((await pending).matrix[0][0]!==6)throw new Error('Input snapshot failed');
      return {passed:true,environment,cases,inputSnapshot:true};
    } finally {URL.revokeObjectURL(url)}
  },source);
  report.environment.browser=browser.version();
  report.environment.checkedAt=new Date().toISOString();
  await writeFile(new URL('./gpu-check.json',import.meta.url),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report));
} finally {await browser.close()}
