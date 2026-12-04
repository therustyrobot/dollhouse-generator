import asyncio
from playwright.async_api import async_playwright
async def tog(pg,name):
    await pg.click(f'.seg:has(input[data-k=openF]) label:has(span:text-is("{name}"))');await pg.wait_for_timeout(250)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':900})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html');await pg.wait_for_timeout(400)
        await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(400)
        async def snap(name):
            await pg.locator('.mat').screenshot(path=name)
            print(name,'| note:',await pg.inner_text('#openNote'),'| warn:',await pg.inner_text('#warn'))
        await snap('b_default.png')
        await pg.click('[data-preset=walk]');await pg.wait_for_timeout(300);await snap('b_walk.png')
        # gable faces front + front/back open -> eave tabs carry the roof
        await pg.click('label:has(input[name=gable][value=front])');await pg.wait_for_timeout(300);await snap('b_ends_open.png')
        await pg.click('#hideRoof',force=True) if False else None
        # sides open as well -> all four open
        await tog(pg,'Left');await tog(pg,'Right');await snap('b_all_open_gable.png')
        await pg.click('label:has(input[name=roof][value=flat])');await pg.wait_for_timeout(300);await snap('b_all_open_flat.png')
        # left + right only
        await pg.click('label:has(input[name=roof][value=gable])');await pg.wait_for_timeout(200)
        await tog(pg,'Front');await tog(pg,'Back');await snap('b_sides_open.png')
        await pg.click('[data-preset=cottage]');await pg.wait_for_timeout(300);await snap('b_cottage.png')
        await pg.click('[data-preset=house]');await pg.wait_for_timeout(300);await snap('b_house.png')
        await pg.click('#tabCut');await pg.wait_for_timeout(200)
        print(errs)
        await b.close()
asyncio.run(main())
