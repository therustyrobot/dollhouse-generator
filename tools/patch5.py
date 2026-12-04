import sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:100].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# defaults: counts replace the on/off flags ('auto' = one per room, exactly as before)
rep("winStyle:'panes',ww:46,wh:60,sill:30,sideWin:1,backWin:true,frontWin:true,","winStyle:'panes',ww:46,wh:60,sill:30,sideWin:1,frontWinN:'auto',backWinN:'auto',")
s=s.replace("backWin:true,","").replace("frontWin:true,","")
assert 'backWin:' not in s.split('<script id="core">')[1].split('function sanitize')[0]

# sanitize
rep("Q.sideWin=Math.round(c(P.sideWin,0,3));",
"""Q.sideWin=Math.round(c(P.sideWin,0,3));
  const wn=(v,old)=>(v==null||v===''||v==='auto')?(old===false?0:'auto'):Math.round(c(v,0,8));   // 'auto' = one per room; old saved settings had an on/off flag
  Q.frontWinN=wn(P.frontWinN,P.frontWin);Q.backWinN=wn(P.backWinN,P.backWin);""")

# door remembers the width of the room it sits in (for the round window above it)
rep("if(dw>10&&dh>10)door={w:F,c,dw,dh};}","if(dw>10&&dh>10)door={w:F,c,dw,dh,sw:hor?ds[1]-ds[0]:D-2*t};}")

# window layout
rep("""    const hor=w[0]==='y',u=un(w),fb=u==='front'||u==='back',on=u==='front'?P.frontWin:P.backWin,out=[];
    const lo=hor?xlo:ylo,hi=hor?xhi:yhi;
    if(hor&&fb){if(on)spans.forEach(([a,b])=>out.push({c:(a+b)/2,s:b-a}));return out;}
    let n;if(fb){if(!on)return out;n=Math.max(1,Math.round((hi-lo)/110));}else n=P.sideWin;
    for(let i=0;i<n;i++){const s=(hi-lo)/n;out.push({c:lo+s*(i+.5),s});}
    return out;};""",
"""    const hor=w[0]==='y',out=[];
    if(hor){   // front and back: 'auto' is one window per room; a number is spread over the rooms, never across a divider
      const n=w==='y0'?P.frontWinN:P.backWinN;
      if(n==='auto'){spans.forEach(([a,b])=>out.push({c:(a+b)/2,s:b-a}));return out;}
      if(n<=0)return out;
      const tot=spans.reduce((a,[x,y])=>a+(y-x),0),ideal=spans.map(([x,y])=>n*(y-x)/tot),cnt=ideal.map(Math.floor),mid=(spans.length-1)/2;
      const order=ideal.map((v,i)=>i).sort((i,j)=>(ideal[j]-cnt[j])-(ideal[i]-cnt[i])||Math.abs(i-mid)-Math.abs(j-mid));
      for(let q=n-cnt.reduce((a,b)=>a+b,0),i=0;q>0;q--,i++)cnt[order[i%order.length]]++;
      spans.forEach(([a,b],i)=>{for(let j=0;j<cnt[i];j++){const sp=(b-a)/cnt[i];out.push({c:a+sp*(j+.5),s:sp});}});
      return out;}
    const n=P.sideWin,lo=ylo,hi=yhi;
    for(let i=0;i<n;i++){const sp=(hi-lo)/n;out.push({c:lo+sp*(i+.5),s:sp});}
    return out;};
  for(const w of['y0','y1'])if(exists(w)&&winSpecs(w).some(q=>q.s-12<8))warn.push(`Some ${un(w)} windows are too crowded to fit, so they were left out. Make the house wider or choose fewer.`);""")

# wall builder: the round window above the door is independent of the window count
rep("""    for(let f=0;f<N;f++)for(const s of specs){const ww=Math.min(P.ww,s.s-12);if(ww<8||winH<8)continue;
      if(isF&&door&&f===0&&Math.abs(s.c-door.c)<door.dw/2+ww/2+6)continue;
      if(isF&&door&&f>0&&P.roundWin&&Math.abs(s.c-door.c)<1){const d=Math.min(ww*1.15,winH,s.s-12);h.push(...winHoles(s.c,zb(f)+sill+(winH-d)/2,d,d,'round'));continue;}
      h.push(...winHoles(s.c,zb(f)+sill,ww,winH,P.winStyle));}""",
"""    const rd=isF&&door&&P.roundWin?Math.min(P.ww*1.15,winH,door.sw-12):0;   // round window above the door, upper floors
    for(let f=0;f<N;f++){
      for(const s of specs){const ww=Math.min(P.ww,s.s-12);if(ww<8||winH<8)continue;
        if(isF&&door&&f===0&&Math.abs(s.c-door.c)<door.dw/2+ww/2+6)continue;
        if(f>0&&rd>=8&&Math.abs(s.c-door.c)<rd/2+ww/2+6)continue;
        h.push(...winHoles(s.c,zb(f)+sill,ww,winH,P.winStyle));}
      if(f>0&&rd>=8)h.push(...winHoles(door.c,zb(f)+sill+(winH-rd)/2,rd,rd,'round'));}""")

# UI
OPT="<option value=\"auto\">Auto (1 per room)</option>"+"".join(f"<option>{i}</option>" for i in range(7))
rep("""        <label class="f">Side windows / floor<select data-k="sideWin" id="sideWin"><option>0</option><option>1</option><option>2</option><option>3</option></select></label>
        <label class="c"><input type="checkbox" data-k="backWin" id="backWin"> Back windows</label>
        <label class="c"><input type="checkbox" data-k="gableWin" id="gableWin"> Attic window</label>
        <label class="c"><input type="checkbox" data-k="frontWin" id="frontWin"> Front windows</label>
        <label class="c"><input type="checkbox" data-k="door" id="door"> Front door</label>""",
f"""        <label class="f">Front windows / floor<select data-k="frontWinN" id="frontWinN">{OPT}</select></label>
        <label class="f">Back windows / floor<select data-k="backWinN" id="backWinN">{OPT}</select></label>
        <label class="f">Side windows / floor<select data-k="sideWin" id="sideWin"><option>0</option><option>1</option><option>2</option><option>3</option></select></label>
        <label class="c"><input type="checkbox" data-k="gableWin" id="gableWin"> Attic window</label>
        <label class="c full"><input type="checkbox" data-k="door" id="door"> Front door</label>""")
rep("  for(const id of['pZ','pPitch'])","  $('frontWinN').disabled=P.openF;$('backWinN').disabled=P.openB;\n  for(const id of['pZ','pPitch'])")
# saved settings from older versions: the on/off flags become a count of 0
rep("delete s.open;delete s.openSide;","if(s.frontWin===false&&s.frontWinN===undefined)s.frontWinN=0;if(s.backWin===false&&s.backWinN===undefined)s.backWinN=0;delete s.frontWin;delete s.backWin;delete s.open;delete s.openSide;")
open(p,'w',encoding='utf8').write(s)
print('ok')
