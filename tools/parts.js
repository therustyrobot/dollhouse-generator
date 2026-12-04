const fs=require('fs');const html=fs.readFileSync('../index.html','utf8');
const core=html.match(/<script id="core">([\s\S]*?)<\/script>/)[1];
eval(core+';global.generate=generate;global.DEF=DEF;global.pack=pack;global.sheetSVG=sheetSVG');
const g=generate({...DEF,openF:true,openB:true,gable:'front',roof:'gable',N:2,rooms:1,pitch:38});
const want=g.parts.filter(p=>/Left wall|Roof \(left/.test(p.name));
const sh=pack(want,457,305,4);
fs.writeFileSync('/home/claude/eave.svg',sheetSVG(sh[0],'preview'));
console.log(want.map(p=>p.name+' '+p.bw.toFixed(0)+'x'+p.bh.toFixed(0)+' holes '+p.holes.length),'sheets',sh.length);
