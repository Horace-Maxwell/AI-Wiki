import {test,expect} from '@playwright/test';
test('Chinese substring search retries a failed shard and does not fetch it for English queries',async({page})=>{
 const requests:string[]=[];let fail=true;
 await page.route('**/han-search/*',async route=>{
  const url=route.request().url();requests.push(url);
  if(!url.endsWith('manifest.json')&&fail){fail=false;await route.fulfill({status:503,body:'temporarily unavailable'});}
  else await route.continue();
 });
 await page.goto('/zh/');expect(requests).toEqual([]);
 await page.getByRole('button',{name:'搜索百科',exact:true}).click();
 const input=page.getByRole('textbox',{name:'搜索词',exact:true});await input.fill('CBOW');
 await expect(page.locator('.search-results a[href="/zh/wiki/word2vec/"]')).toBeVisible();expect(requests).toEqual([]);
 await input.fill('掩码之外');const retry=page.getByRole('button',{name:'重试正文搜索',exact:true});await expect(retry).toBeEnabled();await retry.click();
 const hit=page.locator('.search-results a[href="/zh/wiki/glove/"]');await expect(hit).toBeVisible();
 // Reuse the now cached shards after quickly changing to an unrelated query.
 await input.fill('不存在的短语甲乙');await input.fill('掩码之外');await expect(hit).toBeVisible();
 await hit.click();await expect(page).toHaveURL(/\/zh\/wiki\/glove\/$/);
 expect(requests.filter(url=>url.endsWith('manifest.json'))).toHaveLength(1);
});
