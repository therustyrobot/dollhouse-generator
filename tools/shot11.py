import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        reqs=[];pg.on('request',lambda r:reqs.append(r.url) if not r.url.startswith('file') else None)
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.wait_for_timeout(500)
        await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(400)
        await pg.click('[data-preset=balcony]');await pg.wait_for_timeout(500)
        await pg.screenshot(path='h_before.png')
        for i in ['trim','trimSill','shutters']:
            await pg.check('#'+i)
        await pg.select_option('#siding','lap');await pg.select_option('#shingles','scallop');await pg.wait_for_timeout(700)
        await pg.click('#resetView');await pg.wait_for_timeout(300)
        await pg.screenshot(path='h_after.png')
        # zoom in on the front to see detail
        await pg.mouse.move(400,540)
        for _ in range(6): await pg.mouse.wheel(0,-300);await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(400);await pg.locator('#cv').screenshot(path='h_zoom.png')
        await pg.click('#tabCut');await pg.wait_for_timeout(900)
        await pg.screenshot(path='h_cut.png')
        print('errors',errs);print('external requests',sorted(set(reqs))[:5]);await b.close()
asyncio.run(main())
