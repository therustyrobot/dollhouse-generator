const fs=require('fs');const h=fs.readFileSync(process.env.F||require('path').join(__dirname,'..','index.html'),'utf8');const c=h.match(/<script id="core">([\s\S]*?)<\/script>/)[1];const m={};new Function('m',c+';m.generate=generate;m.DEF=DEF;')(m);
for(const [W,rooms,n,door] of[[240,1,4,false],[240,1,5,false],[240,1,6,false],[200,1,4,false],[300,2,4,false],[300,2,5,false],[240,3,6,false],[240,1,3,false]]){
  const g=m.generate({...m.DEF,winStyle:'rect',W,rooms,N:1,openF:false,openB:false,openL:false,openR:true,door,roundWin:false,gable:'side',frontWinN:n,backWinN:0});
  const wl=g.parts.find(p=>p.name==='Front wall');const xlo=3,xhi=W;
  const iv=wl.holes.filter(x=>!x.slot).map(q=>{const xs=q.map(v=>v.x);return[Math.min(...xs),Math.max(...xs)]}).sort((a,b)=>a[0]-b[0]);
  const gaps=[];let prev=xlo;for(const[a,b]of iv){gaps.push((a-prev).toFixed(1));prev=b;}gaps.push((xhi-prev).toFixed(1));
  console.log(`W${W} rooms${rooms} n${n}: width ${(iv[0][1]-iv[0][0]).toFixed(1)} gaps (edge, between..., edge): ${gaps.join(' ')}`);}
