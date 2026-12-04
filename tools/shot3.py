import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':844})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.wait_for_timeout(400)
        await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(400)
        await pg.click('[data-preset=cottage]');await pg.wait_for_timeout(300)
        await pg.screenshot(path='m1.png')
        # porch + open front warning
        await pg.click('label:has(input[name=openSide][value=front])');await pg.wait_for_timeout(300)
        print('warn:',await pg.inner_text('#warn'))
        print('note:',await pg.inner_text('#openNote'))
        print('overflow x:',await pg.evaluate("document.documentElement.scrollWidth>innerWidth"))
        print(errs)
        await b.close()
asyncio.run(main())
