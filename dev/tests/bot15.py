# 第15章（ヒュダスペス川）を自動で遊ぶ単純なbot。python3 bot15.py
import asyncio,sys
from playwright.async_api import async_playwright
PICK="""()=>{const {U}=window.__gal();const rs=U.filter(u=>u.side==='r'&&!u.gone&&!u.done);const r=rs.find(u=>u.sling)||rs.find(u=>u.antiEle)||rs.find(u=>u.kind==='phal')||rs[0];return r?[r.x,r.y]:null}"""
DEST="""()=>{const {U,S,MAP,F}=window.__gal();if(!S.R)return null;const u=S.sel;const es=U.filter(e=>!e.gone&&e.side==='e');const cav=['mcav','acav'].includes(u.kind);let best=null;
 for(const k of S.R.keys()){const [x,y]=k.split(',').map(Number);const d=e=>Math.abs(e.x-x)+Math.abs(e.y-y);const dn=Math.min(...es.map(d));
  const al=U.filter(o=>o.side==='r'&&!o.gone&&o!==u&&Math.abs(o.x-x)+Math.abs(o.y-y)===1).length;let s;
  if(u.sling){const el=es.filter(e=>e.kind==='eleph'&&d(e)===2);s=(u.pila>0&&el.length?-10:dn===2?0:dn===1?8:dn)-al*.3;}
  else{const adj=es.filter(e=>d(e)===1);const good=adj.filter(e=>cav?e.kind!=='eleph':true);
   if(good.length){const t=good.find(e=>e.ridge&&!cav)||good.sort((a,b)=>a.hp-b.hp)[0];s=-20+t.hp*.4-al*1.5+(u.hp<u.mhp*.3?30:0);}
   else{const tg=es.filter(e=>cav?e.kind!=='eleph':true);const dt=tg.length?Math.min(...tg.map(d)):dn;s=dt+(cav&&es.some(e=>e.kind==='eleph'&&d(e)===1)?6:0)-al*.5;}}
  if(u.ld){const th=es.filter(e=>d(e)<=2).length;s+=th*6+(F.turn<4&&y<6?20:0);}
  if(!best||s<best.s)best={s,x,y};}return [best.x,best.y]}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':390,'height':760})
    errs=[];pg.on('pageerror',lambda e:(errs.append(str(e)),print('ERR',e,flush=True)))
    await pg.goto('http://localhost:8765/test.html?debug=1');await pg.wait_for_timeout(500)
    await pg.evaluate("localStorage.setItem('alex_v1',JSON.stringify({clear:{},best:{},seen:{ev:{},pp:{},intro:1}}))")
    await pg.reload();await pg.wait_for_timeout(2500)
    await pg.click('#bB');await pg.wait_for_timeout(300);await pg.click('#card button[data-v=b15]')
    async def tile(x,y):
      await pg.evaluate(f"()=>window.__gal().onTile({x},{y})");await pg.wait_for_timeout(450)
    lt=None
    for step in range(700):
      if await pg.is_visible('#dlg.on'):
        await pg.click('#dlg',position={'x':200,'y':300});await pg.wait_for_timeout(60);continue
      if await pg.is_visible('#res.on'):
        await pg.wait_for_timeout(5000);await pg.screenshot(path='/tmp/b15_res.png');print('RES',(await pg.inner_text('#rb')).replace('\n',' '),flush=True);await pg.click('#rgo');continue
      if await pg.is_visible('#chap.on'):
        await pg.click('#chap');await pg.wait_for_timeout(300);continue
      if await pg.is_visible('#card.on'):
        t=await pg.inner_text('#card')
        if 'はじめる' in t:
          await pg.screenshot(path='/tmp/b15_goal.png');await pg.click('#card button');await pg.wait_for_timeout(1500);await pg.add_style_tag(content='#dbgB{display:none!important}');await pg.screenshot(path='/tmp/b15_start.png');continue
        print('END',t.replace('\n',' ')[:200]);await pg.screenshot(path='/tmp/b15_end.png');break
      st=await pg.evaluate("()=>{const g=window.__gal();return [g.S.phase,g.S.mode,g.S.busy,g.F.turn]}")
      if st[3]!=lt:
        lt=st[3];print('T',st[3],await pg.evaluate("()=>window.__gal().U.filter(u=>!u.gone).map(u=>u.id+'@'+u.x+','+u.y+':'+u.hp).join(' ')"),flush=True)
        if st[3]==3:await pg.screenshot(path='/tmp/b15_t3.png')
      if st[0]!='p' or st[2]: await pg.wait_for_timeout(400);continue
      if st[1]=='idle':
        r=await pg.evaluate(PICK)
        if not r:
          if await pg.is_enabled('#end'):
            try: await pg.click('#end',timeout=1500)
            except Exception: pass
          else: await pg.wait_for_timeout(500)
          continue
        await tile(*r);d=await pg.evaluate(DEST)
        if d: await tile(*d)
        await pg.wait_for_timeout(700);continue
      if st[1]=='act':
        btns=await pg.eval_on_selector_all('#panel button','b=>b.map(x=>x.dataset.a)')
        if 'pila' in btns:
          await pg.click('#panel button[data-a=pila]');await pg.wait_for_timeout(200)
          if not await pg.query_selector('#panel button[data-a=ok]'):
            tg=await pg.evaluate("()=>{const T=window.__gal().S.targets;const t=T.filter(e=>e.kind==='eleph').sort((a,b)=>a.hp-b.hp)[0]||T[0];return [t.x,t.y]}");await tile(*tg)
          try: await pg.click('#panel button[data-a=ok]',timeout=2000)
          except Exception:
            print('pila target miss');await pg.click('#panel button[data-a=cancel]',timeout=2000)
          await pg.wait_for_timeout(1500);continue
        if 'atk' in btns:
          await pg.click('#panel button[data-a=atk]');await pg.wait_for_timeout(200)
          if not await pg.query_selector('#panel button[data-a=ok]'):
            tg=await pg.evaluate("()=>{const T=window.__gal().S.targets;const sl=window.__gal().S.sel;const cv=['mcav','acav'].includes(sl.kind);const t=T.filter(e=>!cv||e.kind!=='eleph').sort((a,b)=>a.hp-b.hp)[0]||T[0];return [t.x,t.y]}");await tile(*tg)
          try: await pg.click('#panel button[data-a=ok]',timeout=2000)
          except Exception:
            print('atk target miss',await pg.evaluate("()=>window.__gal().S.mode"));
            try: await pg.click('#panel button[data-a=cancel]',timeout=2000)
            except Exception: pass
          await pg.wait_for_timeout(1500);continue
        if 'stake' in btns:
          await pg.click('#panel button[data-a=stake]');await pg.wait_for_timeout(1500);continue
        if 'wait' in btns: await pg.click('#panel button[data-a=wait]');await pg.wait_for_timeout(300)
        continue
      if st[1]=='sel':
        await pg.click('#panel button[data-a=cancel]');await pg.wait_for_timeout(300);continue
      await pg.wait_for_timeout(300)
    print('errs',errs[:3]);await b.close()
asyncio.run(main())
