import asyncio,json
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':390,'height':760})
    pg.on('pageerror',lambda e:print('ERR',e,flush=True))
    await pg.goto('http://localhost:8765/test.html');await pg.wait_for_timeout(800)
    await pg.evaluate("()=>localStorage.setItem('alex_v1',JSON.stringify({clear:{chaer:true},best:{},seen:{ev:{},pp:{},intro:1}}))")
    await pg.reload();await pg.wait_for_timeout(2500)
    await pg.click('#bR');await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/r_rel1.png')
    await pg.click('.chips button[data-c="0"]');await pg.wait_for_timeout(600);await pg.screenshot(path='/tmp/r_rel0.png')
    await pg.click('.chips button[data-c="0"]')
    await pg.locator('.lb').first.click();await pg.wait_for_timeout(500);await pg.screenshot(path='/tmp/r_lab.png')
    await pg.click('.rsx');await pg.click('#rec .tabs button[data-t=ev]');await pg.wait_for_timeout(6000);await pg.screenshot(path='/tmp/r_ev.png')
    await pg.locator('.evr').nth(2).click();await pg.wait_for_timeout(1500);await pg.screenshot(path='/tmp/r_ev1.png')
    await b.close()
asyncio.run(main())
