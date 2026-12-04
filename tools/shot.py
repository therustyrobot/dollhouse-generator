import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':900})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.route('**/*',lambda r: r.abort() if 'dollhouse' not in r.request.url and not r.request.url.startswith('file') else r.continue_())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.wait_for_timeout(600)
        await pg.screenshot(path='s1.png')
        for pre in ['shop','town']:
            await pg.click(f'[data-preset={pre}]');await pg.wait_for_timeout(300)
            await pg.locator('.mat').screenshot(path=f's_{pre}.png')
        await pg.click('[data-preset=house]');await pg.click('#tabCut');await pg.wait_for_timeout(300)
        await pg.screenshot(path='s2.png',full_page=True)
        await pg.set_viewport_size({'width':390,'height':844});await pg.click('#tab3d');await pg.wait_for_timeout(300)
        await pg.screenshot(path='s3.png')
        print(errs)
        await b.close()
asyncio.run(main())
