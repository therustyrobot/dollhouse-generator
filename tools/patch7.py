import sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:110].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# ---- UI block, after Windows & doors, before Porch
rep("""    <details open>
      <summary>Porch</summary>""","""    <details open>
      <summary>Exterior details</summary>
      <div class="grid">
        <label class="c full"><input type="checkbox" data-k="trim" id="trim"> Raised frames around windows and doors (glue-on)</label>
        <label class="f">Frame width<input type="number" data-k="trimW" data-len="1" id="trimW"></label>
        <label class="c"><input type="checkbox" data-k="trimSill" id="trimSill"> Sill ledge under windows</label>
        <label class="c full"><input type="checkbox" data-k="shutters" id="shutters"> Shutters beside windows (glue-on)</label>
        <label class="f">Shutter width (max)<input type="number" data-k="shW" data-len="1" id="shW"></label>
        <label class="f">Shutter style<select data-k="shStyle" id="shStyle"><option value="louvers">Engraved louvers</option><option value="planks">Engraved planks</option><option value="plain">Plain</option></select></label>
        <label class="f">Siding engraving<select data-k="siding" id="siding"><option value="none">None</option><option value="lap">Horizontal lap siding</option><option value="vertical">Vertical board &amp; batten</option></select></label>
        <label class="f">Board spacing<input type="number" data-k="sdGap" data-len="1" id="sdGap"></label>
        <label class="f">Shingle engraving<select data-k="shingles" id="shingles"><option value="none">None</option><option value="square">Square shingles</option><option value="scallop">Scalloped (fish-scale)</option></select></label>
        <label class="f">Shingle row height<input type="number" data-k="shRow" data-len="1" id="shRow"></label>
        <label class="f">Shingle width<input type="number" data-k="shWd" data-len="1" id="shWd"></label>
        <p class="sub full">Frames, sill ledges and shutters are flat pieces the same thickness as your material: glue them to the outside of the wall. Shutters shrink to fit between windows. Siding goes on the walls (and dormer), shingles on the roof panels. Engraved lines are on the face that ends up outside, so those parts are drawn mirrored on the sheets where needed. Lines stay clear of windows, doors and joints.</p>
      </div>
    </details>

    <details open>
      <summary>Porch</summary>""")

rep("  for(const id of['chW','chD','chH','chX'])$(id).disabled=!P.chimney;",
"""  for(const id of['chW','chD','chH','chX'])$(id).disabled=!P.chimney;
  for(const id of['trimW','trimSill'])$(id).disabled=!P.trim;
  for(const id of['shW','shStyle'])$(id).disabled=!P.shutters;
  $('sdGap').disabled=P.siding==='none';
  for(const id of['shRow','shWd'])$(id).disabled=P.shingles==='none';""")

# ---- assembly note
rep("<li>Dormer: push the front plate","<li>Frames, sill ledges and shutters are flat pieces: glue them to the outside of the wall, frames flush around each opening. Engraving: put the sheet in with the face you want showing up, the engraved face is the outside.</li>\n    <li>Dormer: push the front plate")

# ---- preview: hide, draw order, engraving lines
rep("const hide=k=>((k==='roof'||k==='proof'||k==='droof'||k==='dormer'||k==='chim')&&hr)||((k==='front'||k==='porch'||k==='porch2'||k==='pdeck')&&hf);",
    "const hide=p=>{const k=p.kind;return((k==='roof'||k==='proof'||k==='droof'||k==='dormer'||k==='chim')&&hr)||((k==='front'||k==='porch'||k==='porch2'||k==='pdeck'||((k==='trim'||k==='shutter')&&p.wall===model.F))&&hf);};")
rep("""  const prio=k=>k==='base'?-2:k==='porch'?pb:(k==='proof'||k==='pdeck')?pb+(above?.5:0):k==='porch2'?pb+(above?.75:0)
    :!above?0:k==='roof'?1:k==='chim'?1.3:k==='dormer'?1.5:k==='droof'?1.6:0;""",
"""  const prio=p=>{const k=p.kind;
    if(k==='trim'||k==='shutter')return rot(p.ext[0],p.ext[1],p.ext[2])[1]<0?.1:-.1;   // glued to the outside: after its wall when the outside faces us, before it when not
    return k==='base'?-2:k==='porch'?pb:(k==='proof'||k==='pdeck')?pb+(above?.5:0):k==='porch2'?pb+(above?.75:0)
      :!above?0:k==='roof'?1:k==='chim'?1.3:k==='dormer'?1.5:k==='droof'?1.6:0;};""")
rep("for(const p of viewModel.parts){if(hide(p.kind))continue;","for(const p of viewModel.parts){if(hide(p))continue;")
rep("""    const nu_=Math.min(6,Math.max(1,Math.ceil(p.bw/36))),nv_=Math.min(6,Math.max(1,Math.ceil(p.bh/36)));""",
"""    const nu_=Math.min(6,Math.max(1,Math.ceil(p.bw/36))),nv_=Math.min(6,Math.max(1,Math.ceil(p.bh/36)));
    const showEng=p.eng&&p.ext&&rot(p.ext[0],p.ext[1],p.ext[2])[1]<-.02;   // engraving is on the outside face: only draw it when that face is turned to us
    if(showEng&&!p._eb)p._eb=p.eng.map(l=>{let a=1/0,b=1/0,c=-1/0,d=-1/0;for(const q of l){a=Math.min(a,q.x);b=Math.min(b,q.y);c=Math.max(c,q.x);d=Math.max(d,q.y);}return[a,b,c,d];});""")
rep("""      items.push({g:prio(p.kind),d:c[2],quad:[m3(u0,v0),m3(u1,v0),m3(u1,v1),m3(u0,v1)].map(proj),loops,col});}""",
"""      let lines=null;if(showEng){lines=[];p.eng.forEach((l,n)=>{const e=p._eb[n];if(e[2]>=u0&&e[0]<=u1&&e[3]>=v0&&e[1]<=v1)lines.push(l.map(q=>proj(m3(q.x,q.y))));});}
      items.push({g:prio(p),d:c[2],quad:[m3(u0,v0),m3(u1,v0),m3(u1,v1),m3(u0,v1)].map(proj),loops,col,lines});}""")
rep("""    ctx.fillStyle=it.col;ctx.fill('evenodd');ctx.stroke();ctx.restore();}""",
"""    ctx.fillStyle=it.col;ctx.fill('evenodd');ctx.stroke();
    if(it.lines&&it.lines.length){ctx.beginPath();for(const l of it.lines)l.forEach((q,i)=>i?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]));ctx.strokeStyle='rgba(70,38,12,.5)';ctx.lineWidth=.7;ctx.stroke();}
    ctx.restore();}""")
open(p,'w',encoding='utf8').write(s)
print('ui ok')
