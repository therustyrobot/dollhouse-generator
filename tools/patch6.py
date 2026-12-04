import sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:110].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# ---------------- defaults + sanitize
rep("gap:4,labels:false,units:'mm'};","gap:4,labels:false,units:'mm',\ntrim:false,trimW:5,trimSill:false,shutters:false,shW:14,shStyle:'louvers',siding:'none',sdGap:8,shingles:'none',shRow:8,shWd:12};")
rep("  Q.frontWinN=wn(P.frontWinN,P.frontWin);Q.backWinN=wn(P.backWinN,P.backWin);",
"""  Q.frontWinN=wn(P.frontWinN,P.frontWin);Q.backWinN=wn(P.backWinN,P.backWin);
  Q.trim=!!P.trim;Q.trimW=c(P.trimW,2,20);Q.trimSill=!!P.trimSill;Q.shutters=!!P.shutters;Q.shW=c(P.shW,5,60);
  Q.shStyle=['louvers','planks','plain'].includes(P.shStyle)?P.shStyle:'louvers';
  Q.siding=['lap','vertical'].includes(P.siding)?P.siding:'none';Q.sdGap=c(P.sdGap,3,40);
  Q.shingles=['square','scallop'].includes(P.shingles)?P.shingles:'none';Q.shRow=c(P.shRow,3,40);Q.shWd=c(P.shWd,4,60);""")

# ---------------- helpers: scanline intervals and the two engraving patterns
rep("function winHoles(cx,y0,w,h,style){","""/* ---------- engraving patterns: polylines in the part's own plate coordinates ---------- */
function scanIv(poly,y){const xs=[];for(let i=0,n=poly.length;i<n;i++){const a=poly[i],b=poly[(i+1)%n];if((a.y<=y)!==(b.y<=y))xs.push(a.x+(y-a.y)*(b.x-a.x)/(b.y-a.y));}
  xs.sort((p,q)=>p-q);const o=[];for(let i=0;i+1<xs.length;i+=2)o.push([xs[i],xs[i+1]]);return o;}
const ivShrink=(A,e)=>A.map(([a,b])=>[a+e,b-e]).filter(([a,b])=>b-a>.2);
const ivInt=(A,B)=>{const o=[];for(const[a,b]of A)for(const[c,d]of B){const lo=Math.max(a,c),hi=Math.min(b,d);if(hi-lo>.2)o.push([lo,hi]);}return o;};
const ivSub=(A,B)=>{let cur=A;for(const[c,d]of B){const nx=[];for(const[a,b]of cur){if(d<=a||c>=b){nx.push([a,b]);continue;}if(c>a)nx.push([a,c]);if(d<b)nx.push([d,b]);}cur=nx;}return cur;};
// where on a horizontal line y engraving may go: inside the part, clear of its holes, and (for walls) clear of the joint fingers
function makeAllowed(outline,holes,body,m){
  return y=>{let iv=body?ivInt(ivShrink(scanIv(outline,y),1.5),ivShrink(scanIv(body,y),m)):ivShrink(scanIv(outline,y),m);
    for(const h of holes)iv=ivSub(iv,scanIv(h,y).map(([a,b])=>[a-1.5,b+1.5]));
    return iv.filter(([a,b])=>b-a>1.5);};}
function engSiding(p,P,t){
  const T=P.siding==='vertical',sd=P.sdGap,m=t+1.5,tr=a=>a.map(q=>pt(q.y,q.x));
  const outline=T?tr(p.outline):p.outline,holes=T?p.holes.map(tr):p.holes,body=T?tr(p.body):p.body;
  const allowed=makeAllowed(outline,holes,body,m);let hi=-1/0;for(const q of outline)hi=Math.max(hi,q.y);
  const out=[];
  for(let y=sd;y<hi-.5;y+=sd){if(y<m)continue;for(const[a,b]of allowed(y+.0137))out.push(T?[pt(y,a),pt(y,b)]:[pt(a,y),pt(b,y)]);}
  return out;}
function engShingle(p,P){
  let rh=P.shRow,sw=P.shWd;const scal=P.shingles==='scallop',allowed=makeAllowed(p.outline,p.holes,null,2.5);
  let xl=1/0,xr=-1/0,lo=1/0,hi=-1/0;for(const q of p.outline){xl=Math.min(xl,q.x);xr=Math.max(xr,q.x);lo=Math.min(lo,q.y);hi=Math.max(hi,q.y);}
  const est=((hi-lo)/rh)*((xr-xl)/sw+2)*(scal?11:2),kf=est>150000?Math.sqrt(est/150000):1;rh*=kf;sw*=kf;   // keep absurd sizes affordable
  const out=[],inside=(x,y)=>allowed(y+.0137).some(([a,b])=>x>=a&&x<=b);
  const runs=pts=>{let cur=[];const flush=()=>{if(cur.length>1)out.push(cur);cur=[];};for(const q of pts){if(inside(q.x,q.y))cur.push(q);else flush();}flush();};
  for(let c=0;;c++){const vb=hi-c*rh;if(vb<lo+2)break;const off=(c%2)*sw/2;   // vb: lower (eave-side) edge of course c; v grows toward the eave
    if(scal){for(let i=-1;xl+off+(i+.5)*sw-sw/2<xr;i++){const xc=xl+off+(i+.5)*sw,pts=[];
        for(let j=0;j<=10;j++){const ph=Math.PI*j/10;pts.push(pt(xc+sw/2*Math.cos(ph),vb-rh+rh*Math.sin(ph)));}runs(pts);}}
    else{if(c>0)for(const[a,b]of allowed(vb+.0137))out.push([pt(a,vb),pt(b,vb)]);
      for(let x=xl+off+sw;x<xr-1;x+=sw){const pts=[];for(let y=vb;y>=vb-rh-1e-6;y-=Math.max(.6,rh/6))pts.push(pt(x,y));runs(pts);}}}
  return out;}
function winHoles(cx,y0,w,h,style){""")

