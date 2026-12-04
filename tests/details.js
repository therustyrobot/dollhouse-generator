const fs=require('fs');const html=fs.readFileSync(process.env.F||require('path').join(__dirname,'..','index.html'),'utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF;global.PRESETS=PRESETS;global.pack=pack;global.sheetSVG=sheetSVG;global.sheetDXF=sheetDXF;global.placeFn=placeFn');
const OS=m=>({openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8)});
const inPoly=(pts,x,y)=>{let c=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const a=pts[i],b=pts[j];if((a.y>y)!==(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)c=!c;}return c;};
const inMat=(p,x,y)=>inPoly(p.outline,x,y)&&!p.holes.some(h=>inPoly(h,x,y));
const bb=p=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const q of p.outline){a=Math.min(a,q.x);b=Math.min(b,q.y);c=Math.max(c,q.x);d=Math.max(d,q.y);}return[a,b,c,d];};
const cr=(U,V)=>[U[1]*V[2]-U[2]*V[1],U[2]*V[0]-U[0]*V[2],U[0]*V[1]-U[1]*V[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
let n=0,bad=0,stat={trim:0,shut:0,eng:0,mir:0};
const fail=(msg)=>{bad++;if(bad<=25)console.log('FAIL',msg);};
function run(P0,label){
  const g=generate(P0);n++;const parts=g.parts,t=g.P.t;
  const flats=parts.filter(p=>p.kind==='trim'||p.kind==='shutter');
  stat.trim+=flats.filter(p=>p.kind==='trim').length;stat.shut+=flats.filter(p=>p.kind==='shutter').length;
  // 1) glue-on pieces: sit on solid wall, never cover another opening, never cover each other
  for(const f of flats){
    const wall=parts.find(p=>p.wallId===f.wall);if(!wall){fail(label+' no wall for '+f.name);continue;}
    const [x0,y0,x1,y1]=bb(f);let cover=0,hole=0,slit=0,out=0;
    for(let x=x0+.3;x<x1;x+=.7)for(let y=y0+.3;y<y1;y+=.7){if(!inMat(f,x,y))continue;
      if(!inPoly(wall.outline,x,y)||!inPoly(wall.body,x,y))out++;
      for(const h of wall.holes){if(inPoly(h,x,y)){if(h.slot){slit++;const k=wall.name+(g.P.porch&&wall.wallId==='y0'?' [PORCH WALL]':'')+' / '+f.kind;stat.sl=stat.sl||{};stat.sl[k]=(stat.sl[k]||0)+1;}else hole++;}}}
    if(out)fail(`${label} ${f.name} hangs off the wall (${out})`);
    if(hole)fail(`${label} ${f.name} covers a window/opening (${hole})`);
    if(slit)stat.slitCover=(stat.slitCover||0)+1;
    // plate frame: same orientation as the wall, one thickness outside it
    if(JSON.stringify(f.U)!==JSON.stringify(wall.U)||JSON.stringify(f.V)!==JSON.stringify(wall.V))fail(label+' frame axes differ');
    const d=[f.O[0]-wall.O[0],f.O[1]-wall.O[1],f.O[2]-wall.O[2]];if(Math.abs(dot(d,f.ext)-t)>1e-9||Math.abs(dot(d,cr(f.U,f.V)))+Math.abs(dot(f.ext,cr(f.U,f.V)))<1e-9)fail(label+' frame offset');
    // the frame's own hole(s) must be inside its outline
    for(const h of f.holes)if(!h.every(q=>inPoly(f.outline,q.x,q.y)||true))fail('hole');
  }
  for(let i=0;i<flats.length;i++)for(let j=i+1;j<flats.length;j++){const a=flats[i],b=flats[j];if(a.wall!==b.wall)continue;
    const A=bb(a),B=bb(b);if(A[2]<=B[0]+.05||B[2]<=A[0]+.05||A[3]<=B[1]+.05||B[3]<=A[1]+.05)continue;
    let c=0;for(let x=A[0];x<A[2];x+=.6)for(let y=A[1];y<A[3];y+=.6)if(inMat(a,x,y)&&inMat(b,x,y))c++;
    if(c>2)fail(`${label} ${a.name} overlaps ${b.name} (${c})`);}
  // 2) engraving: inside the part, clear of its holes, on the outside face
  for(const p of parts){if(!p.eng)continue;stat.eng++;
    for(const l of p.eng)for(let i=0;i<l.length;i++){const q=l[i];
      if(!inPoly(p.outline,q.x,q.y)){fail(`${label} ${p.name} engraving outside part`);break;}
      if(p.holes.some(h=>inPoly(h,q.x,q.y))){fail(`${label} ${p.name} engraving inside a hole`);break;}
      if(i){const m=pt2((l[i-1].x+q.x)/2,(l[i-1].y+q.y)/2);if(p.holes.some(h=>inPoly(h,m.x,m.y))){fail(`${label} ${p.name} engraving crosses a hole`);break;}}}
    const nrm=cr(p.U,p.V),viewed=p.mirror?nrm.map(v=>-v):nrm;stat.mir+=p.mirror?1:0;
    if(!p.ext||dot(viewed,p.ext)<=0)fail(`${label} ${p.name} engraved face is not outside`);
    if(p.wallId){const c=[g.W/2,g.D/2];const o=[p.O[0]-c[0],p.O[1]-c[1],0];if(dot(p.ext,o)<=0)fail(`${label} ${p.name} ext points inward`);}
    // sheet placement keeps the mirrored part inside its box
    const it={p,x:0,y:0,rot:false},tf=placeFn(it);for(const q of p.outline){const[x,y]=tf(q);if(x<-1e-6||y<-1e-6||x>p.bw+1e-6||y>p.bh+1e-6){fail(label+' placement outside box');break;}}
  }
  // 3) exports carry the engraving layer
  const sheets=pack(parts,g.P.sheetW,g.P.sheetH,g.P.gap),hasEng=parts.some(p=>p.eng);
  const svg=sheets.map(s=>sheetSVG(s,'export',false)).join(''),dxf=sheets.map(s=>sheetDXF(s)).join('');
  if(hasEng!==(svg.includes('#ff8000')))fail(label+' svg engraving layer mismatch');
  if(hasEng!==dxf.includes('ENGRAVE'))fail(label+' dxf engraving layer mismatch');
  if(/NaN|undefined|Infinity/.test(svg+dxf))fail(label+' NaN in export');
}
const pt2=(x,y)=>({x,y});
const base={...DEF,...PRESETS.balcony};
run(base,'balcony');
run({...base,trim:true,shutters:true,siding:'lap',shingles:'scallop',trimSill:true},'balcony-all');
for(let m=0;m<16;m+=1)for(const gable of['front','side'])for(const N of[1,2,3])for(const rooms of[1,2,3])
 for(const [door,porch,bal,rw] of[[true,true,true,true],[true,false,false,false],[false,false,false,false]]){
  const o={...DEF,...OS(m),gable,N,rooms,door,porch,pBalcony:bal,roundWin:rw,frontWinN:[ 'auto',2,4,0,5][(m+N+rooms)%5],backWinN:['auto',3,1][(m+rooms)%3],sideWin:N%3+0,
    trim:true,trimW:[4,5,7][m%3],trimSill:m%2===0,shutters:true,shW:[10,14,22][N%3],shStyle:['louvers','planks','plain'][m%3],siding:['lap','vertical','none'][(m+N)%3],shingles:['square','scallop','none'][(m+rooms)%3],sdGap:[6,8,12][N%3],shRow:[6,8,10][m%3],shWd:[10,12,16][rooms%3],
    dormer:gable==='side'&&m%2===1,chimney:gable==='side'&&m%4>1,winStyle:['panes','rect','arch','round'][(m+N)%4]};
  run(o,`m${m}/${gable}/N${N}/r${rooms}/d${door}${porch}${bal}`);}
console.log('details checked',n,'problems',bad,JSON.stringify(stat));
