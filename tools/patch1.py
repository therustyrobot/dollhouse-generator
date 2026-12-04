import re,sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:90].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# ---- sanitize
rep("  Q.openSide=['front','left','right','none'].includes(P.openSide)?P.openSide:'none';\n",
    "  Q.openF=!!P.openF;Q.openB=!!P.openB;Q.openL=!!P.openL;Q.openR=!!P.openR;\n")

# ---- header comment
rep("""/* Canonical frame used internally: x across, y deep, z up, the open wall (if any) is always the wall at y=0.
   Walls are named by plane: y0 (y=0), y1 (y=D), x0 (x=0), x1 (x=W). The ridge runs along x or y.
   For a Left/Right opening the whole house is turned 90°, so the user's front becomes x0 or x1. */""",
"""/* Frame: x across the front (left to right), y deep (front to back), z up.
   Walls are named by plane: y0 front, y1 back, x0 left, x1 right. Any of the four can be open.
   The ridge runs along y when the gables face front and back, along x when they face left and right. */""")

# ---- gen header block
old_start=s.index("  const P=sanitize(P0),{t,Hc,N,rooms}=P,k=P.kerf,tw=P.tw,fw=P.fw,roof=P.roof;")
old_end=s.index("  const slot=(u0,u1,v0,v1)=>")
new_head="""  const P=sanitize(P0),{t,Hc,rooms}=P,k=P.kerf,tw=P.tw,fw=P.fw;
  let roof=P.roof,N=P.N;
  const warn=[],parts=[],add=o=>parts.push(o);
  const W=P.W,D=P.D;
  const WALLS=['y0','y1','x0','x1'],op={y0:P.openF,y1:P.openB,x0:P.openL,x1:P.openR},exists=w=>!op[w];
  const ridge=P.gable==='side'?'x':'y';
  const F=exists('y0')?'y0':null;   // wall carrying the door and porch
  const UN={y0:'front',y1:'back',x0:'left',x1:'right'},un=w=>UN[w];
  const anyWall=WALLS.some(exists);
  if(N>1&&!anyWall&&rooms<2){warn.push('Upper floors need a wall or a room divider to rest on, so this was cut back to one floor.');N=1;}
  if((roof==='gable'&&!anyWall)||(roof==='flat'&&!anyWall&&rooms<2)){warn.push('The roof needs a wall (or, for a flat roof, a room divider) to sit on, so it was left off.');roof='none';}
  P.N=N;P.roof=roof;
  const E=N*Hc+(N-1)*t;
  const th=P.pitch*Math.PI/180,span=ridge==='x'?D:W,rlen=ridge==='x'?W:D;
  const R=roof==='gable'?(span/2)*Math.tan(th):0,Ls=(span/2)/Math.cos(th);
  const sS=Math.max(0,t/Math.tan(2*th)),eX=t/Math.sin(2*th),m=P.margin;
  const pentW=ridge==='x'?['x0','x1']:['y0','y1'],eaveW=ridge==='x'?['y0','y1']:['x0','x1'];
  const isPent=w=>roof==='gable'&&pentW.includes(w);
  const needEave=roof==='gable'&&!pentW.some(exists);   // both gable ends open: the long walls carry the roof on tabs
  const ovE=needEave?Math.max(P.ovE,4):P.ovE,eaveTabH=t*(1+Math.sin(th))/Math.cos(th);
  const zb=f=>f*(Hc+t),fz=f=>f*(Hc+t)-t,ceil=f=>f<N-1||roof==='flat';
  const xlo=exists('x0')?t:0,xhi=W-(exists('x1')?t:0),ylo=exists('y0')?t:0,yhi=D-(exists('y1')?t:0);   // inside faces of the walls that exist
  const divX=[];for(let j=1;j<rooms;j++)divX.push(xlo+(xhi-xlo)*j/rooms-t/2);
  const spans=[];for(let r=0;r<rooms;r++)spans.push([r===0?xlo:divX[r-1]+t,r===rooms-1?xhi:divX[r]]);
"""
s=s[:old_start]+new_head+s[old_end:]

# ---- tab layouts
rep("""  const flSide=spread(yo,D-t,tw),flBack=spread(t,W-t,tw),flFront=spread(t,W-t,tw);
  const Dd=D-t-yo,ddW=Math.min(P.ddw,Dd*.55),ddH=Math.min(P.ddh,Hc-12),hasDD=P.divDoor&&ddW>10&&ddH>10;
  const ddIv=hasDD?[[yo+Dd/2-ddW/2,yo+Dd/2+ddW/2]]:[];
  const divBot=cells(yo,D-t,tw,0,ddIv),divTop=cells(yo,D-t,tw,1),divBack=spread(6,Hc-6,tw);
  const slopeTabs=roof==='gable'?spread(sS+t+3,Ls-t-3,tw):[];""",
"""  const flX=spread(xlo,xhi,tw),flY=spread(ylo,yhi,tw);
  const Dd=yhi-ylo,ddW=Math.min(P.ddw,Dd*.55),ddH=Math.min(P.ddh,Hc-12),hasDD=P.divDoor&&ddW>10&&ddH>10;
  const ddIv=hasDD?[[ylo+Dd/2-ddW/2,ylo+Dd/2+ddW/2]]:[];
  const divBot=cells(ylo,yhi,tw,0,ddIv),divTop=cells(ylo,yhi,tw,1),divBack=spread(6,Hc-6,tw);
  const slopeTabs=roof==='gable'?spread(sS+t+3,Ls-t-3,tw):[];
  const eaveTabs=needEave?spread(t+4,rlen-t-4,tw):[];""")

