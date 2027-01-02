import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
for(const [name,browserType] of [['chromium',chromium],['webkit',webkit]]){
 const browser=await browserType.launch();const page=await browser.newPage({viewport:{width:390,height:844}});
 try{
  await page.goto('http://127.0.0.1:8000/world-languages.html');
  await page.locator('#all-language-query').waitFor({state:'visible'});
  await page.waitForFunction(()=>!document.querySelector('#all-language-query').disabled);
  assert.match(await page.locator('#all-language-status').innerText(),/7863/);
  assert.equal(await page.locator('#all-language-results li').count(),30);
  assert.equal(await page.locator('#all-language-individual').innerText(),'7801');
  await page.locator('#all-language-type').selectOption('macro');
  assert.match(await page.locator('#all-language-status').innerText(),/62 \/ 7863/);
  await page.locator('#all-language-clear').click();
  await page.locator('#all-language-query').fill('Chechen');
  assert.ok((await page.locator('#all-language-results').innerText()).includes('ISO che'));
  await page.locator('#all-language-clear').click();await page.locator('#all-language-next').click();
  assert.match(await page.locator('#all-language-status').innerText(),/2 \/ /);
  assert.equal(await page.locator('#all-language-results').evaluate(el=>el.start),31);
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth+2);
  assert.equal(overflow,false);
  console.log(name+' world language catalog mobile search, filter and pagination: PASS');
 }finally{await browser.close();}
}
