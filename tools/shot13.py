import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.wait_for_timeout(400)
        await pg.check('#trim');await pg.check('#shutters');await pg.wait_for_timeout(400)
        print('shW disabled (shutters on):',await pg.evaluate("document.getElementById('shW').disabled"))
        await pg.uncheck('#shutters');await pg.wait_for_timeout(400)
        print('shW disabled (shutters off):',await pg.evaluate("document.getElementById('shW').disabled"),'| shStyle:',await pg.evaluate("document.getElementById('shStyle').disabled"))
        await pg.uncheck('#trim');await pg.wait_for_timeout(400)
        print('trimSill disabled (trim off):',await pg.evaluate("document.getElementById('trimSill').disabled"))
        await pg.select_option('#siding','lap');await pg.wait_for_timeout(300);print('sdGap disabled (siding on):',await pg.evaluate("document.getElementById('sdGap').disabled"))
        await pg.select_option('#shingles','none');await pg.wait_for_timeout(300);print('shRow disabled (shingles none):',await pg.evaluate("document.getElementById('shRow').disabled"))
        for label,js in [('default size, scallop 8/12',"Object.assign(P,{trim:true,shutters:true,siding:'lap',shingles:'scallop',shRow:8,shWd:12})"),
                         ('2-story 400x300, scallop 5/6 + siding 4',"Object.assign(P,{W:400,D:300,N:2,rooms:3,trim:true,shutters:true,siding:'lap',sdGap:4,shingles:'scallop',shRow:5,shWd:6,frontWinN:6})"),
                         ('worst: 1000x800 3-story, scallop 3/4 + vertical siding 3',"Object.assign(P,{W:1000,D:800,N:3,rooms:4,trim:true,shutters:true,siding:'vertical',sdGap:3,shingles:'scallop',shRow:3,shWd:4,frontWinN:8})")]:
            ms=await pg.evaluate(f"()=>{{{js};const t=performance.now();update();return Math.round(performance.now()-t);}}")
            parts=await pg.evaluate("model.parts.length");print(label,'-> update() ms:',ms,'parts:',parts)
        print('errors',errs);await b.close()
asyncio.run(main())
