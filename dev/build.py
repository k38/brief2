import os
H=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(H,'src.html'),encoding='utf-8').read()
land=open(os.path.join(H,'geo','land.txt'),encoding='utf-8').read()
out=s.replace('%%LAND%%',land)
open(os.path.join(H,'index.html'),'w',encoding='utf-8').write(out)
open(os.path.join(H,'test.html'),'w',encoding='utf-8').write(out.replace('resize();\nsetTimeout','window.__gal=()=>({U,F,S,scr,wp,TW,camS,SC,cur,render,onTile,MAP});window.__works=WORKS;window.__bgm=BGM;window.__fin=()=>{camGen++;TW.length=0;const c=cur.pose?cur.pose(curVar):cur.cam;camS.t.set(c[0],c[1],c[2]);camS.p.set(c[0]+c[3],c[1]+c[4],c[2]+c[5]);cur.hideLbl=false;};window.__show=show;window.__win=win;window.__lose=lose;resize();\nsetTimeout').replace('https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js','three.local.js'))
js=out.split('<script>')[1].split('</script>')[0];open('/tmp/g.js','w').write(js)
