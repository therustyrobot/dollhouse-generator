import sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:100].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# ---------------- sanitize
rep("  Q.pStyle=['turned','straight','solid'].includes(P.pStyle)?P.pStyle:'turned';\n",
"""  Q.pStyle=['slat','turned','straight','solid'].includes(P.pStyle)?P.pStyle:'slat';
  Q.doorStyle=P.doorStyle==='rect'?'rect':'arch';Q.roundWin=!!P.roundWin;Q.pBalcony=!!P.pBalcony;Q.dormer=!!P.dormer;Q.chimney=!!P.chimney;
  Q.dW=c(P.dW,16,400);Q.dH=c(P.dH,10,300);Q.dPos=c(P.dPos,5,95);Q.chW=c(P.chW,10,100);Q.chD=c(P.chD,10,100);Q.chH=c(P.chH,10,200);Q.chX=c(P.chX,3,97);
""")

# ---------------- door style
rep("  const arch=P.winStyle==='arch'||P.winStyle==='round';\n","  const arch=P.winStyle==='arch'||P.winStyle==='round',archD=P.doorStyle==='arch';\n")
rep("feats.push({p:door.c-door.dw/2,q:door.c+door.dw/2,d:door.dh,notch:1,arch});","feats.push({p:door.c-door.dw/2,q:door.c+door.dw/2,d:door.dh,notch:1,arch:archD});")
rep("feats.push({p:ddIv[0][0]-ylo,q:ddIv[0][1]-ylo,d:ddH,notch:1,arch});","feats.push({p:ddIv[0][0]-ylo,q:ddIv[0][1]-ylo,d:ddH,notch:1,arch:archD});")

# ---------------- round window above the door
rep("      h.push(...winHoles(s.c,zb(f)+sill,ww,winH,P.winStyle));}",
"""      if(isF&&door&&f>0&&P.roundWin&&Math.abs(s.c-door.c)<1){const d=Math.min(ww*1.15,winH,s.s-12);h.push(...winHoles(s.c,zb(f)+sill+(winH-d)/2,d,d,'round'));continue;}
      h.push(...winHoles(s.c,zb(f)+sill,ww,winH,P.winStyle));}""")

# ---------------- porch: balcony mode
rep("""  if(P.porch&&F){
    const LF=F==='y0'?W:D,Dp=P.pDepth,al=P.pPitch*Math.PI/180,""","""  if(P.porch&&F){
    const bal=P.pBalcony&&N>1;
    if(P.pBalcony&&N<2)warn.push('The balcony needs two or more stories, so the porch has an ordinary shed roof for now.');
    const LF=F==='y0'?W:D,Dp=P.pDepth,al=(bal?0:P.pPitch)*Math.PI/180,""")
rep("    if(zLo>zHi){warn.push('The porch roof cannot clear the door and windows. Raise the room height or lower them.');zA=zHi;}",
    "    if(zLo>zHi&&!bal){warn.push('The porch roof cannot clear the door and windows. Raise the room height or lower them.');zA=zHi;}\n    if(bal)zA=Hc-t/2-2;   // deck just under the second floor, so its wall slits do not touch the floor slots")
rep("qr=Dp+7,Sl=qr/ca,","qr=Dp+(bal?5:7),Sl=qr/ca,")
rep("""      if(P.pStyle==='solid')return[];
      const z0=5,z1=hgt-4;if(z1-z0<8)return[];""",
"""      if(P.pStyle==='slat'){   // banister: top and bottom rail with wide flat slats between, the openings are what gets cut
        const sw=Math.max(t,3,.17*hgt),z0=Math.max(3,.1*hgt),z1=hgt-Math.max(4,.18*hgt);
        if(z1-z0<6)return[];
        let nO=Math.max(1,Math.round((lb-sw)/(Math.max(5,P.pSpindle)+sw))),w=(lb-sw*(nO+1))/nO;
        while(w<4&&nO>1){nO--;w=(lb-sw*(nO+1))/nO;}
        if(w<4)return[];
        const out=[];for(let i=0;i<nO;i++){const x0=sw+i*(w+sw);out.push(rect(x0,z0,x0+w,z1));}
        return out;}
      if(P.pStyle==='solid')return[];
      const z0=5,z1=hgt-4;if(z1-z0<8)return[];""")
