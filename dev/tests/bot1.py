# 第1章（カイロネイア）を自動で遊ぶ単純なbot。python3 bot1.py [feint=1|0]
import asyncio,sys
from playwright.async_api import async_playwright
FEINT=(sys.argv[1] if len(sys.argv)>1 else '1')=='1'
PICK="""()=>{const {U}=window.__gal();const r=U.find(u=>u.side==='r'&&!u.gone&&!u.done);return r?[r.x,r.y]:null}"""
DEST="""(feint)=>{const {U,S,F}=window.__gal();if(!S.R)return null;const u=S.sel;const es=U.filter(e=>!e.gone&&e.side==='e');let best=null;
 const sb=es.find(e=>e.id==='sb');const cav=u.kind==='acav'||u.kind==='mcav';
 if(u.id==='phil'&&feint&&!F.feinted)return [u.x,u.y];
 const early=feint&&!F.turned;
 const near=sb?U.filter(o=>o.side==='r'&&!o.gone&&o!==u&&Math.abs(o.x-sb.x)+Math.abs(o.y-sb.y)===1).length:0;
 const goSB=sb&&(near>=1||!sb.shield)&&(u.id!=='cae'||near>=2||!sb.shield);const weak=u.hp<=u.mhp*.45;
 for(const k of S.R.keys()){const [x,y]=k.split(',').map(Number);let s;
  const tg=goSB?[sb]:es.filter(e=>e!==sb);const d=tg.length?Math.min(...tg.map(e=>Math.abs(e.x-x)+Math.abs(e.y-y))):9;
  const dsb=sb?Math.abs(sb.x-x)+Math.abs(sb.y-y):9;
  s=d===0?99:d;if(!goSB&&dsb===1)s+=6;if(weak){const de=Math.min(...es.map(e=>Math.abs(e.x-x)+Math.abs(e.y-y)));s=de<=2?20-de:y>6?0:1;}if(early)s=Math.abs(y-6)+(Math.min(...es.map(e=>Math.abs(e.x-x)+Math.abs(e.y-y)))<=2?5:0);
  if(!best||s<best.s)best={s,x,y};}return [best.x,best.y]}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=await b.new_page(viewport={'width':390,'height':760})
    errs=[];pg.on('pageerror',lambda e:(errs.append(str(e)),print('ERR',e,flush=True)))
    await pg.goto('http://localhost:8765/test.html?debug=1');await pg.wait_for_timeout(500)
    await pg.evaluate("localStorage.setItem('alex_v1',JSON.stringify({clear:{},best:{},seen:{ev:{},pp:{},intro:1}}))")
    await pg.reload();await pg.wait_for_timeout(2500)
    await pg.click('#bB');await pg.wait_for_timeout(300);await pg.click('#card button[data-v=b1]')
    async def tile(x,y):
      xy=await pg.evaluate(f"()=>{{const g=window.__gal();return g.scr(g.wp({x},{y}))}}")
      await pg.mouse.click(xy[0],xy[1]-4);await pg.wait_for_timeout(450)
    for step in range(int(sys.argv[2]) if len(sys.argv)>2 else 900):
      if await pg.is_visible('#dlg.on'):
        await pg.click('#dlg',position={'x':200,'y':300});await pg.wait_for_timeout(60);continue
      if await pg.is_visible('#res.on'):
        await pg.wait_for_timeout(5000);await pg.screenshot(path='/tmp/b1_res.png');print('RES',(await pg.inner_text('#rb')).replace('\n',' '),flush=True);await pg.click('#rgo');continue
      if await pg.is_visible('#chap.on'):
        await pg.click('#chap');await pg.wait_for_timeout(300);continue
      if await pg.is_visible('#card.on'):
        t=await pg.inner_text('#card')
        if 'はじめる' in t:
          await pg.screenshot(path='/tmp/b1_goal.png');await pg.click('#card button');await pg.wait_for_timeout(1500);await pg.add_style_tag(content='#dbgB{display:none!important}');await pg.screenshot(path='/tmp/b1_start.png');continue
        print('END',t.replace('\n',' ')[:300]);await pg.screenshot(path='/tmp/b1_end.png');break
      st=await pg.evaluate("()=>{const g=window.__gal();return [g.S.phase,g.S.mode,g.S.busy,g.F.turn]}")
      if st[3]!=getattr(main,'lt',None):
        main.lt=st[3];print('T',st[3],await pg.evaluate("()=>window.__gal().U.filter(u=>!u.gone).map(u=>u.id+'@'+u.x+','+u.y+':'+u.hp).join(' ')"),flush=True)
        if st[3]==2:await pg.screenshot(path='/tmp/b1_t2.png')
      if step%40==0:print('S',step,st,flush=True)
      if st[0]!='p' or st[2]: await pg.wait_for_timeout(400);continue
      if st[1]=='idle':
        r=await pg.evaluate(PICK)
        if not r:
          if await pg.is_enabled('#end'):
            try: await pg.click('#end',timeout=1500)
            except Exception: pass
          else: await pg.wait_for_timeout(500)
          continue
        await tile(*r)
        if step>9999:print('pick',r,await pg.evaluate("()=>{const g=window.__gal();return [g.S.mode,g.S.sel&&g.S.sel.id,g.scr(g.wp(%d,%d))]}"%tuple(r)),flush=True)
        d=await pg.evaluate(DEST,FEINT)
        if d: await tile(*d)
        await pg.wait_for_timeout(700)
        continue
      if st[1]=='act':
        btns=await pg.eval_on_selector_all('#panel button','b=>b.map(x=>x.dataset.a)')
        if FEINT and 'feint' in btns:
          await pg.click('#panel button[data-a=feint]');await pg.wait_for_timeout(2500);await pg.screenshot(path='/tmp/b1_feint.png');continue
        weak=await pg.evaluate('()=>{const u=window.__gal().S.sel;return u.hp<=u.mhp*.45}')
        if 'atk' in btns and not weak:
          await pg.click('#panel button[data-a=atk]');await pg.wait_for_timeout(200)
          ok=await pg.query_selector('#panel button[data-a=ok]')
          if not ok:
            tg=await pg.evaluate("()=>{const T=window.__gal().S.targets;const t=T.find(e=>e.id==='sb'&&(!e.shield||e.hp<=12))||T.filter(e=>e.id!=='sb').sort((a,b)=>a.hp-b.hp)[0]||T[0];return [t.x,t.y]}");await tile(*tg)
          await pg.click('#panel button[data-a=ok]');await pg.wait_for_timeout(1500)
        elif 'wait' in btns:
          await pg.click('#panel button[data-a=wait]');await pg.wait_for_timeout(300)
        else:
          print('no buttons',btns);await pg.wait_for_timeout(300)
      elif st[1]=='sel':
        await pg.click('#panel button[data-a=cancel]');await pg.wait_for_timeout(300)
      else: await pg.wait_for_timeout(300)
    print('errs',errs[:3])
    await b.close()
asyncio.run(main())
