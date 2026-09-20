/** Validate configured figure islands against a running local preview.
 * Node scripts/check-figure-group.mjs SETTINGS.json; optional AI_WIKI_FIGURE_ORIGIN.
 * Screenshots and JSON remain under /tmp; this does not inspect full articles.
 */
import {createRequire} from 'node:module';
import {writeFileSync,mkdirSync,existsSync,readFileSync} from 'node:fs';
import {join} from 'node:path';
const settings=JSON.parse(readFileSync(process.argv[2],'utf8'));
const topics=Object.keys(settings.topics??settings);
if(!topics.length||topics.some(t=>!/^[-a-z0-9]+$/.test(t)))throw Error('Invalid topic IDs');
const reportDir=process.env.AI_WIKI_FIGURE_REPORT_DIR??'/tmp/aiwiki-figure-group-review';
if(existsSync(reportDir))throw Error('Choose a fresh AI_WIKI_FIGURE_REPORT_DIR');
mkdirSync(reportDir,{recursive:true});
const require=createRequire(new URL('../package.json',import.meta.url));
const {chromium}=require('@playwright/test');
const origin=process.env.AI_WIKI_FIGURE_ORIGIN??'http://127.0.0.1:4323';
if(!['127.0.0.1','localhost'].includes(new URL(origin).hostname))throw Error('A local preview origin is required');
const browser=await chromium.launch({channel:process.env.CI?undefined:'chrome',headless:true});
const report={scope:'Isolated picture/figure harness using live local SVG assets; not full article-page verification',baseURL:origin,browser:'Installed Chrome through Playwright; Browser plugin not available',results:[],errors:[]};
try {
 const page=await browser.newPage({viewport:{width:1536,height:1024}});
 page.on('pageerror',e=>report.errors.push(e.message));
 page.on('console',m=>{if(['error','warning'].includes(m.type()))report.errors.push(m.type()+': '+m.text()+' '+JSON.stringify(m.location()))});
 page.on('response',r=>{if(r.status()>=400)report.errors.push('HTTP '+r.status()+' '+r.url())});
 await page.route(report.baseURL+'/__figure-group-check__', route=>route.fulfill({contentType:'text/html',body:'<!doctype html><html><head></head><body></body></html>'}));
 await page.goto(report.baseURL+'/__figure-group-check__');
 for(const topic of topics)for(const locale of ['zh','en']){
  const url=report.baseURL+'/examples/generative/'+topic+'/'+locale;
  await page.setContent(`<html lang="${locale}"><head><link rel="icon" type="image/svg+xml" href="${origin}/favicon.svg"><title>AI Wiki figure review — ${topic} — ${locale}</title><style>body{margin:0;background:#fff;font-family:Arial,sans-serif}main{max-width:640px;margin:24px auto;padding:0 16px}figure{margin:0}img{display:block;width:100%;height:auto}figcaption{font-size:14px;line-height:1.5;margin-top:12px;color:#253b5b}</style></head><body><main><figure><picture><source media="(max-width:600px)" srcset="${url}-mobile.svg"><img src="${url}.svg" alt="${topic}: original probability teaching figure"></picture><figcaption>${locale==='zh'?'原创合成计算。完整文章尚待页面验收。':'Original synthetic calculations. Full article review is still pending.'}</figcaption></figure></main></body></html>`);
  if(!(await page.title()).includes(topic))throw Error('Wrong harness identity');
  const img=page.locator('img');await img.waitFor();
  for(const width of [390,768,1536]){
   await page.setViewportSize({width,height:1300});
   const expected=url+(width===390?'-mobile.svg':'.svg');
   await page.waitForFunction(expected=>{const i=document.querySelector('img');return i.complete&&i.naturalWidth>0&&i.currentSrc===expected},expected);
   const current=await img.evaluate(i=>i.currentSrc);
   if(current!==expected)throw Error('Wrong responsive source '+current);
   if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Whole-page overflow');
   const response=await page.request.get(current);if(response.status()!==200)throw Error('Asset not 200');
   const svg=await response.text();
   const bounds=await page.evaluate(async source=>{
    const xml=new DOMParser().parseFromString(source,'image/svg+xml');const node=document.importNode(xml.documentElement,true);node.style.position='absolute';node.style.left='-10000px';node.style.visibility='hidden';document.body.append(node);
    const clipped=[];const texts=[...node.querySelectorAll('text')];
    try {for(const font of ['Arial','sans-serif','serif','monospace']){
     texts.forEach(t=>t.style.fontFamily=font);await document.fonts.ready;
     for(const t of texts){const b=t.getBBox();if(b.x<0||b.y<0||b.x+b.width>node.viewBox.baseVal.width||b.y+b.height>node.viewBox.baseVal.height)clipped.push({font,text:t.textContent,box:{x:b.x,y:b.y,w:b.width,h:b.height}});}
    }}finally{node.remove();}
    return {textCount:texts.length,clipped};
   },svg);
   report.results.push({topic,locale,width,currentSrc:current,status:response.status(),...bounds});
   if(!bounds.textCount)throw Error('No visible SVG text');
   if(await page.locator('astro-error-overlay, vite-error-overlay').count())throw Error('Framework overlay');
   if(width!==768)await page.locator('figure').screenshot({path:join(reportDir,`${topic}-${locale}-${width}.png`)});
  }
 }
 const clipping=report.results.filter(result=>result.clipped.length);
 if(clipping.length)throw Error('Clipped SVG text: '+JSON.stringify(clipping));
 if(report.errors.length)throw Error('Page errors: '+report.errors.join('; '));
 report.status='passed';console.log(JSON.stringify({checks:report.results.length,status:report.status,errors:report.errors}));
} catch(e){report.status='failed';report.failure=String(e);throw e;}
finally{writeFileSync(join(reportDir,'report.json'),JSON.stringify(report,null,2)+'\n');await browser.close();}
