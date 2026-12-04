const fs=require('fs');const html=fs.readFileSync('../index.html','utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF;global.PRESETS=PRESETS');
const inPoly=(pts,x,y)=>{let c=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const a=pts[i],b=pts[j];if((a.y>y)!==(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)c=!c;}return c;};
const inMat=(p,x,y)=>inPoly(p.outline,x,y)&&!p.holes.some(h=>inPoly(h,x,y));
const bb=p=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const q of p.outline){a=Math.min(a,q.x);b=Math.min(b,q.y);c=Math.max(c,q.x);d=Math.max(d,q.y);}return[a,b,c,d];};
const seen={};
function chk(P0,label){const g=generate(P0),parts=g.parts;
 for(const f of parts.filter(p=>p.kind==='trim'||p.kind==='shutter')){const wall=parts.find(p=>p.wallId===f.wall);const [x0,y0,x1,y1]=bb(f);
  for(const h of wall.holes){if(!h.slot)continue;let c=0;for(let x=x0+.3;x<x1;x+=.7)for(let y=y0+.3;y<y1;y+=.7)if(inMat(f,x,y)&&inPoly(h,x,y))c++;
   if(c){const xs=h.map(a=>a.x),ys=h.map(a=>a.y);const k=wall.name+'|'+f.name.replace(/\d+/g,'#');if(!seen[k]){seen[k]=1;console.log(label,wall.name,'|',f.name,'| slot bbox',Math.min(...xs).toFixed(1),Math.min(...ys).toFixed(1),Math.max(...xs).toFixed(1),Math.max(...ys).toFixed(1),'| frame bbox',x0.toFixed(1),y0.toFixed(1),x1.toFixed(1),y1.toFixed(1),'cover pts',c);}}}}}
const B={...DEF,...PRESETS.balcony};
chk({...B,trim:true,shutters:true,trimSill:true},'bal');
for(const o of [{},{N:2},{rooms:2},{rooms:3,N:2}])chk({...DEF,porch:true,pBalcony:true,door:true,trim:true,shutters:true,trimSill:true,...o},JSON.stringify(o));
for(const o of [{gable:'side'},{gable:'side',rooms:2},{gable:'side',N:2,rooms:2}])chk({...DEF,trim:true,shutters:true,trimSill:true,porch:false,...o},JSON.stringify(o));
