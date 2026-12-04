import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
        await pg.click('[data-preset=town]');await pg.wait_for_timeout(400)
        for i in ['trim','trimSill','shutters']: await pg.check('#'+i)
        await pg.select_option('#shStyle','louvers');await pg.select_option('#siding','lap');await pg.select_option('#shingles','square');await pg.wait_for_timeout(700)
        await pg.click('#resetView');await pg.wait_for_timeout(300)
        await pg.mouse.move(400,500)
        for _ in range(3): await pg.mouse.wheel(0,-300);await pg.wait_for_timeout(80)
        await pg.wait_for_timeout(300);await pg.locator('#cv').screenshot(path='t_town.png');print(errs);await b.close()
asyncio.run(main())
