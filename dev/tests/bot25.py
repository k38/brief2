# 第25章（イプソスの戦い）を自動で遊ぶ単純なbot。python3 bot16.py
import asyncio,sys
from playwright.async_api import async_playwright
PICK="""()=>{const {U}=window.__gal();const rs=U.filter(u=>u.side==='r'&&!u.gone&&!u.done);const r=rs.find(u=>u.kind==='eleph')||rs.find(u=>u.sling)||rs.find(u=>u.id!=='se'&&u.id!=='ly')||rs[0];return r?[r.x,r.y]:null}"""
DEST="""()=>{const {U,S,MAP,F}=window.__gal();if(!S.R)return null;const u=S.sel;const es=U.filter(e=>!e.gone&&e.side==='e');const an=es.find(e=>e.id==='an');let best=null;
 const zt=[];for(let y=0;y<MAP.length;y++)for(let x=0;x<8;x++)if(MAP[y][x]==='t'&&!(U.some(o=>!o.gone&&o!==u&&o.x===x&&o.y===y)))zt.push([x,y]);
 for(const k of S.R.keys()){const [x,y]=k.split(',').map(Number);const d=e=>Math.abs(e.x-x)+Math.abs(e.y-y);const dn=es.length?Math.min(...es.map(d)):9;const adj=es.filter(e=>d(e)===1);
  let s;const elz=U.filter(o=>!o.gone&&o.side==='r'&&o.kind==='eleph'&&o!==u&&MAP[o.y][o.x]==='t').length;
  if(u.kind==='eleph'&&elz<2&&F.turn<5){s=MAP[y][x]==='t'?-50:(zt.length?Math.min(...zt.map(([a,b])=>Math.abs(a-x)+Math.abs(b-y))):0)*3;}
  else if(u.id==='se'||u.id==='ly'){s=(adj.length>1?20:0)+(F.turn<5?(9-y)*2:(an?d(an):0))+(u.hp<10?(dn<=1?30:0):0);}
  else if(u.sling)s=(dn===1?6:dn===2?-3:0)+(an?d(an):0);
  else s=(an?d(an)*2:0)+(adj.length>1?8:0);
  if(!best||s<best.s)best={s,x,y};}return [best.x,best.y]}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':390,'height':760})
    errs=[];pg.on('pageerror',lambda e:(errs.append(str(e)),print('ERR',e,flush=True)))
    await pg.goto('http://localhost:8765/test.html?debug=1');await pg.wait_for_timeout(500)
    await pg.evaluate("localStorage.setItem('alex_v1',JSON.stringify({clear:{},best:{},seen:{ev:{},pp:{},intro:1}}))")
    await pg.reload();await pg.wait_for_timeout(2500)
    await pg.click('#bB');await pg.wait_for_timeout(300);await pg.click('#card button[data-v=b25]')
    async def tile(x,y):
      await pg.evaluate(f"()=>window.__gal().onTile({x},{y})");await pg.wait_for_timeout(450)
    lt=None
    for step in range(700):
      if await pg.is_visible('#dlg.on'):
        await pg.click('#dlg',position={'x':200,'y':300});await pg.wait_for_timeout(60);continue
      if await pg.is_visible('#res.on'):
        await pg.wait_for_timeout(5000);await pg.screenshot(path='/tmp/b25_res.png');print('RES',(await pg.inner_text('#rb')).replace('\n',' '),flush=True);await pg.click('#rgo');continue
      if await pg.is_visible('#chap.on'):
        await pg.click('#chap');await pg.wait_for_timeout(300);continue
      if await pg.is_visible('#card.on'):
        t=await pg.inner_text('#card')
        if 'はじめる' in t:
          await pg.screenshot(path='/tmp/b25_goal.png');await pg.click('#card button');await pg.wait_for_timeout(1500);await pg.add_style_tag(content='#dbgB{display:none!important}');await pg.screenshot(path='/tmp/b25_start.png');continue
        print('END',t.replace('\n',' ')[:200]);await pg.screenshot(path='/tmp/b25_end.png');break
      st=await pg.evaluate("()=>{const g=window.__gal();return [g.S.phase,g.S.mode,g.S.busy,g.F.turn]}")
      if st[3]!=lt:
        lt=st[3];print('T',st[3],await pg.evaluate("()=>window.__gal().U.filter(u=>!u.gone).map(u=>u.id+'@'+u.x+','+u.y+':'+u.hp).join(' ')"),flush=True)
        if st[3]==3:await pg.screenshot(path='/tmp/b25_t3.png')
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
            tg=await pg.evaluate("()=>{const T=window.__gal().S.targets;const t=T.find(e=>e.ridge)||T.sort((a,b)=>a.hp-b.hp)[0];return [t.x,t.y]}");await tile(*tg)
          try: await pg.click('#panel button[data-a=ok]',timeout=2000)
          except Exception:
            print('pila target miss');await pg.click('#panel button[data-a=cancel]',timeout=2000)
          await pg.wait_for_timeout(1500);continue
        if 'atk' in btns:
          await pg.click('#panel button[data-a=atk]');await pg.wait_for_timeout(200)
          if not await pg.query_selector('#panel button[data-a=ok]'):
            tg=await pg.evaluate("()=>{const T=window.__gal().S.targets;const t=T.find(e=>e.ridge)||T.sort((a,b)=>a.hp-b.hp)[0];return [t.x,t.y]}");await tile(*tg)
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
