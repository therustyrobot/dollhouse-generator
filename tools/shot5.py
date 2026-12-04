import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        # simulate an old saved state (openSide) to test the migration
        await pg.goto('file:///home/claude/dollhouse/index.html')
        await pg.evaluate("localStorage.setItem('dollhouse-gen',JSON.stringify({W:200,D:200,openSide:'left',N:2}))")
        await pg.reload();await pg.wait_for_timeout(500)
        print('migrated checks:',await pg.evaluate("[...document.querySelectorAll('input[data-k^=open]')].map(e=>e.dataset.k+':'+e.checked).join(' ')"))
        await pg.locator('.controls').screenshot(path='c_controls.png')
        m=await b.new_page(viewport={'width':390,'height':844})
        await m.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await m.goto('file:///home/claude/dollhouse/index.html');await m.wait_for_timeout(400)
        await m.click('[data-preset=walk]');await m.wait_for_timeout(300)
        print('mobile overflow:',await m.evaluate("document.documentElement.scrollWidth>innerWidth"))
        await m.screenshot(path='c_mobile.png')
        print(errs)
        await b.close()
asyncio.run(main())
