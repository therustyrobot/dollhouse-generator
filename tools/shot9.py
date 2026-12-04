import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html')
        await pg.evaluate("localStorage.setItem('dollhouse-gen',JSON.stringify({W:240,D:200,N:2,rooms:1,openF:false,openR:true,gable:'side',door:true,frontWinN:5,backWinN:4}))")
        await pg.reload();await pg.wait_for_timeout(500)
        await pg.click('#resetView');await pg.wait_for_timeout(200)
        await pg.locator('#cv').screenshot(path='f_front.png')
        await pg.mouse.move(400,540);await pg.mouse.down();await pg.mouse.move(130,500,steps=8);await pg.mouse.up();await pg.wait_for_timeout(250)
        await pg.locator('#cv').screenshot(path='f_back.png')
        print(errs);await b.close()
asyncio.run(main())
