import sys
p='/home/claude/dollhouse/index.html'
s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    n=s.count(old)
    if n!=cnt:
        print('MISMATCH',n,'for:',old[:100].replace('\n','|'));sys.exit(1)
    s=s.replace(old,new)

# ---- header preset button
rep('<button data-preset="cottage">Cottage with porch</button>','<button data-preset="balcony">Balcony house</button>\n    <button data-preset="cottage">Cottage with porch</button>')

# ---- windows & doors
rep('''        <label class="f">Door height<input type="number" data-k="dh" data-len="1" id="dh"></label>
''','''        <label class="f">Door height<input type="number" data-k="dh" data-len="1" id="dh"></label>
        <label class="f">Door shape<select data-k="doorStyle" id="doorStyle"><option value="arch">Arched (round top)</option><option value="rect">Rectangular</option></select></label>
        <label class="c"><input type="checkbox" data-k="roundWin" id="roundWin"> Round window above the door</label>
''')

# ---- roof details group
rep('''    <details open>
      <summary>Windows &amp; doors</summary>''','''    <details open>
      <summary>Roof details</summary>
      <div class="grid">
        <label class="c full"><input type="checkbox" data-k="dormer" id="dormer"> Dormer (small gable) on the front slope</label>
        <label class="f">Dormer width<input type="number" data-k="dW" data-len="1" id="dW"></label>
        <label class="f">Dormer wall height<input type="number" data-k="dH" data-len="1" id="dH"></label>
        <label class="f full">Position up the slope (%)<input type="number" data-k="dPos" id="dPos" min="5" max="95"></label>
        <label class="c full"><input type="checkbox" data-k="chimney" id="chimney"> Chimney on the front slope</label>
        <label class="f">Chimney width<input type="number" data-k="chW" data-len="1" id="chW"></label>
        <label class="f">Chimney depth<input type="number" data-k="chD" data-len="1" id="chD"></label>
        <label class="f">Height above roof<input type="number" data-k="chH" data-len="1" id="chH"></label>
        <label class="f">Position from left (%)<input type="number" data-k="chX" id="chX" min="3" max="97"></label>
        <p class="sub full">Both sit on the front roof slope, so set Gable faces to Left &amp; right. The dormer is tabbed through the roof; its wall is shortened if it would poke above the ridge, so steeper or deeper roofs allow a taller dormer. The chimney is four finger-jointed plates cut to the roof angle, glued on, with a cap.</p>
      </div>
    </details>

    <details open>
      <summary>Windows &amp; doors</summary>''')

# ---- porch controls
rep('''        <label class="c full"><input type="checkbox" data-k="porch" id="porch"> Add a porch to the front wall</label>
''','''        <label class="c full"><input type="checkbox" data-k="porch" id="porch"> Add a porch to the front wall</label>
        <label class="c full"><input type="checkbox" data-k="pBalcony" id="pBalcony"> Balcony over the porch (flat deck at the second floor, with railing; needs 2+ stories)</label>
''')
rep('<label class="f">Spindles<select data-k="pStyle" id="pStyle"><option value="turned">Turned</option><option value="straight">Straight</option><option value="solid">None (solid rail)</option></select></label>',
    '<label class="f">Railing style<select data-k="pStyle" id="pStyle"><option value="slat">Flat slats (banister)</option><option value="turned">Turned spindles</option><option value="straight">Straight spindles</option><option value="solid">Solid panel</option></select></label>')
rep('<label class="f">Spindle spacing<input','<label class="f">Opening / spindle spacing<input')
rep('The entry gap lines up with the door. Set bracket size to 0 for plain posts.</p>','The entry gap lines up with the door. With the balcony on, the deck replaces the shed roof and a railing stands on it; bracket size 0 gives plain square posts.</p>')