# ---------------- gen: shared bits
rep("  const winH=Math.min(P.wh,Hc-14),sill=Math.min(P.sill,Hc-winH-8);",
"""  const winH=Math.min(P.wh,Hc-14),sill=Math.min(P.sill,Hc-winH-8);
  const tg=P.trim?2*P.trimW:0,tadd=P.trim?P.trimW:0;   // extra room that raised frames take beside and above openings
  const OPS=[],OUT={y0:[0,-1,0],y1:[0,1,0],x0:[-1,0,0],x1:[1,0,0]};   // every window/door opening, and each wall's outward direction""")
rep("    let need=door?door.dh:0;","    let need=door?door.dh+tadd:0;")
rep("if(door&&Math.abs(s.c-door.c)<door.dw/2+ww/2+6)continue;need=Math.max(need,sill+winH);}","if(door&&Math.abs(s.c-door.c)<door.dw/2+ww/2+6+tg)continue;need=Math.max(need,sill+winH+tadd);}")

# frames need more room between windows than bare holes do
rep("      const G=9;   // smallest gap between windows, and between a window and the wall or divider",
    "      const G=9+(P.trim?Math.max(0,2*P.trimW-4):0);   // smallest gap between windows, and between a window and the wall or divider (frames need room too)")

# ---------------- mkWall: record openings, tag the wall
rep("""      for(const s of specs){const ww=Math.min(P.ww,s.s-12);if(ww<8||winH<8)continue;
        if(isF&&door&&f===0&&Math.abs(s.c-door.c)<door.dw/2+ww/2+6)continue;
        if(f>0&&rd>=8&&Math.abs(s.c-door.c)<rd/2+ww/2+6)continue;
        h.push(...winHoles(s.c,zb(f)+sill,ww,winH,P.winStyle));}
      if(f>0&&rd>=8)h.push(...winHoles(door.c,zb(f)+sill+(winH-rd)/2,rd,rd,'round'));}
    if(pent&&P.gableWin&&R>34){const r=Math.min(R*.2,L*.11);h.push(...winHoles(L/2,E+R*.36-r,2*r,2*r,P.winStyle==='rect'?'rect':P.winStyle==='arch'?'arch':'round'));}""",
"""      for(const s of specs){const ww=Math.min(P.ww,s.s-12);if(ww<8||winH<8)continue;
        if(isF&&door&&f===0&&Math.abs(s.c-door.c)<door.dw/2+ww/2+6+tg)continue;
        if(f>0&&rd>=8&&Math.abs(s.c-door.c)<rd/2+ww/2+6+tg)continue;
        h.push(...winHoles(s.c,zb(f)+sill,ww,winH,P.winStyle));
        OPS.push({w,L,f,kind:'win',cx:s.c,z0:zb(f)+sill,wd:ww,ht:winH,style:P.winStyle,fw:0});}
      if(f>0&&rd>=8){h.push(...winHoles(door.c,zb(f)+sill+(winH-rd)/2,rd,rd,'round'));
        OPS.push({w,L,f,kind:'rwin',cx:door.c,z0:zb(f)+sill+(winH-rd)/2,wd:rd,ht:rd,style:'round',fw:0});}}
    if(isF&&door)OPS.push({w,L,f:0,kind:'door',cx:door.c,z0:0,wd:door.dw,ht:door.dh,style:archD&&door.dh>door.dw/2+2?'doorarch':'doorrect',fw:0});
    if(pent&&P.gableWin&&R>34){const r=Math.min(R*.2,L*.11),as=P.winStyle==='rect'?'rect':P.winStyle==='arch'?'arch':'round';h.push(...winHoles(L/2,E+R*.36-r,2*r,2*r,as));
      OPS.push({w,L,f:-1,kind:'attic',cx:L/2,z0:E+R*.36-r,wd:2*r,ht:2*r,style:as,fw:0});}""")
