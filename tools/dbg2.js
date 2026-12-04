const fs=require('fs');const html=fs.readFileSync('../index.html','utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF;');
const inPoly=(pts,x,y)=>{let c=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const a=pts[i],b=pts[j];if((a.y>y)!==(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)c=!c;}return c;};
const P={...DEF,gable:'side',N:1,rooms:1,door:true,porch:false,shingles:'scallop',shRow:6,shWd:12,trim:true,shutters:true,siding:'vertical',sdGap:8,winStyle:'rect',trimW:4,trimSill:true,frontWinN:4,backWinN:3,sideWin:1,roundWin:false,dormer:false,chimney:false};
const g=generate(P);
for(const p of g.parts){if(!p.eng||!/Roof/.test(p.name))continue;
 let n=0;for(const l of p.eng)for(const q of l){const hi=p.holes.findIndex(h=>inPoly(h,q.x,q.y));if(hi>=0&&n++<3){const h=p.holes[hi];const xs=h.map(a=>a.x),ys=h.map(a=>a.y);console.log(p.name,'pt',q.x.toFixed(2),q.y.toFixed(2),'hole',hi,'slot?',!!h.slot,'bbox',Math.min(...xs).toFixed(2),Math.min(...ys).toFixed(2),Math.max(...xs).toFixed(2),Math.max(...ys).toFixed(2));}}
 console.log(p.name,'holes',p.holes.length,'bad pts',n,'outline bbox',Math.min(...p.outline.map(a=>a.x)),Math.max(...p.outline.map(a=>a.x)),Math.min(...p.outline.map(a=>a.y)),Math.max(...p.outline.map(a=>a.y)));}