rep("""    pparts.push({name:'Porch roof',kind:'proof',outline:routline,holes:all.map(pc=>slot(pc-ptab/2,pc+ptab/2,qp/ca-sl/2,qp/ca+sl/2)),
      O:T(0,0,zA),U:L3(1,0,0),V:L3(0,ca,-sa),lab:[LF/2,Sl*.5]});""",
"""    const dholes=all.map(pc=>slot(pc-ptab/2,pc+ptab/2,qp/ca-sl/2,qp/ca+sl/2));
    if(bal){   // railing around the front and sides of the deck, standing in slots in it
      const zTop=zA+t/2,qf=qr-4,rb=Math.max(10,P.pRail),lbF=LF-2*inset-2*t,tabsFr=spread(3,lbF-3,Math.min(tw,lbF*.3));
      if(lbF>20){
        const outline=buildPoly([pt(0,0),pt(lbF,0),pt(lbF,rb),pt(0,rb)],[edgeFeat(lbF,tabsF(tabsFr,t),k,false),plain(rb),plain(lbF),plain(rb)]);
        pparts.push({name:'Balcony railing (front)',kind:'porch2',outline,holes:spindles(lbF,rb),O:T(inset+t,qf,zTop),U:L3(1,0,0),V:L3(0,0,1),lab:[lbF/2,2.5]});
        for(const[p,q]of tabsFr)dholes.push(slot(inset+t+p,inset+t+q,qf-t/2,qf+t/2));}
      const lsB=qf+t/2,avoid=[[qp/ca-sl/2,qp/ca+sl/2]],tabsSd=spread(3,lsB-3,Math.min(tw,lsB*.3),avoid);
      for(const sd of[0,1]){const pS=sd?LF-inset-t/2:inset+t/2;
        const outline=buildPoly([pt(0,0),pt(lsB,0),pt(lsB,rb),pt(0,rb)],[edgeFeat(lsB,tabsF(tabsSd,t),k,false),plain(rb),plain(lsB),plain(rb)]);
        pparts.push({name:`Balcony railing (side ${sd+1})`,kind:'porch2',outline,holes:spindles(lsB,rb),O:T(pS,0,zTop),U:L3(0,1,0),V:L3(0,0,1),lab:[lsB/2,2.5]});
        for(const[p,q]of tabsSd)dholes.push(slot(pS-t/2,pS+t/2,p,q));}
    }
    pparts.push({name:bal?'Balcony deck':'Porch roof',kind:bal?'pdeck':'proof',outline:routline,holes:dholes,
      O:T(0,0,zA),U:L3(1,0,0),V:L3(0,ca,-sa),lab:[LF/2,Sl*.5]});""")

