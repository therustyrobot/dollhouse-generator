const fs=require('fs');const html=fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.pack=pack;global.DEF=DEF;global.PRESETS=PRESETS;global.sheetDXF=sheetDXF;global.sheetSVG=sheetSVG');
Object.assign(DEF,JSON.parse(process.env.X||'{}'));
const pip=(p,poly)=>{let c=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a.y>p.y)!=(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)c=!c;}return c;};
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
let total=0,fails=0;
function check(P,label,verbose){
  let g;try{g=generate(P);}catch(e){console.log('THROW',label,e.message);fails++;return;}
  let bad=0,tot=0;
  for(const p of g.parts){
    for(const q of p.outline)if(!isFinite(q.x)||!isFinite(q.y)){console.log('NaN',label,p.name);fails++;break;}
    for(const h of p.holes){if(!h.slot)continue;tot++;
      const xs=h.map(q=>q.x),ys=h.map(q=>q.y),cu=(Math.max(...xs)+Math.min(...xs))/2,cv=(Math.max(...ys)+Math.min(...ys))/2;
      const c=[0,1,2].map(i=>p.O[i]+cu*p.U[i]+cv*p.V[i]);
      let ok=false;for(const o of g.parts){if(o===p)continue;const n=cr(o.U,o.V),d=sub(c,o.O);
        if(Math.abs(dot(d,n))>0.3)continue;const q={x:dot(d,o.U),y:dot(d,o.V)};
        if(pip(q,o.outline)&&!o.holes.some(hl=>!hl.slot&&pip(q,hl))){ok=true;break;}}
      if(!ok){bad++;if(bad<4)console.log(label,'UNFILLED slot in',p.name,c.map(v=>v.toFixed(1)).join(','));}}}
  // every tab-bearing part should have found a slot: also check that porch parts exist when requested
  if(P.porch&&g.F&&!g.porch){console.log('NOPORCH',label);fails++;}
  const sh=pack(g.parts,g.P.sheetW,g.P.sheetH,g.P.gap);
  for(const s of sh)for(let i=0;i<s.items.length;i++){for(let j=i+1;j<s.items.length;j++){const a=s.items[i],b=s.items[j];if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h){console.log('OVERLAP',label);fails++;}}
    const it=s.items[i];if(it.x+it.w>s.W+1e-6||it.y+it.h>s.H+1e-6){console.log('OUT',label,it.p.name);fails++;}}
  total++;if(bad)fails++;
  if(verbose||bad)console.log(label,'slots',tot,'unfilled',bad,'parts',g.parts.length,'sheets',sh.length,g.openKind,g.warn.join(' | '));
  return g;
}
for(const k in PRESETS)check({...DEF,...PRESETS[k]},'preset-'+k,true);
let n=0;
const OS=m=>({openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8)});
for(let m=0;m<16;m++)for(const gable of['front','side'])for(const roof of['gable','flat','none'])
for(const N of[1,2,3])for(const rooms of[1,2,3])for(const porch of[false,true])for(const door of[true,false]){
  n++;check({...DEF,...OS(m),gable,roof,N,rooms,porch,door,pSideRail:porch&&N===2,pStyle:['turned','straight','solid'][n%3]},`m${m}/${gable}/${roof}/N${N}/r${rooms}/porch${porch}/door${door}`);}
for(const ps of[4,10,20,30])for(const w of[120,200,400])check({...DEF,openF:false,gable:'front',W:w,D:w,porch:true,pDepth:ps,pBracket:20,pSideRail:true},`porchsize ${ps}/${w}`);
for(const pitch of[15,30,45,60,70])for(const m of[0,2,3,8])check({...DEF,pitch,...OS(m),openF:m&1?true:false,porch:true},'pitch'+pitch+'/m'+m);
for(const ovE of[0,2,12])for(const pitch of[20,45,70])check({...DEF,...OS(3),gable:'front',roof:'gable',ovE,pitch,N:2},`eave-tabs ovE${ovE} p${pitch}`);
// new features: balcony, dormer, chimney, round window, door shape, railing styles
let n2=0;
for(let m=0;m<16;m++)for(const gable of['front','side'])for(const roof of['gable','flat'])for(const N of[1,2,3])
for(const [porch,pBalcony] of[[false,false],[true,false],[true,true]])for(const dormer of[false,true])for(const chimney of[false,true]){
  n2++;check({...DEF,...OS(m),gable,roof,N,rooms:[1,3,2][n2%3],porch,pBalcony,dormer,chimney,roundWin:n2%2===0,doorStyle:n2%3?'arch':'rect',pStyle:['slat','turned','straight','solid'][n2%4],pSideRail:n2%2===1,pitch:[22,30,38,48][n2%4],pBracket:n2%5?0:14},`new m${m}/${gable}/${roof}/N${N}/porch${porch}${pBalcony?'+bal':''}/d${dormer}/c${chimney}`);}
console.log('feature combos',n2);
const gb=check({...DEF,...PRESETS.balcony},'preset-balcony',true);console.log(gb.parts.map(p=>p.name).join(', '));
for(const dW of[20,50,100,160])for(const dPos of[5,25,60,95])for(const pitch of[18,30,45,65])check({...DEF,...PRESETS.balcony,dW,dPos,pitch,D:[120,170,260][dW%3]},`dormer ${dW}/${dPos}/${pitch}`);
// window counts on front and back
let n3=0;
for(let m=0;m<16;m++)for(const rooms of[1,2,3,4])for(const N of[1,2,3])for(const fN of['auto',0,1,2,3,5,6])for(const [door,roundWin,porch] of[[true,true,true],[true,false,false],[false,false,false]]){
  n3++;check({...DEF,...OS(m),rooms,N,frontWinN:fN,backWinN:[6,'auto',2,0,1,4,3][n3%7],door,roundWin,porch,pBalcony:porch&&N>1,gable:n3%2?'side':'front',dormer:false},`wins m${m}/r${rooms}/N${N}/f${fN}/door${door}`);}
console.log('window-count combos',n3);
console.log('combos checked',total,'failures',fails);
// summary of a closed gable-front house with porch
const g=check({...DEF,...PRESETS.cottage},'cottage');
console.log(g.parts.map(p=>p.name).join(', '));
