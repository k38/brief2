import asyncio,json,sys
from playwright.async_api import async_playwright
# usage: story.py chapterIndex maxSteps shots(comma)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':390,'height':760})
    pg.on('pageerror',lambda e:print('ERR',e,flush=True))
    await pg.goto('http://localhost:8765/test.html?debug=1');await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>localStorage.removeItem('alex_v1')")
    await pg.reload();await pg.wait_for_timeout(2000)
    await pg.click('#bB');await pg.wait_for_timeout(500)
    await pg.click(f'button[data-v=c{sys.argv[1]}]');await pg.wait_for_timeout(3500)
    shots=sys.argv[3].split(',') if len(sys.argv)>3 else []
    last=None
    for i in range(int(sys.argv[2])):
      if await pg.locator('#wk.on').count():
        print(i,'-- work',flush=True)
        await pg.screenshot(path=f'/tmp/st_work_{i}.png')
        for k in range(30):
          if not await pg.locator('#wk.on').count():break
          if await pg.locator('#wk .opt[data-v=ok]').count():
            if k==0 and await pg.locator('#wk .opt:not([data-v=ok])').count():
              await pg.locator('#wk .opt:not([data-v=ok])').first.click();await pg.wait_for_timeout(1500);await pg.screenshot(path=f'/tmp/st_wrong_{i}.png');await pg.locator('#wk .wkgo').click();await pg.wait_for_timeout(400)
            await pg.locator('#wk .opt[data-v=ok]').click();await pg.wait_for_timeout(3500);continue
          if await pg.locator('#wk .gauge').count() and not await pg.locator('#wk .wkgo[disabled]').count():
            await pg.evaluate("()=>new Promise(r=>{const f=()=>{const u=document.querySelector('#wk u');if(!u){r();return;}if(parseFloat(u.style.left)>86){document.querySelector('#wk .wkgo').click();r();}else requestAnimationFrame(f);};f();})")
            await pg.wait_for_timeout(1500);await pg.screenshot(path=f'/tmp/st_gauge_{i}.png');continue
          if await pg.locator('#wk .wkgo:not([disabled])').count():
            await pg.screenshot(path=f'/tmp/st_wk_{i}_{k}.png')
            await pg.locator('#wk .wkgo').click();await pg.wait_for_timeout(1500);continue
          await pg.wait_for_timeout(800)
        continue
      if await pg.locator('#card.on').count():
        t=await pg.evaluate("()=>document.querySelector('#card').innerText");print(i,'-- card',t.replace('\n',' | ')[:200]);await pg.screenshot(path=f'/tmp/st_card_{i}.png');break
      if await pg.locator('#battle.on').count():print(i,'-- battle');await pg.screenshot(path=f'/tmp/st_battle_{i}.png');break
      r=await pg.evaluate("()=>[document.querySelector('#dnm').hidden?'':document.querySelector('#dnm').textContent,document.querySelector('#dtx').textContent.slice(0,40),window.__bgm.want,window.__gal().cur&&0]")
      if r!=last:print(i,r,flush=True);last=r
      if str(i) in shots:await pg.wait_for_timeout(3500);await pg.screenshot(path=f'/tmp/st_{sys.argv[1]}_{i}.png')
      await pg.mouse.click(200,650);await pg.wait_for_timeout(250);await pg.mouse.click(200,650);await pg.wait_for_timeout(1200)
    await b.close()
asyncio.run(main())
