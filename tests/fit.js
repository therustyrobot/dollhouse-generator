const fs=require('fs');const html=fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF');
const cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
// sample a vertical slab (x in [x0,x1], y in [y0,y1], z in [z0,z1]); count samples inside the plate (|n|<=t/2) that fall outside the slot rectangle in plate (u,v)
function slabVsSlot(part,slot,slab,t,k){
  const N=cr(part.U,part.V);const xs=slot.map(q=>q.x),ys=slot.map(q=>q.y);
  const u0=Math.min(...xs)-k/2,u1=Math.max(...xs)+k/2,v0=Math.min(...ys)-k/2,v1=Math.max(...ys)+k/2;   // effective cut = drawn slot grown by kerf/2
  let inside=0,out=0,maxOut=0;const n=14;
  for(let i=0;i<=n;i++)for(let j=0;j<=n;j++)for(let l=0;l<=n;l++){
    const p=[slab.x0+(slab.x1-slab.x0)*i/n,slab.y0+(slab.y1-slab.y0)*j/n,slab.z0+(slab.z1-slab.z0)*l/n];
    const d=[p[0]-part.O[0],p[1]-part.O[1],p[2]-part.O[2]];
    const nn=dot(d,N);if(Math.abs(nn)>t/2+1e-9)continue;
    const u=dot(d,part.U),v=dot(d,part.V);inside++;
    const ex=Math.max(u0-u,u-u1,v0-v,v-v1,0);if(ex>1e-6){out++;maxOut=Math.max(maxOut,ex);}}
  return{inside,out,maxOut};}
let bad=0,n=0;
// 1) eave tabs through the roof when both gable ends are open
for(const gable of['front','side'])for(const pitch of[15,25,38,50,70])for(const ovE of[0,12]){
  const P={...DEF,gable,pitch,ovE,openF:gable==='front',openB:gable==='front',openL:gable==='side',openR:gable==='side',roof:'gable',N:2,rooms:1};
  const g=generate(P),t=g.P.t,k=g.P.kerf,E=g.E;
  for(const roof of g.parts.filter(p=>p.kind==='roof')){
    for(const slot of roof.holes.filter(h=>h.slot)){
      // slab = tab volume of the wall that the slot sits on: find the wall whose mid-plane crosses the slot centre
      const cu=slot.reduce((a,q)=>a+q.x,0)/4,cv=slot.reduce((a,q)=>a+q.y,0)/4;
      const c=[0,1,2].map(i=>roof.O[i]+cu*roof.U[i]+cv*roof.V[i]);
      const wall=g.parts.filter(p=>p.kind==='wall'||p.kind==='front').find(w=>{const Nw=cr(w.U,w.V);return Math.abs(dot([c[0]-w.O[0],c[1]-w.O[1],c[2]-w.O[2]],Nw))<0.3;});
      if(!wall){console.log('no wall for slot');bad++;continue;}
      const xs=slot.map(q=>q.x),us=[Math.min(...xs),Math.max(...xs)];
      // world extents of the tab: along the wall (u), across its thickness, z from E to E+tab height
      const Nw=cr(wall.U,wall.V);const half=t/2;
      const along=[0,1,2].map(i=>wall.U[i]);
      const p0=[0,1,2].map(i=>roof.O[i]+us[0]*roof.U[i]),p1=[0,1,2].map(i=>roof.O[i]+us[1]*roof.U[i]);
      const lo=[Math.min(p0[0],p1[0]),Math.min(p0[1],p1[1])],hi=[Math.max(p0[0],p1[0]),Math.max(p0[1],p1[1])];
      // thickness extents around the wall mid-plane
      const wc=[wall.O[0],wall.O[1]];const slab={x0:lo[0],x1:hi[0],y0:lo[1],y1:hi[1],z0:E,z1:E+t*(1+Math.sin(g.P.pitch*Math.PI/180))/Math.cos(g.P.pitch*Math.PI/180)};
      if(Math.abs(Nw[0])>.5){slab.x0=wall.O[0]-half;slab.x1=wall.O[0]+half;}else{slab.y0=wall.O[1]-half;slab.y1=wall.O[1]+half;}
      const r=slabVsSlot(roof,slot,slab,t,k);n++;
      if(r.out){bad++;console.log('EAVE slot too small',gable,pitch,ovE,roof.name,'outside samples',r.out,'/',r.inside,'max',r.maxOut.toFixed(3));}
      // also: slot must lie inside the panel with at least 0.5mm of edge left
      const vs=slot.map(q=>q.y),us2=slot.map(q=>q.x);const len=Math.max(...roof.outline.map(q=>q.y));
      if(Math.min(...vs)<0.5||Math.max(...vs)>len-0.5){bad++;console.log('EAVE slot too near panel edge',gable,pitch,ovE,Math.min(...vs).toFixed(2),Math.max(...vs).toFixed(2),len.toFixed(2));}}}}
