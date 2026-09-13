import {test,expect} from '@playwright/test';

test('inline powers remain attached to their atomic mathematical base',async({page})=>{
  for(const width of [390,768,1536]){
    await page.setViewportSize({width,height:1024});
    expect((await page.goto('/zh/wiki/reparameterization/'))?.status()).toBe(200);
    await page.evaluate(()=>document.fonts.ready);
    const paragraph=page.locator('.article-prose p').first();
    const geometry=await paragraph.evaluate(node=>{
      const math=[...node.querySelectorAll('.katex')].find(k=>k.querySelector('annotation')?.textContent==='(z-a)^2');
      if(!math)throw Error('Regression formula absent');
      return [...math.querySelectorAll('.base, .katex-base')].map(base=>{
        const b=base.getBoundingClientRect();
        return {display:getComputedStyle(base).display,whiteSpace:getComputedStyle(base).whiteSpace,
          contained:[...base.querySelectorAll('.msupsub')].every(s=>{const r=s.getBoundingClientRect();return r.left>=b.left-.5&&r.right<=b.right+.5&&r.top>=b.top-.5&&r.bottom<=b.bottom+.5;})};
      });
    });
    expect(geometry.length).toBeGreaterThan(0);
    for(const row of geometry){expect(row.display).toBe('inline-block');expect(row.whiteSpace).toBe('nowrap');expect(row.contained).toBe(true);}
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    if(width!==768)await paragraph.screenshot({path:`/tmp/aiwiki-012a-inline-formula-corrected-${width}.png`});
  }
});

test('old and new bilingual mathematics load matching layout rules',async({page})=>{
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
  for(const topic of ['gaussian','bayes-theorem','matrix-multiplication','backpropagation','transformer','elbo','variational-autoencoders','reparameterization']){
    for(const locale of ['zh','en']){
      await page.setViewportSize({width:390,height:1024});
      expect((await page.goto(`/${locale}/wiki/${topic}/`))?.status()).toBe(200);
      const bases=page.locator('.article-prose .katex-html .base, .article-prose .katex-html .katex-base');
      expect(await bases.count()).toBeGreaterThan(0);
      expect(await bases.evaluateAll(nodes=>nodes.every(n=>getComputedStyle(n).display==='inline-block'&&getComputedStyle(n).whiteSpace==='nowrap'))).toBe(true);
      await expect(page.locator('astro-error-overlay,.katex-error')).toHaveCount(0);
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    }
  }
  expect(errors).toEqual([]);
});