# ---- windows
rep("    const lo=hor?t:(open?0:t),hi=(hor?W:D)-t;","    const lo=hor?xlo:ylo,hi=hor?xhi:yhi;")

# ---- porch
rep("The porch needs a closed front wall. Set the open wall to Left, Right or None.","The porch needs a closed front wall. Untick Front under Open walls.")
rep("const eaveDrop=roof==='gable'&&!isPent(F)?P.ovE*Math.sin(th)+t:0;","const eaveDrop=roof==='gable'&&!isPent(F)?ovE*Math.sin(th)+t:0;")
rep("const qp=Math.max(t/2+4,Dp-7),Hp=zA-qp*ta-hh/2,qr=Dp+7,","const qp=Math.max(t/2+4,Dp-7),sl=t*(1+sa)/ca,Hp=zA-(qp+t/2)*ta-hh/2,qr=Dp+7,")
rep("else pts.push(pt(tb,Hp),pt(tb,Hp+hh),pt(-tb,Hp+hh),pt(-tb,Hp));","else pts.push(pt(tb,Hp),pt(tb,Hp+sl-.2),pt(-tb,Hp+sl-.2),pt(-tb,Hp));")
rep("slot(pc-ptab/2,pc+ptab/2,qp/ca-hh/2,qp/ca+hh/2)","slot(pc-ptab/2,pc+ptab/2,qp/ca-sl/2,qp/ca+sl/2)")

# ---- walls
rep("""    const left=(hor||!open)?fg.slice().reverse():plain(E);
    let outline;
    if(pent){outline=buildPoly([pt(0,0),pt(L,0),pt(L,E),pt(L/2,E+R),pt(0,E)],
      [bottom,fg,edgeFeat(Ls,tabsF(slopeTabs,t),k,true),edgeFeat(Ls,tabsF(slopeTabs,t),k,false),left]);}
    else{const top=roof==='flat'?edgeFeat(L,tabsF(hor?TTh:TTv,t),k,true):plain(L);
      outline=buildPoly([pt(0,0),pt(L,0),pt(L,E),pt(0,E)],[bottom,fg,top,left]);}""",
"""    const nl=hor?exists('x0'):exists('y0'),nr=hor?exists('x1'):exists('y1');   // is there a wall at each end to join to?
    const left=nl?fg.slice().reverse():plain(E),right=nr?fg:plain(E);
    let outline;
    if(pent){outline=buildPoly([pt(0,0),pt(L,0),pt(L,E),pt(L/2,E+R),pt(0,E)],
      [bottom,right,edgeFeat(Ls,tabsF(slopeTabs,t),k,true),edgeFeat(Ls,tabsF(slopeTabs,t),k,false),left]);}
    else{const top=roof==='flat'?edgeFeat(L,tabsF(hor?TTh:TTv,t),k,true)
        :(needEave&&eaveW.includes(w))?edgeFeat(L,eaveTabs.map(([p,q])=>({p,q,d:-eaveTabH,tab:1})),k,true):plain(L);
      outline=buildPoly([pt(0,0),pt(L,0),pt(L,E),pt(0,E)],[bottom,right,top,left]);}""")
rep("for(const[p,q]of(hor?flBack:flSide))h.push(slot(p,q,fz(f),fz(f)+t));","for(const[p,q]of(hor?flX:flY))h.push(slot(p,q,fz(f),fz(f)+t));")

# ---- floors
a=s.index("  const Wf=W-2*t,Df=D-t-yo;")
b=s.index("  /* ---------- room dividers ---------- */")
s=s[:a]+"""  const Wf=xhi-xlo,Df=yhi-ylo,fE=(w,len,feat,rev)=>exists(w)?edgeFeat(len,feat,k,rev):plain(len);
  for(let f=1;f<N;f++){
    const outline=buildPoly([pt(0,0),pt(Wf,0),pt(Wf,Df),pt(0,Df)],
      [fE('y0',Wf,tabsF(flX,t,-xlo),false),fE('x1',Df,tabsF(flY,t,-ylo),false),fE('y1',Wf,tabsF(flX,t,-xlo),true),fE('x0',Df,tabsF(flY,t,-ylo),true)]);
    const h=[];for(const x of divX)for(const[p,q]of[...divTop,...divBot])h.push(slot(x-xlo,x-xlo+t,p-ylo,q-ylo));
    add({name:`Floor ${f+1}`,kind:'floor',outline,holes:h,O:[xlo,ylo,fz(f)+t/2],U:[1,0,0],V:[0,1,0],lab:[Wf/2,Df*.12+4]});
  }

"""+s[b:]