# ---------------- dormer + chimney geometry (before the base)
rep("  /* ---------- base (grows to carry the porch deck) ---------- */",
"""  /* ---------- dormer and chimney: both sit on the front roof slope (ridge across the front) ---------- */
  const cth=Math.cos(th),sth=Math.sin(th),tth=Math.tan(th),AB0=span/2,AZ0=E+R;
  const Oa_l=AB0-sS*cth-(t/2)*sth,Oz_l=AZ0-sS*sth+(t/2)*cth,Zt0=Oz_l-Oa_l*tth+t/(2*cth);   // front roof panel: origin, and its top face z = Zt0 + y*tan
  const topAt=y=>Zt0+y*tth;
  const frontSlope=roof==='gable'&&ridge==='x';
  if((P.dormer||P.chimney)&&!frontSlope)warn.push('The dormer and chimney sit on the front roof slope, so use a gable roof with Gable faces set to Left & right.');
  let dorm=null,dormHalf=0,chimParts=null,chimTop=0;
  if(P.dormer&&frontSlope){
    const dW=Math.min(P.dW,W-30),dR=(dW/2)*tth,xl=W/2-dW/2,hmax=y=>(AB0-2-y-t/2)*tth-dR-t/cth;
    let yd=Math.min(Math.max(P.dPos/100*AB0,t+6),AB0),dH=Math.min(P.dH,hmax(yd)),moved=false;
    if(dH<12){yd=t+6;dH=Math.min(P.dH,hmax(yd));moved=true;}
    if(dH<12||dW<16)warn.push('The dormer does not fit on this roof. Make it narrower, or the roof steeper or deeper.');
    else{
      if(moved)warn.push('The dormer was moved down the roof slope so it fits under the ridge.');
      if(dH<P.dH-.01)warn.push('The dormer wall was shortened so its ridge stays under the main roof ridge.');
      const sld=t*(1+sth)/cth,Lsd=(dW/2)/cth,zbd=topAt(yd+t/2),apexZ=zbd+dH+dR;
      const dtabs=spread(4,dW-4,Math.min(tw,dW*.3));
      const dST=Lsd-t-3-(sS+t+3)>8?spread(sS+t+3,Lsd-t-3,Math.min(tw,Lsd*.4)):[];
      const plate=buildPoly([pt(0,0),pt(dW,0),pt(dW,dH),pt(dW/2,dH+dR),pt(0,dH)],
        [edgeFeat(dW,dtabs.map(([a,b])=>({p:a,q:b,d:-sld,tab:1})),k,false),plain(dH),edgeFeat(Lsd,tabsF(dST,t),k,true),edgeFeat(Lsd,tabsF(dST,t),k,false),plain(dH)]);
      const wd=Math.min(dW*.5,dW-14),hd=Math.min(dH-8,dW*.5);
      const dparts=[{name:'Dormer front',kind:'dormer',outline:plate,holes:wd>8&&hd>8?winHoles(dW/2,(dH-hd)/2,wd,hd,P.winStyle):[],O:[xl,yd,zbd],U:[1,0,0],V:[0,0,1],lab:[dW/2,Math.min(dH*.2,6)]}];
      const o_d=Math.min(P.ovS*.6,6),oe=Math.min(ovE*.5,7),y0e=yd-t/2-o_d;
      const mkD=(name,len,off,Vb,nb,ext)=>{
        const Oa=dW/2+ext*Vb[0]+t/2*nb[0],Oz=apexZ+ext*Vb[1]+t/2*nb[1];
        // back edge: where the panel's underside meets the top of the main roof
        const ub=v=>Math.max(o_d+t+3,(Oz+v*Vb[1]-(t/2)*nb[1]-Zt0)/tth-y0e);
        const U0=ub(0),U1=ub(len);
        const outline=buildPoly([pt(0,0),pt(U0,0),pt(U1,len),pt(0,len)],[plain(U0),plain(Math.hypot(U1-U0,len)),plain(U1),plain(len)]);
        dparts.push({name,kind:'droof',outline,holes:dST.map(([a,b])=>slot(o_d,o_d+t,a+off,b+off)),O:[xl+Oa,y0e,Oz],U:[0,1,0],V:[Vb[0],0,Vb[1]],lab:[Math.min(U0,U1)/2,len*.5]});};
      mkD('Dormer roof (left)',Lsd-sS+oe,-sS,[-cth,-sth],[-sth,cth],sS);
      mkD('Dormer roof (right)',Lsd+eX+oe,eX,[cth,-sth],[sth,cth],-eX);
      const vcd=(Oa_l-yd)/cth;
      dorm={parts:dparts,slots:dtabs.map(([a,b])=>slot(xl+a+P.ovS,xl+b+P.ovS,vcd-sld/2,vcd+sld/2))};
      dormHalf=dW/2;
    }
  }
  if(P.chimney&&frontSlope){
    const cw=Math.max(2*t+8,P.chW),cd=Math.max(2*t+8,P.chD),chH=Math.max(10,P.chH);
    let cx=W*P.chX/100;
    if(dormHalf&&Math.abs(cx-W/2)<dormHalf+cw/2+6)cx=W/2-dormHalf-cw/2-8;
    cx=Math.min(Math.max(cx,cw/2+4),W-cw/2-4);
    const yc0=Math.min(.55*AB0,AB0-cd-6);
    if(yc0<t+2)warn.push('The chimney does not fit on this roof slope. Make it smaller, or the roof deeper.');
    else{
      // front and back plates are vertical; the side plates are cut along the roof line. Corners are finger joints like the walls.
      const z0s=topAt(yc0),zf=topAt(yc0+t),zbk=topAt(yc0+cd),ztop=zbk+chH,Hf=ztop-zf,Hb=chH,vtop=ztop-z0s,extra=zf-z0s;
      const ftr=(L,so)=>fingers(L,fw,t,k,so),rv=a=>a.slice().reverse();
      const pl=(Wd,Hh)=>buildPoly([pt(0,0),pt(Wd,0),pt(Wd,Hh),pt(0,Hh)],[plain(Wd),ftr(Hh,false),plain(Wd),rv(ftr(Hh,false))]);
      const sidePoly=buildPoly([pt(0,0),pt(cd,cd*tth),pt(cd,vtop),pt(0,vtop)],[plain(cd/cth),ftr(Hb,true),plain(cd),[...rv(ftr(Hf,true)),{len:extra,depth:0}]]);
      chimParts=[
        {name:'Chimney front',kind:'chim',outline:pl(cw,Hf),holes:[],O:[cx-cw/2,yc0+t/2,zf],U:[1,0,0],V:[0,0,1],lab:[cw/2,Hf*.4]},
        {name:'Chimney back',kind:'chim',outline:pl(cw,Hb),holes:[],O:[cx-cw/2,yc0+cd-t/2,zbk],U:[1,0,0],V:[0,0,1],lab:[cw/2,Hb*.4]},
        {name:'Chimney side 1',kind:'chim',outline:sidePoly,holes:[],O:[cx-cw/2+t/2,yc0,z0s],U:[0,1,0],V:[0,0,1],lab:[cd/2,vtop*.45]},
        {name:'Chimney side 2',kind:'chim',outline:sidePoly,holes:[],O:[cx+cw/2-t/2,yc0,z0s],U:[0,1,0],V:[0,0,1],lab:[cd/2,vtop*.45]},
        {name:'Chimney cap',kind:'chim',outline:rect(0,0,cw+6,cd+6),holes:[],O:[cx-cw/2-3,yc0-3,ztop+t/2],U:[1,0,0],V:[0,1,0],lab:[(cw+6)/2,(cd+6)/2]}];
      chimTop=ztop+t;
    }
  }

  /* ---------- base (grows to carry the porch deck) ---------- */""")

# ---------------- roof: dormer slots on the front panel
rep("const mk=(name,len,off,Vb,nb,ext,ew,ac)=>{const h=[];","const mk=(name,len,off,Vb,nb,ext,ew,ac,extra)=>{const h=[...(extra||[])];")
rep("[-c,-s],[-s,c],sS,lowW,t/2);","[-c,-s],[-s,c],sS,lowW,t/2,dorm?dorm.slots:[]);")
rep("  if(porch)for(const p of porch.parts)add(p);","  if(porch)for(const p of porch.parts)add(p);\n  if(dorm)for(const p of dorm.parts)add(p);\n  if(chimParts)for(const p of chimParts)add(p);")
rep("  const H=t+E+(roof==='gable'?R+t/Math.cos(th):roof==='flat'?t:0);","  const H=Math.max(t+E+(roof==='gable'?R+t/Math.cos(th):roof==='flat'?t:0),chimTop?chimTop+t:0);")
rep("opens,openKey:opens.map(o=>o.w).join(','),porch:!!porch};","opens,openKey:opens.map(o=>o.w).join(','),porch:!!porch,dormer:!!dorm,chimney:!!chimParts};")
open(p,'w',encoding='utf8').write(s)
print('core ok')
