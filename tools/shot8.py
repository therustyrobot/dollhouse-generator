import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        errs=[]
        pg=await b.new_page(viewport={'width':1300,'height':1000})
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html')
        # saved state from the previous published version: front windows were switched off
        await pg.evaluate("localStorage.setItem('dollhouse-gen',JSON.stringify({W:220,D:250,N:2,openF:false,openR:true,frontWin:false,backWin:true,gable:'side'}))")
        await pg.reload();await pg.wait_for_timeout(500)
        g=lambda i:pg.evaluate(f"document.getElementById('{i}').value")
        print('migrated front/back ->',await g('frontWinN'),await g('backWinN'))
        await pg.select_option('#frontWinN','3');await pg.select_option('#backWinN','2');await pg.wait_for_timeout(400)
        print('saved:',await pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('dollhouse-gen'));return s.frontWinN+','+s.backWinN})()"))
        await pg.click('#resetView');await pg.wait_for_timeout(200)
        await pg.locator('#cv').screenshot(path='e_view.png')
        # open the front wall: its window select greys out
        await pg.check('[data-k=openF]');await pg.wait_for_timeout(300)
        print('front select disabled when front is open:',await pg.evaluate("document.getElementById('frontWinN').disabled"))
        await pg.uncheck('[data-k=openF]');await pg.wait_for_timeout(300)
        await pg.select_option('#rooms','1') if await pg.locator('#rooms').count() else None
        sec=pg.locator('details',has=pg.locator('#frontWinN'));await sec.screenshot(path='e_windows.png')
        print('errors:',errs)
        await b.close()
asyncio.run(main())