rep("kind:isF?'front':'wall',outline,holes:h,O,","kind:isF?'front':'wall',wallId:w,ext:OUT[w],body:pent?[pt(0,0),pt(L,0),pt(L,E),pt(L/2,E+R),pt(0,E)]:rect(0,0,L,E),outline,holes:h,O,")

# ---------------- glue-on frames and shutters, after the walls exist
rep("  for(const w of['y0','y1','x0','x1'])if(exists(w))mkWall(w);\n","""  for(const w of['y0','y1','x0','x1'])if(exists(w))mkWall(w);

  /* ---------- glue-on frames and shutters: flat pieces that sit on the outside face of a wall ---------- */
  if((P.trim||P.shutters)&&OPS.length){
    const gp=1.2,gm=1.5,edgeM=2,cnt={f:0,s:0,l:0};let noFrame=0,noShut=0;
    const slitLo=porch&&porch.slits.length?Math.min(...porch.slits.map(q=>Math.min(...q.map(v=>v.y)))):1e9;
    const wallOf=w=>parts.find(q=>q.wallId===w);
    const flat=(w,name,kind,outline,holes,eng)=>{const b=wallOf(w),n=OUT[w];
      add({name,kind,outline,holes,O:[b.O[0]+t*n[0],b.O[1]+t*n[1],b.O[2]+t*n[2]],U:b.U,V:b.V,lab:null,wall:w,ext:n,eng});};
    if(P.trim){
      for(const o of OPS){   // widest frame that fits: clear of the floor above and below, the wall ends, the porch slits and (doors) the room
        const fl=o.f<0?-1e9:zb(o.f)+1.5;let lim=o.f<0?1e9:zb(o.f)+Hc-2;if(o.w===F&&porch&&o.f===0)lim=Math.min(lim,slitLo-1.5);
        const ledge=P.trimSill&&o.kind==='win'?2:0;let b=P.trimW;
        if(o.kind==='door')b=Math.min(b,lim-o.ht,(door.sw-o.wd)/2-1.5);
        else if(o.kind==='attic')b=Math.min(b,.2*R);
        else b=Math.min(b,o.z0-fl,lim-(o.z0+o.ht),o.cx-o.wd/2-edgeM-ledge,o.L-(o.cx+o.wd/2)-edgeM-ledge);
        o.fw=b>=2?b:0;if(!o.fw)noFrame++;}
      for(const o of OPS){if(!o.fw)continue;const b=o.fw,{cx,z0,wd,ht}=o;let outline,holes=[],name;
        if(o.style==='round'){const r=Math.min(wd,ht)/2,cy=z0+ht/2;outline=circle(cx,cy,r+b,56);holes=[circle(cx,cy,r,40)];}
        else if(o.kind==='door'){   // a U-shaped band: no bar across the floor
          if(o.style==='doorarch'){const r=wd/2,zs=ht-r,q=[pt(cx-r-b,0),pt(cx-r-b,zs)];
            for(let i=1;i<24;i++){const a=Math.PI-Math.PI*i/24;q.push(pt(cx+(r+b)*Math.cos(a),zs+(r+b)*Math.sin(a)));}
            q.push(pt(cx+r+b,zs),pt(cx+r+b,0),pt(cx+r,0),pt(cx+r,zs));
            for(let i=1;i<24;i++){const a=Math.PI*i/24;q.push(pt(cx+r*Math.cos(a),zs+r*Math.sin(a)));}
            q.push(pt(cx-r,zs),pt(cx-r,0));outline=q;}
          else outline=[pt(cx-wd/2-b,0),pt(cx-wd/2-b,ht+b),pt(cx+wd/2+b,ht+b),pt(cx+wd/2+b,0),pt(cx+wd/2,0),pt(cx+wd/2,ht),pt(cx-wd/2,ht),pt(cx-wd/2,0)];}
        else if(o.style==='arch'&&ht>wd/2+2){const r=wd/2,zs=z0+ht-r,q=[pt(cx-r-b,z0-b),pt(cx+r+b,z0-b),pt(cx+r+b,zs)];
          for(let i=1;i<24;i++){const a=Math.PI*i/24;q.push(pt(cx+(r+b)*Math.cos(a),zs+(r+b)*Math.sin(a)));}
          q.push(pt(cx-r-b,zs));outline=q;holes=winHoles(cx,z0,wd,ht,'arch');}
        else{outline=rect(cx-wd/2-b,z0-b,cx+wd/2+b,z0+ht+b);holes=[rect(cx-wd/2,z0,cx+wd/2,z0+ht)];}
        name=o.kind==='door'?'Door frame':o.kind==='rwin'?'Round window frame':o.kind==='attic'?'Attic window frame':`Window frame ${++cnt.f}`;
        flat(o.w,name,'trim',outline,holes,null);
        if(P.trimSill&&o.kind==='win'&&o.style!=='round'){const sh=Math.max(2.5,b*.8),zt=z0-b,z0s=zt-sh;
          if(z0s>=zb(o.f)+1.5)flat(o.w,`Sill ledge ${++cnt.l}`,'trim',rect(cx-wd/2-b-2,z0s,cx+wd/2+b+2,zt),[],null);}}
    }
    if(P.shutters){
      const rows={};for(const o of OPS)(rows[o.w+'|'+o.f]=rows[o.w+'|'+o.f]||[]).push(o);
      const elig=o=>o.kind==='win'&&o.style!=='round',lo=o=>o.cx-o.wd/2-o.fw,hi=o=>o.cx+o.wd/2+o.fw;
      for(const row of Object.values(rows)){row.sort((a,b)=>a.cx-b.cx);
        row.forEach((o,i)=>{if(!elig(o))return;const pv=row[i-1],nx=row[i+1];   // width each side may take, sharing a gap with a neighbour that has shutters too
          const lw=pv?(elig(pv)?(lo(o)-hi(pv)-2*gp-gm)/2:lo(o)-hi(pv)-gp-gm):lo(o)-edgeM-gp;
          const rw=nx?(elig(nx)?(lo(nx)-hi(o)-2*gp-gm)/2:lo(nx)-hi(o)-gp-gm):o.L-edgeM-hi(o)-gp;
          const sw=Math.min(P.shW,lw,rw);if(sw<5){noShut++;return;}
          for(const sd of[0,1]){const x0=sd?hi(o)+gp:lo(o)-gp-sw,eng=[];
            if(P.shStyle==='louvers'){for(let z=o.z0+3.5;z<o.z0+o.ht-2;z+=3.5)eng.push([pt(x0+1.5,z),pt(x0+sw-1.5,z)]);}
            else if(P.shStyle==='planks'){const nb=Math.max(2,Math.round(sw/5));for(let j=1;j<nb;j++)eng.push([pt(x0+sw*j/nb,o.z0+1.5),pt(x0+sw*j/nb,o.z0+o.ht-1.5)]);}
            flat(o.w,`Shutter ${++cnt.s}`,'shutter',rect(x0,o.z0,x0+sw,o.z0+o.ht),[],eng.length?eng:null);}});}
    }
    if(noFrame)warn.push('Some window or door frames were left off because there is no room for them. Try a thinner frame.');
    if(noShut)warn.push('Shutters were left off windows that are too close to a neighbour or a corner. Try a narrower shutter or fewer windows.');
  }
""")

