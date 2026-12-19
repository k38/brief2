const topo=require('world-atlas/land-50m.json'),tc=require('topojson-client');
let land=tc.feature(topo,topo.objects.land);if(land.features)land=land.features[0];
const B={x0:18,x1:78,y0:22,y1:46};
function clip(ring){const edges=[[p=>p[0]>=B.x0,(a,b)=>{const t=(B.x0-a[0])/(b[0]-a[0]);return [B.x0,a[1]+t*(b[1]-a[1])]}],[p=>p[0]<=B.x1,(a,b)=>{const t=(B.x1-a[0])/(b[0]-a[0]);return [B.x1,a[1]+t*(b[1]-a[1])]}],[p=>p[1]>=B.y0,(a,b)=>{const t=(B.y0-a[1])/(b[1]-a[1]);return [a[0]+t*(b[0]-a[0]),B.y0]}],[p=>p[1]<=B.y1,(a,b)=>{const t=(B.y1-a[1])/(b[1]-a[1]);return [a[0]+t*(b[0]-a[0]),B.y1]}]];
 let out=ring;for(const [ins,isx] of edges){const inp=out;out=[];if(!inp.length)break;let S=inp[inp.length-1];for(const E of inp){if(ins(E)){if(!ins(S))out.push(isx(S,E));out.push(E)}else if(ins(S))out.push(isx(S,E));S=E}}return out}
const rings=[],holes=[];
function simp(r,out){const s=[];let last=null;for(const p of r){if(!last||Math.hypot(p[0]-last[0],p[1]-last[1])>0.05){s.push([+p[0].toFixed(2),+p[1].toFixed(2)]);last=p}}
 if(s.length>=4){let a=0;for(let i=0;i<s.length;i++){const p=s[i],q=s[(i+1)%s.length];a+=p[0]*q[1]-q[0]*p[1]}if(Math.abs(a)>0.02)out.push(s)}}
for(const poly of land.geometry.coordinates){for(const h of poly.slice(1)){const r=clip(h);if(r.length>=4)simp(r,holes);}const r=clip(poly[0]);if(r.length<4)continue;
 const s=[];let last=null;for(const p of r){if(!last||Math.hypot(p[0]-last[0],p[1]-last[1])>0.05){s.push([+p[0].toFixed(2),+p[1].toFixed(2)]);last=p}}
 if(s.length>=4){let a=0;for(let i=0;i<s.length;i++){const p=s[i],q=s[(i+1)%s.length];a+=p[0]*q[1]-q[0]*p[1]}if(Math.abs(a)>0.02)rings.push(s)}}
const enc=a=>a.map(r=>r.map(p=>p[0]+' '+p[1]).join(',')).join('|');const str=enc(rings)+'#'+enc(holes);
require('fs').writeFileSync('land.txt',str);console.log(rings.length,rings.map(r=>r.length),str.length);
