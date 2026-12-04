import asyncio,json
from playwright.async_api import async_playwright
BAL={'W':260,'D':180,'N':2,'rooms':2,'gable':'side','door':True,'porch':True,'pBalcony':True,'roundWin':True,'dormer':True,'chimney':True,'frontWinN':4,'backWinN':3,'sideWin':1,'dW':44,'dH':26,'openR':True}
async def shot(pg,name,state,rot=None):
    await pg.evaluate("s=>localStorage.setItem('dollhouse-gen',JSON.stringify(s))",state)
    await pg.reload();await pg.wait_for_timeout(700)
    await pg.click('#resetView');await pg.wait_for_timeout(250)
    if rot:
        await pg.mouse.move(400,540);await pg.mouse.down();await pg.mouse.move(400+rot,540,steps=8);await pg.mouse.up();await pg.wait_for_timeout(250)
    await pg.locator('#cv').screenshot(path=name)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html')
        base=dict(BAL)
        await shot(pg,'g_off.png',base)
        on=dict(base,trim=True,trimSill=True,shutters=True,shStyle='louvers',siding='lap',shingles='square')
        await shot(pg,'g_on.png',on)
        await shot(pg,'g_on_rot.png',on,rot=-150)
        sc=dict(base,trim=True,shutters=True,shStyle='planks',siding='vertical',shingles='scallop',shRow=9,shWd=14)
        await shot(pg,'g_scallop.png',sc)
        print(errs);await b.close()
asyncio.run(main())
