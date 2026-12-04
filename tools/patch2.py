import sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:90].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# header presets
rep('<button data-preset="box">Room box</button>','<button data-preset="walk">Open front &amp; back</button>\n    <button data-preset="box">Room box</button>')

# size grid: Stories up front, clearer labels
rep('''        <label class="f">Room height<input type="number" data-k="Hc" data-len="1" id="Hc"></label>
        <label class="f">Floors<select data-k="N" id="N"><option>1</option><option>2</option><option>3</option><option>4</option></select></label>
        <label class="f">Rooms per floor<select data-k="rooms" id="rooms">''',
'''        <label class="f">Stories<select data-k="N" id="N"><option value="1">1 (single story)</option><option value="2">2 (second story)</option><option value="3">3</option><option value="4">4</option></select></label>
        <label class="f">Height of each story<input type="number" data-k="Hc" data-len="1" id="Hc"></label>
        <label class="f">Rooms per story<select data-k="rooms" id="rooms">''')

# open walls control
a=s.index('          <p class="sub">Open wall (diorama)</p>')
b=s.index('          <p class="sub" id="openNote"')
s=s[:a]+'''          <p class="sub">Open walls (diorama): tick any combination</p>
          <div class="seg" role="group" aria-label="Open walls">
            <label><input type="checkbox" data-k="openF"><span>Front</span></label>
            <label><input type="checkbox" data-k="openB"><span>Back</span></label>
            <label><input type="checkbox" data-k="openL"><span>Left</span></label>
            <label><input type="checkbox" data-k="openR"><span>Right</span></label>
          </div>
'''+s[b:]
s=s.replace('<summary>Open wall &amp; roof</summary>','<summary>Open walls &amp; roof</summary>')

# assembly note
rep('<li>Add the remaining wall, then drop room dividers into their slots from the open side, ground floor first.</li>',
    '<li>Add the remaining walls, then drop room dividers into their slots from an open side, ground floor first. If both gable ends are open, the roof sits on tabs along the two long walls instead.</li>')

# DEF + presets
rep("openSide:'front',gable:'front',roof:'gable',pitch:38,ovE:12","openF:true,openB:false,openL:false,openR:false,gable:'front',roof:'gable',pitch:38,ovE:12")
a=s.index("const PRESETS={")
b=s.index("const pt=(x,y)=>")
s=s[:a]+"""const PRESETS={
 cottage:{W:220,D:250,Hc:120,N:2,rooms:2,openF:false,openB:false,openL:false,openR:true,gable:'front',roof:'gable',pitch:38,porch:true,pDepth:55,frontWin:true,backWin:true,sideWin:1,door:true,divDoor:true},
 house:{W:240,D:220,Hc:120,N:2,rooms:2,openF:true,openB:false,openL:false,openR:false,gable:'front',roof:'gable',pitch:38,porch:false,sideWin:1,backWin:true,divDoor:true},
 walk:{W:240,D:200,Hc:120,N:2,rooms:2,openF:true,openB:true,openL:false,openR:false,gable:'side',roof:'gable',pitch:38,porch:false,sideWin:1,backWin:true,divDoor:true},
 box:{W:250,D:180,Hc:150,N:1,rooms:1,openF:true,openB:false,openL:false,openR:false,gable:'front',roof:'none',porch:false,sideWin:1,backWin:true,divDoor:false},
 town:{W:180,D:200,Hc:110,N:3,rooms:1,openF:false,openB:false,openL:false,openR:false,gable:'front',roof:'gable',pitch:45,porch:true,pDepth:45,frontWin:true,backWin:true,door:true,sideWin:1}};

"""+s[b:]

# storage migration
rep("if(s){if(!s.openSide)s.openSide=s.open===false?'none':'front';delete s.open;P={...DEF,...s};}",
    "if(s){if(s.openF===undefined){const o=s.openSide||(s.open===false?'none':'front');s.openF=o==='front';s.openL=o==='left';s.openR=o==='right';s.openB=false;}delete s.open;delete s.openSide;P={...DEF,...s};}")

# camera default
rep("let lastOS=null;","let lastKey=null;")
rep("const yawFor=os=>os==='right'?0.62:-0.62;",
"""// default camera: look at the open walls from the front half of the house when we can
function yawFor(m){
  const n=[0,0];for(const o of(m&&m.opens)||[]){n[0]+=o.w==='x1'?1:o.w==='x0'?-1:0;n[1]+=o.w==='y1'?1:o.w==='y0'?-1:0;}
  if(Math.hypot(n[0],n[1])<.1){n[0]=0;n[1]=-1;}
  const a=Math.atan2(n[1],n[0]);let best=null;
  for(const d of[.62,-.62]){const c=[Math.cos(a+d),Math.sin(a+d)],key=c[1]*10-c[0];if(!best||key<best.key)best={key,c};}
  return Math.atan2(-best.c[0],-best.c[1]);
}""")
rep("view.yaw=yawFor(model.os);}","view.yaw=yawFor(model);}")
rep("if(model.os!==lastOS){lastOS=model.os;","if(model.openKey!==lastKey){lastKey=model.openKey;")
rep("fillInputs();lastOS=null;update();","fillInputs();lastKey=null;update();")
rep("view={yaw:yawFor(model&&model.os),pitch:0.42,zoom:1};","view={yaw:yawFor(model),pitch:0.42,zoom:1};")

# note text
a=s.index("function openText(m){")
b=s.index("function update(){")
s=s[:a]+"""function openText(m){
  const o=m.opens;
  if(!o.length)return'Closed: all four walls in place, with a door on the front.';
  const kt={gable:'gable end',eave:'long eave wall',wall:'wall'};
  let t='Open: '+o.map(x=>`${x.name} (${kt[x.kind]})`).join(', ')+'.';
  if((m.P.openL||m.P.openR)&&m.P.rooms>1)t+=' Tip: set Rooms to 1 for a clear view in from the side.';
  return t;
}
"""+s[b:]

# README
rep("${model.os==='none'?'closed':'open '+model.os+' wall'}","${model.opens.length?'open: '+model.opens.map(o=>o.name).join(', '):'closed'}")
open(p,'w',encoding='utf8').write(s)
print('ui ok')
