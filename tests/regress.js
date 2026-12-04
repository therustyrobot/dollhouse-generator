const fs=require('fs');
const load=f=>{const h=fs.readFileSync(f,'utf8');const c=h.match(/<script id="core">([\s\S]*?)<\/script>/)[1];const m={};new Function('m',c+';m.generate=generate;m.DEF=DEF;m.PRESETS=PRESETS;')(m);return m;};
const A=load(require('path').join(__dirname,'..','history','index.before-wincount.html')),B=load(require('path').join(__dirname,'..','index.html'));
const sig=g=>JSON.stringify(g.parts.map(p=>[p.name,p.outline.map(q=>[+q.x.toFixed(3),+q.y.toFixed(3)]),p.holes.map(h=>JSON.stringify(h.map(q=>[+q.x.toFixed(3),+q.y.toFixed(3)]))).sort()]));
let n=0,bad=0,expected=0;
for(const rooms of[1,2,3,4])for(const N of[1,2,3])for(const door of[true,false])for(const roundWin of[false,true])for(const porch of[false,true])for(const m of[0,1,2,4,8,3,6]){
  const o={openF:!!(m&1),openB:!!(m&2),openL:!!(m&4),openR:!!(m&8),rooms,N,door,roundWin,porch,pBalcony:porch&&N>1,gable:rooms%2?'side':'front'};
  const a=A.generate({...A.DEF,...o}),b=B.generate({...B.DEF,...o});n++;
  if(sig(a)!==sig(b)){bad++;if(bad<5)console.log('DIFF',JSON.stringify(o));}
  // old saved flags -> counts of zero
  const a2=A.generate({...A.DEF,...o,frontWin:false,backWin:false}),b2=B.generate({...B.DEF,...o,frontWin:false,backWin:false,frontWinN:undefined,backWinN:undefined});
  if(sig(a2)!==sig(b2)){if(roundWin&&door&&N>1)expected++;else{bad++;if(bad<5)console.log('DIFF old flags',JSON.stringify(o));}}
}
for(const k of Object.keys(A.PRESETS)){const a=A.generate({...A.DEF,...A.PRESETS[k]}),b=B.generate({...B.DEF,...B.PRESETS[k]});n++;if(sig(a)!==sig(b)){bad++;console.log('DIFF preset',k);}}
console.log('regression compared',n,'unexpected differences',bad,'| old-flag cases where the round window now stays:',expected);
