const fs=require('fs');
const load=f=>{const h=fs.readFileSync(f,'utf8');const c=h.match(/<script id="core">([\s\S]*?)<\/script>/)[1];const m={};new Function('m',c+';m.generate=generate;m.DEF=DEF;m.PRESETS=PRESETS;')(m);return m;};
const A=load(require('path').join(__dirname,'..','history','index.before-wincount.html')),B=load(require('path').join(__dirname,'..','index.html'));
const ps=p=>JSON.stringify([p.outline.map(q=>[+q.x.toFixed(3),+q.y.toFixed(3)]),p.holes.map(h=>h.map(q=>[+q.x.toFixed(3),+q.y.toFixed(3)]))]);
const a=A.generate({...A.DEF,...A.PRESETS.balcony}),b=B.generate({...B.DEF,...B.PRESETS.balcony});
for(let i=0;i<a.parts.length;i++)if(ps(a.parts[i])!==ps(b.parts[i])){console.log('differs:',a.parts[i].name,'holes',a.parts[i].holes.length,'->',b.parts[i].holes.length);
 const bb=(g)=>g.holes.map(h=>{const xs=h.map(q=>q.x),ys=h.map(q=>q.y);return [Math.min(...xs).toFixed(1),Math.max(...xs).toFixed(1),Math.min(...ys).toFixed(1),Math.max(...ys).toFixed(1)].join('/')});
 const sa=new Set(bb(a.parts[i])),sb=new Set(bb(b.parts[i]));console.log(' only old:',[...sa].filter(x=>!sb.has(x)).slice(0,6));console.log(' only new:',[...sb].filter(x=>!sa.has(x)).slice(0,6));}
console.log(a.parts.length,b.parts.length);
