import asyncio,time,json
from playwright.async_api import async_playwright
CFG={'W':260,'D':180,'N':2,'rooms':2,'gable':'side','door':True,'porch':True,'pBalcony':True,'roundWin':True,'dormer':True,'chimney':True,'frontWinN':4,'backWinN':3,'sideWin':1,'dW':44,'dH':26,'openR':True,'trim':True,'trimSill':True,'shutters':True,'siding':'lap','shingles':'scallop'}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html')
        await pg.evaluate("s=>localStorage.setItem('dollhouse-gen',JSON.stringify(s))",CFG);
        t0=time.time();await pg.reload();await pg.wait_for_selector('#cv');await pg.wait_for_timeout(300);print('load+first build s:',round(time.time()-t0,2))
        await pg.click('#resetView');await pg.mouse.move(400,500);await pg.mouse.down()
        t0=time.time()
        for i in range(30):
            await pg.mouse.move(400+i*8,500+(i%5)*3);await pg.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        print('30 drag frames s:',round(time.time()-t0,2),'-> ms/frame',round((time.time()-t0)/30*1000));await pg.mouse.up()
        await pg.locator('#cv').screenshot(path='p_big.png');print('errors',errs);await b.close()
asyncio.run(main())