// 2) porch posts through the porch roof
for(const pPitch of[4,8,14,25,40])for(const pDepth of[30,55,120]){
  const g=generate({...DEF,openF:false,porch:true,pPitch,pDepth,N:2}),t=g.P.t,k=g.P.kerf;
  const roof=g.parts.find(p=>p.name==='Porch roof');if(!roof){console.log('no porch roof',pPitch,pDepth);bad++;continue;}
  const posts=g.parts.filter(p=>/Porch post/.test(p.name));
  roof.holes.forEach((slot,i)=>{const post=posts[i];
    const hs=post.outline.map(q=>q.y),top=Math.max(...hs);   // top of post tab in post-local z
    const xs=post.outline.map(q=>q.x);const tabHalf=slot.map(q=>q.x);
    const ptab=[roof.O[0]+Math.min(...slot.map(q=>q.x))*roof.U[0],roof.O[0]+Math.max(...slot.map(q=>q.x))*roof.U[0]];
    // post volume above its shoulder: x in slot u-range, y across post thickness around post.O[1], z from shoulder to top
    let shoulder=null;{ // shoulder = height of the highest full-width point = Hp
      const ys=post.outline.map(q=>q.y).filter(v=>v<top-1e-6);shoulder=Math.max(...ys);}
    const slab={x0:Math.min(...ptab),x1:Math.max(...ptab),y0:post.O[1]-t/2,y1:post.O[1]+t/2,z0:shoulder,z1:top};
    // the post tab must reach through the plate: top above plate top at the wall-side edge, and the shoulder must not dip into the plate
    const r=slabVsSlot(roof,slot,slab,t,k);n++;
    if(r.out){bad++;console.log('PORCH post tab outside slot',pPitch,pDepth,'samples',r.out,'/',r.inside,'max',r.maxOut.toFixed(3));}
    // shoulder clearance: plate underside at post outer face should be >= shoulder (no interference)
    const al=pPitch*Math.PI/180,Nr=cr(roof.U,roof.V);
    const pOut=[post.O[0],post.O[1]-(t/2),shoulder];  // outer face is toward -y (q outward = -y)
    const dd=[pOut[0]-roof.O[0],pOut[1]-roof.O[1],pOut[2]-roof.O[2]];
    const nn=dot(dd,Nr);const sgn=Nr[2]>0?1:-1;           // signed distance of shoulder point from plate mid-plane, + is above
    const under=nn*sgn;
    if(under>-t/2+1e-3){bad++;console.log('PORCH shoulder pokes into plate',pPitch,pDepth,'dist from mid-plane',under.toFixed(3),'need <=',(-t/2).toFixed(3));}
    // and the tab must clear the top face on the wall side
    const pIn=[post.O[0],post.O[1]+(t/2),top];const d2=[pIn[0]-roof.O[0],pIn[1]-roof.O[1],pIn[2]-roof.O[2]];
    const over=dot(d2,Nr)*sgn;if(over<t/2-0.35){bad++;console.log('PORCH tab does not clear plate top',pPitch,pDepth,over.toFixed(3),'need >=',(t/2-.35).toFixed(3));}
  });}
console.log('fit checks',n,'problems',bad);
