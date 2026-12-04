const fs=require('fs');
const html=fs.readFileSync('../index.html','utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF;global.PRESETS=PRESETS');
const cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const inPoly=(pts,x,y)=>{let c=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const a=pts[i],b=pts[j];if((a.y>y)!==(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)c=!c;}return c;};
// local coordinates of a world point in a part
const loc=(part,p)=>{const d=[p[0]-part.O[0],p[1]-part.O[1],p[2]-part.O[2]],N=cr(part.U,part.V);return{n:dot(d,N),u:dot(d,part.U),v:dot(d,part.V)};};
const inPlate=(part,p,t,m)=>{const l=loc(part,p);return Math.abs(l.n)<t/2-m&&inPoly(part.outline,l.u,l.v);};
const inSolid=(part,p,t,m)=>{const l=loc(part,p);if(!(Math.abs(l.n)<t/2-m&&inPoly(part.outline,l.u,l.v)))return false;
  for(const h of part.holes)if(inPoly(h,l.u,l.v))return false;return true;};
const world=(part,u,v,n)=>{const N=cr(part.U,part.V);return[0,1,2].map(i=>part.O[i]+u*part.U[i]+v*part.V[i]+n*N[i]);};
let bad=0,n=0;
const bboxW=part=>{let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];const t=3;for(const q of part.outline)for(const s of[-1,1]){const w=world(part,q.x,q.y,s*t/2);for(let i=0;i<3;i++){lo[i]=Math.min(lo[i],w[i]);hi[i]=Math.max(hi[i],w[i]);}}return{lo,hi};};
function sample(part,step,fn){const b=bboxW(part);for(let x=b.lo[0];x<=b.hi[0];x+=step)for(let y=b.lo[1];y<=b.hi[1];y+=step)for(let z=b.lo[2];z<=b.hi[2];z+=step)fn([x+.013,y+.017,z+.011]);}
function run(P,label,{chim=true,dorm=true}={}){
  const g=generate({...P,kerf:0}),t=g.P.t;n++;
  const byName=nm=>g.parts.filter(p=>nm.test(p.name));
  const roofF=byName(/^Roof \((front|low)/)[0]||g.parts.find(p=>p.kind==='roof');
  const roofs=g.parts.filter(p=>p.kind==='roof'),house=g.parts.filter(p=>['wall','front','floor','div','base'].includes(p.kind));
  // 1) chimney: plates never overlap, corner columns always filled
  const ch=g.parts.filter(p=>p.kind==='chim');
  if(chim&&ch.length){
    const plates=ch.filter(p=>/front|back|side/.test(p.name));let ov=0;
    for(const p of plates)sample(p,.45,pt=>{if(!inPlate(p,pt,t,.03))return;let c=0;for(const q of plates)if(inPlate(q,pt,t,.0))c++;if(c>1)ov++;
      for(const r of roofs)if(inSolid(r,pt,t,.03))ov+=1000;});
    if(ov){bad++;console.log('CHIMNEY overlap/interference',label,ov);}
    // gaps: each corner column between the plates must be filled by exactly one plate
    const f=plates.find(p=>/front/.test(p.name)),b=plates.find(p=>/back/.test(p.name));
    const wF=Math.max(...f.outline.map(q=>q.x)),Hf=Math.max(...f.outline.map(q=>q.y)),Hb=Math.max(...b.outline.map(q=>q.y));
    let gap=0;
    for(const[pl,H] of[[f,Hf],[b,Hb]])for(const ux of[0,wF-t])for(let uu=.15;uu<t;uu+=.3)for(let uy=.15;uy<t;uy+=.3)for(let z=.3;z<H-.3;z+=.4){
      const pt=world(pl,ux+uu,z,0);// point in the corner column, at mid-plane offsets
      const pt2=[pt[0],pt[1]+(uy-t/2)*(pl===f?1:1)*1,pt[2]];
      let c=0;for(const q of plates)if(inPlate(q,pt2,t,0))c++;if(c!==1)gap++;}
    if(gap){bad++;console.log('CHIMNEY corner not exactly filled',label,gap);}
  }
  // 2) dormer: plate tabs and roof panels
  const df=g.parts.find(p=>p.name==='Dormer front'),dr=g.parts.filter(p=>p.kind==='droof');
  if(dorm&&df){
    let ov=0,fill=0,tot=0;
    for(const[nm,plate]of[['plate',df]])sample(plate,.45,pt=>{if(!inPlate(plate,pt,t,.04))return;
      for(const r of[...roofs,...dr])if(inSolid(r,pt,t,.02))ov++;});
    if(ov){bad++;console.log('DORMER interference with roof panels',label,ov);}
    // slots of the dormer roof pieces must be full of tab; none of the panel may collide with the main roof surface
    for(const r of dr){let c=0;sample(r,.5,pt=>{if(!inSolid(r,pt,t,.04))return;for(const q of roofs)if(inSolid(q,pt,t,.04))c++;});
      if(c){bad++;console.log('DORMER roof piece inside main roof',label,r.name,c);}
      for(const h of r.holes.filter(h=>h.slot)){const u0=Math.min(...h.map(q=>q.x)),u1=Math.max(...h.map(q=>q.x)),v0=Math.min(...h.map(q=>q.y)),v1=Math.max(...h.map(q=>q.y));
        for(let u=u0+.1;u<u1;u+=.3)for(let v=v0+.1;v<v1;v+=.3)for(const nn of[-t/2+.1,0,t/2-.1]){tot++;if(inPlate(df,world(r,u,v,nn),t,0))fill++;}}}
    if(tot&&fill/tot<.97){bad++;console.log('DORMER roof piece slots not filled by tabs',label,(fill/tot).toFixed(3));}
  }
}

const base={...DEF,...PRESETS.balcony};
for(const t of[3,4,5]){
const g=generate({...base,t,kerf:0});
const df=g.parts.find(p=>p.name==='Dormer front'),dr=g.parts.filter(p=>p.kind==='droof');
for(const r of dr){for(const h of r.holes.filter(h=>h.slot)){
 const u0=Math.min(...h.map(q=>q.x)),u1=Math.max(...h.map(q=>q.x)),v0=Math.min(...h.map(q=>q.y)),v1=Math.max(...h.map(q=>q.y));
 let f=0,tt=0,minV=1e9,maxV=-1e9;
 for(let u=u0+.1;u<u1;u+=.3)for(let v=v0+.1;v<v1;v+=.3)for(const nn of[-t/2+.1,0,t/2-.1]){tt++;if(inPlate(df,world(r,u,v,nn),t,0))f++;else{minV=Math.min(minV,v);maxV=Math.max(maxV,v);}}
 console.log('t',t,r.name,'slot u',u0.toFixed(2),u1.toFixed(2),'v',v0.toFixed(2),v1.toFixed(2),'fill',(f/tt).toFixed(3),'unfilled v',minV.toFixed(2),maxV.toFixed(2));}}
}