# ---- defaults and presets
rep("porch:false,pDepth:55,pZ:100,pPitch:14,pPost:10,pRail:28,pStyle:'turned',pSpindle:9,pBracket:14,pSideRail:false,",
    "doorStyle:'arch',roundWin:false,porch:false,pBalcony:false,pDepth:55,pZ:100,pPitch:14,pPost:10,pRail:28,pStyle:'slat',pSpindle:12,pBracket:0,pSideRail:false,\ndormer:false,dW:50,dH:30,dPos:25,chimney:false,chW:16,chD:16,chH:30,chX:16,")
rep("const PRESETS={\n","""const PRESETS={
 balcony:{W:200,D:170,Hc:95,N:2,rooms:3,openF:false,openB:true,openL:false,openR:false,gable:'side',roof:'gable',pitch:36,ovE:24,ovS:8,
  winStyle:'panes',ww:38,wh:44,sill:24,sideWin:1,backWin:true,frontWin:true,door:true,dw:34,dh:70,doorStyle:'arch',roundWin:true,gableWin:false,divDoor:true,ddw:30,ddh:62,
  porch:true,pBalcony:true,pDepth:40,pPost:8,pRail:24,pStyle:'slat',pSpindle:11,pBracket:0,pSideRail:true,
  dormer:true,dW:48,dH:34,dPos:15,chimney:true,chW:16,chD:16,chH:30,chX:16},
""")
rep("porch:true,pDepth:55,frontWin:true,backWin:true,sideWin:1,door:true,divDoor:true},","porch:true,pDepth:55,pStyle:'turned',pSpindle:9,pBracket:14,frontWin:true,backWin:true,sideWin:1,door:true,divDoor:true},")
rep("pitch:45,porch:true,pDepth:45,frontWin:true,","pitch:45,porch:true,pDepth:45,pStyle:'turned',pSpindle:9,pBracket:14,frontWin:true,")

# ---- preview: tones, hide groups, draw order
rep("porch:[226,190,138],proof:[168,92,58]};","porch:[226,190,138],porch2:[226,190,138],pdeck:[226,190,138],proof:[168,92,58],dormer:[221,182,128],droof:[176,98,62],chim:[214,170,120]};")
rep("const hide=k=>((k==='roof'||k==='proof')&&hr)||((k==='front'||k==='porch')&&hf);",
    "const hide=k=>((k==='roof'||k==='proof'||k==='droof'||k==='dormer'||k==='chim')&&hr)||((k==='front'||k==='porch'||k==='porch2'||k==='pdeck')&&hf);")
rep("const above=view.pitch>0.05,prio=k=>k==='base'?-2:k==='porch'?(porchFront?2:-1):k==='proof'?(porchFront?2:-1)+(above?.5:0):(k==='roof'&&above)?1:0;",
"""const above=view.pitch>0.05,pb=porchFront?2:-1;
  const prio=k=>k==='base'?-2:k==='porch'?pb:(k==='proof'||k==='pdeck')?pb+(above?.5:0):k==='porch2'?pb+(above?.75:0)
    :!above?0:k==='roof'?1:k==='chim'?1.3:k==='dormer'?1.5:k==='droof'?1.6:0;""")

# ---- greyed-out inputs
rep("  try{localStorage.setItem('dollhouse-gen',JSON.stringify(P));}catch(e){}",
"""  for(const id of['pZ','pPitch'])$(id).disabled=!P.porch||(P.pBalcony&&P.N>1);
  for(const id of['dW','dH','dPos'])$(id).disabled=!P.dormer;
  for(const id of['chW','chD','chH','chX'])$(id).disabled=!P.chimney;
  try{localStorage.setItem('dollhouse-gen',JSON.stringify(P));}catch(e){}""")

# ---- assembly note
rep('A little glue on the post tops and railing ends keeps it tight.</li>','A little glue on the post tops and railing ends keeps it tight. With a balcony, the flat deck goes on the same way and its railings stand in the slots on top.</li>\n    <li>Dormer: push the front plate\'s bottom tabs through the slots in the front roof slope, then add its two roof pieces. Chimney: join the four plates at their fingers, glue the chimney onto the roof, then glue on the cap.</li>')
open(p,'w',encoding='utf8').write(s)
print('ui ok')
