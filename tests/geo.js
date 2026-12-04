const fs=require('fs');const html=fs.readFileSync(require('path').join(__dirname,'..','index.html'),'utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF;global.PRESETS=PRESETS');
Object.assign(DEF,JSON.parse(process.env.X||'{}'));
const cross=(a,b,c)=>(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
const segX=(a,b,c,d)=>{const d1=cross(a,b,c),d2=cross(a,b,d),d3=cross(c,d,a),d4=cross(c,d,b);return((d1>1e-9&&d2<-1e-9)||(d1<-1e-9&&d2>1e-9))&&((d3>1e-9&&d4<-1e-9)||(d3<-1e-9&&d4>1e-9));};
const loopX=(A,B,same)=>{const n=A.length,m=B.length;for(let i=0;i<n;i++)for(let j=0;j<m;j++){if(same&&(j<=i+1&&!(i===0&&j===m-1)))continue;if(same&&i===0&&j===n-1)continue;
  if(segX(A[i],A[(i+1)%n],B[j],B[(j+1)%m]))return true;}return false;};
const pip=(p,poly)=>{let c=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a.y>p.y)!=(b.y>p.y)&&p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x)c=!c;}return c;};
let bad=0,n=0;const seen={};
function chk(P,label){const g=generate(P);n++;
  for(const p of g.parts){
    if(loopX(p.outline,p.outline,true)){const key='SELF '+p.name+' '+label;if(!seen[p.name+'S']){seen[p.name+'S']=1;console.log(key);}bad++;}
    for(let i=0;i<p.holes.length;i++){const h=p.holes[i];if(h.slot){const cx=h.reduce((a,q)=>a+q.x,0)/h.length,cy=h.reduce((a,q)=>a+q.y,0)/h.length;if(!pip({x:cx,y:cy},p.outline)){bad++;if(!seen[p.name+'SO']){seen[p.name+'SO']=1;console.log('SLOT-OUTSIDE',p.name,label);}}}
      if(!pip(h[0],p.outline)&&!h.slot){const key='HOLE-OUTSIDE '+p.name+' '+label;if(!seen[p.name+'O'+i%3]){seen[p.name+'O'+i%3]=1;console.log(key);}bad++;}
      if(loopX(h,p.outline,false)){if(!seen[p.name+'X']){seen[p.name+'X']=1;console.log('HOLE-X-OUTLINE',p.name,label);}bad++;}
      for(let j=i+1;j<p.holes.length;j++)if(loopX(h,p.holes[j],false)){if(!seen[p.name+'H']){seen[p.name+'H']=1;console.log('HOLE-X-HOLE',p.name,label);}bad++;}}}}
for(const k in PRESETS)chk({...DEF,...PRESETS[k]},'preset-'+k);
for(let m=0;m<16;m++)for(const gable of['front','side'])for(const roof of['gable','flat','none'])
for(const N of[1,2,3])for(const rooms of[1,2,3])for(const porch of[false,true])
  chk({...DEF,openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8),gable,roof,N,rooms,porch,pSideRail:porch},`m${m}/${gable}/${roof}/N${N}/r${rooms}/porch${porch}`);
for(let m=0;m<16;m++)for(const gable of['front','side'])for(const N of[1,2,3])for(const [porch,pBalcony] of[[false,false],[true,false],[true,true]])for(const pStyle of['slat','turned','straight','solid'])
  chk({...DEF,openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8),gable,roof:'gable',N,rooms:[1,3,2][N%3],porch,pBalcony,dormer:true,chimney:true,roundWin:true,pStyle,pSideRail:true,pBracket:pStyle==='turned'?14:0,pitch:[22,30,38,48][N]},`feat m${m}/${gable}/N${N}/${porch}${pBalcony}/${pStyle}`);
for(const dW of[20,50,100,160])for(const dPos of[5,25,60,95])for(const pitch of[18,30,45,65])chk({...DEF,...PRESETS.balcony,dW,dPos,pitch},`dormer ${dW}/${dPos}/${pitch}`);
for(let m=0;m<16;m++)for(const rooms of[1,2,3,4])for(const N of[1,2])for(const fN of['auto',0,1,2,3,5,6])for(const [door,roundWin,porch] of[[true,true,true],[true,false,false],[false,false,false]])
  chk({...DEF,openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8),rooms,N,frontWinN:fN,backWinN:[6,'auto',2,0,1,4,3][(rooms+N+(''+fN).length)%7],door,roundWin,porch,pBalcony:porch&&N>1,gable:rooms%2?'side':'front'},`wins m${m}/r${rooms}/N${N}/f${fN}/${door}${roundWin}${porch}`);
console.log('checked',n,'problems',bad);
// preview (no-tab) model must also be clean
let nb=0;
for(let m=0;m<16;m++)for(const gable of['front','side'])for(const roof of['gable','flat','none'])for(const N of[1,2])for(const porch of[false,true]){
  const os=m;const g=generate({...DEF,openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8),gable,roof,N,rooms:2,porch,pSideRail:porch},{noTabs:true});
  for(const p of g.parts){if(loopX(p.outline,p.outline,true)){nb++;console.log('NOTAB SELF',p.name,os,gable,roof,porch);}
    for(const q of p.outline)if(!isFinite(q.x)||!isFinite(q.y)){nb++;console.log('NaN',p.name);}}}
console.log('notab problems',nb);