# ---------------- dormer plate: siding applies to it too
rep("O:[xl,yd,zbd],U:[1,0,0],V:[0,0,1],lab:[dW/2,Math.min(dH*.2,6)]}];","O:[xl,yd,zbd],U:[1,0,0],V:[0,0,1],lab:[dW/2,Math.min(dH*.2,6)],\n        body:[pt(0,0),pt(dW,0),pt(dW,dH),pt(dW/2,dH+dR),pt(0,dH)],ext:[0,-1,0]}];")

# ---------------- engraving pass + which face is outside (mirror flag), before bounding boxes
rep("  for(const p of parts){let a=1/0,b=1/0,c=-1/0,d=-1/0;for(const q of p.outline){","""  for(const p of parts){   // siding on walls, shingles on roofs; shutters already carry their own lines
    if(P.siding!=='none'&&p.body&&(p.kind==='wall'||p.kind==='front'||p.kind==='dormer'))p.eng=engSiding(p,P,t);
    else if(P.shingles!=='none'&&(p.kind==='roof'||p.kind==='droof'||p.kind==='proof')){p.eng=engShingle(p,P);p.ext=[0,0,1];}
    if(p.eng&&!p.eng.length)p.eng=null;
    if(p.eng&&p.ext){const U=p.U,V=p.V,n=[U[1]*V[2]-U[2]*V[1],U[2]*V[0]-U[0]*V[2],U[0]*V[1]-U[1]*V[0]];
      p.mirror=n[0]*p.ext[0]+n[1]*p.ext[1]+n[2]*p.ext[2]<0;}   // outside face is the back of the drawing: export mirrored so the engraved face ends up outside
  }
  for(const p of parts){let a=1/0,b=1/0,c=-1/0,d=-1/0;for(const q of p.outline){""")