# ---- dividers
rep("const feats=[...tabsF(divBot,t,-yo)];if(hasDD)feats.push({p:ddIv[0][0]-yo,q:ddIv[0][1]-yo,d:ddH,notch:1,arch});",
    "const feats=[...tabsF(divBot,t,-ylo)];if(hasDD)feats.push({p:ddIv[0][0]-ylo,q:ddIv[0][1]-ylo,d:ddH,notch:1,arch});")
rep("[edgeFeat(Dd,feats,k,false),edgeFeat(Hc,tabsF(divBack,t),k,false),ceil(f)?edgeFeat(Dd,tabsF(divTop,t,-yo),k,true):plain(Dd),plain(Hc)]",
    "[edgeFeat(Dd,feats,k,false),exists('y1')?edgeFeat(Hc,tabsF(divBack,t),k,false):plain(Hc),ceil(f)?edgeFeat(Dd,tabsF(divTop,t,-ylo),k,true):plain(Dd),plain(Hc)]")
rep("O:[x+t/2,yo,zb(f)],U:[0,1,0]","O:[x+t/2,ylo,zb(f)],U:[0,1,0]")

# ---- flat roof
rep("""    for(const[p,q]of TTh)h.push(slot(p+o,q+o,D-t+o,D+o));
    for(const[p,q]of TTv){h.push(slot(o,o+t,p+o,q+o));h.push(slot(W-t+o,W+o,p+o,q+o));}
    if(!open)for(const[p,q]of TTh)h.push(slot(p+o,q+o,o,o+t));""",
"""    if(exists('y1'))for(const[p,q]of TTh)h.push(slot(p+o,q+o,D-t+o,D+o));
    if(exists('y0'))for(const[p,q]of TTh)h.push(slot(p+o,q+o,o,o+t));
    for(const[p,q]of TTv){if(exists('x0'))h.push(slot(o,o+t,p+o,q+o));if(exists('x1'))h.push(slot(W-t+o,W+o,p+o,q+o));}""")

# ---- gable roof
rep("""    const mk=(name,len,off,Vb,nb,ext)=>{const h=[];
      for(const[p,q]of slopeTabs){const v0=p+off,v1=q+off;
        if(exists(first))h.push(slot(o,o+t,v0,v1));
        if(exists(second))h.push(slot(o+rlen-t,o+rlen,v0,v1));}""",
"""    const mk=(name,len,off,Vb,nb,ext,ew,ac)=>{const h=[];
      for(const[p,q]of slopeTabs){const v0=p+off,v1=q+off;
        if(exists(first))h.push(slot(o,o+t,v0,v1));
        if(exists(second))h.push(slot(o+rlen-t,o+rlen,v0,v1));}
      if(needEave&&exists(ew)){   // vertical tabs from the long wall pass through the sloping panel; the cut is longer along the slope than the tab is thick
        const Oa=AB+ext*Vb[0]+t/2*nb[0],vc=(ac-Oa)/Vb[0];
        for(const[p,q]of eaveTabs)h.push(slot(o+p,o+q,vc-eaveTabH/2,vc+eaveTabH/2));}""")
rep("mk(`Roof (${un(lowW)} slope)`,Ls-sS+P.ovE,-sS,[-c,-s],[-s,c],sS);","mk(`Roof (${un(lowW)} slope)`,Ls-sS+ovE,-sS,[-c,-s],[-s,c],sS,lowW,t/2);")
rep("mk(`Roof (${un(highW)} slope)`,Ls+eX+P.ovE,eX,[c,-s],[s,c],-eX);}","mk(`Roof (${un(highW)} slope)`,Ls+eX+ovE,eX,[c,-s],[s,c],-eX,highW,span-t/2);}")

# ---- return
rep("  const openKind=open?(roof==='gable'?(isPent('y0')?'gable':'eave'):'wall'):null;\n",
    "  const opens=WALLS.filter(w=>!exists(w)).map(w=>({w,name:un(w),kind:roof==='gable'?(isPent(w)?'gable':'eave'):'wall'}));\n")
rep("ufd:P.D+2*m+(porch?P.pDepth:0),os,F,ridge,openKind,porch:!!porch};","ufd:P.D+2*m+(porch?P.pDepth:0),F,ridge,opens,openKey:opens.map(o=>o.w).join(','),porch:!!porch};")
open(p,'w',encoding='utf8').write(s)
print('core ok')
