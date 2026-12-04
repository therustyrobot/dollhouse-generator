import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':1000})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.wait_for_timeout(500)
        await pg.click('[data-preset=balcony]');await pg.wait_for_timeout(500)
        await pg.screenshot(path='d_balcony_default.png')
        print('warn:',await pg.evaluate("[...document.querySelectorAll('.warn,.warnings li,#warn')].map(e=>e.textContent).join(' | ')"))
        # rotate view to look at the front
        cv=pg.locator('#cv');bb=await cv.bounding_box()
        print('canvas',bb)
        await pg.click('#resetView');await pg.wait_for_timeout(200)
        await cv.screenshot(path='d_balcony_open.png')
        for dx,dy,name in[(-160,60,'d_balcony_front.png'),(330,-20,'d_balcony_back.png')]:
            await pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2)
            await pg.mouse.down();await pg.mouse.move(bb['x']+bb['width']/2+dx,bb['y']+bb['height']/2+dy,steps=8);await pg.mouse.up()
            await pg.wait_for_timeout(250);await cv.screenshot(path=name)
        print(errs)
        await b.close()
asyncio.run(main())