# ---------------- sheets: mirror, engraving paths, DXF layer
rep("function placeFn(it){const p=it.p;return q=>{let x=q.x-p.minU,y=p.minV+p.bh-q.y;","function placeFn(it){const p=it.p;return q=>{let x=p.mirror?p.bw-(q.x-p.minU):q.x-p.minU,y=p.minV+p.bh-q.y;")
rep("""function sheetSVG(sh,mode,labels){
  let body='';""","""function sheetSVG(sh,mode,labels){
  let body='',engBody='';""")
rep("""    if(labels||mode==='preview'){const[x,y]=tf(pt(it.p.lab[0],it.p.lab[1]));""","""    if(it.p.eng){const d=it.p.eng.map(l=>l.map((q,i)=>{const[x,y]=tf(q);return(i?'L':'M')+fx(x)+' '+fx(y);}).join('')).join('');
      if(mode==='preview')body+=`<path d="${d}" fill="none" stroke="#8a5a2b" stroke-width="0.3"/>`;else engBody+=`<path d="${d}"/>`;}
    if(it.p.lab&&(labels||mode==='preview')){const[x,y]=tf(pt(it.p.lab[0],it.p.lab[1]));""")
rep("""<g fill="none" stroke="#ff0000" stroke-width="0.1">${body}</g></svg>`;""","""<g fill="none" stroke="#ff0000" stroke-width="0.1">${body}</g>${engBody?`<g fill="none" stroke="#ff8000" stroke-width="0.1">${engBody}</g>`:''}</svg>`;""")
rep("""    L.push('0','SEQEND','8','CUT');}}""","""    L.push('0','SEQEND','8','CUT');}
    for(const l of(it.p.eng||[])){L.push('0','POLYLINE','8','ENGRAVE','62','30','66','1','70','0','10','0','20','0','30','0');
      for(const q of l){const[x,y]=tf(q);L.push('0','VERTEX','8','ENGRAVE','10',fx(x),'20',fx(sh.H-y),'30','0');}
      L.push('0','SEQEND','8','ENGRAVE');}}""")
rep("Red (#FF0000) = cut. Blue (#0000FF) = engrave labels. Green rectangle","Red (#FF0000) = cut. Blue (#0000FF) = engrave labels. Orange (#FF8000) = engraved siding, shingle and shutter lines (face up when you cut: that face ends up outside). Green rectangle")
rep("Cut lines are pure red (#FF0000) hairlines; labels are blue (#0000FF) so they land on their own layer in LightBurn.","Cut lines are pure red (#FF0000) hairlines; labels are blue (#0000FF) and siding, shingle and shutter engraving is orange (#FF8000), so each lands on its own layer in LightBurn. Parts with engraving are drawn mirrored where needed so the engraved face ends up on the outside.")

# ---------------- 3D preview
rep("proof:[168,92,58],","proof:[168,92,58],trim:[238,214,165],shutter:[98,130,104],") if "proof:[168,92,58]," in s else None
open(p,'w',encoding='utf8').write(s)
print('core ok')
