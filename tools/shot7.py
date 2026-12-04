import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        errs=[]
        pg=await b.new_page(viewport={'width':1300,'height':1000})
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        # old saved state from the previous published version (turned railing, no new keys)
        await pg.goto('file:///home/claude/dollhouse/index.html')
        await pg.evaluate("localStorage.setItem('dollhouse-gen',JSON.stringify({W:220,D:250,N:2,openF:false,openR:true,porch:true,pStyle:'turned',pBracket:14,gable:'front'}))")
        await pg.reload();await pg.wait_for_timeout(500)
        print('old state ->',await pg.evaluate("['pStyle','pBracket','doorStyle','pBalcony','dormer','chimney'].map(k=>k+'='+(document.querySelector('[data-k='+k+']').type==='checkbox'?document.querySelector('[data-k='+k+']').checked:document.querySelector('[data-k='+k+']').value)).join(' ')"))
        # dormer with the wrong gable direction -> warning, no crash
        await pg.check('#dormer');await pg.check('#chimney');await pg.wait_for_timeout(300)
        print('warn (front gable):',await pg.evaluate("document.body.innerText.match(/dormer and chimney sit[^\\n]*/)?.[0]"))
        # balcony with one story -> warning
        await pg.click('[data-preset=balcony]');await pg.wait_for_timeout(300)
        await pg.select_option('#N','1');await pg.wait_for_timeout(300)
        print('warn (1 story):',await pg.evaluate("document.body.innerText.match(/balcony needs[^\\n]*/)?.[0]"))
        print('pZ disabled with 1 story:',await pg.evaluate("document.getElementById('pZ').disabled"))
        await pg.select_option('#N','2');await pg.wait_for_timeout(300)
        print('pZ disabled with balcony:',await pg.evaluate("document.getElementById('pZ').disabled"))
        await pg.uncheck('#dormer');await pg.wait_for_timeout(200)
        print('dW disabled w/o dormer:',await pg.evaluate("document.getElementById('dW').disabled"))
        # download a zip sanity: parts + sheets present in the Cut sheets tab
        await pg.click('[data-preset=balcony]');await pg.wait_for_timeout(300)
        await pg.locator('text=Cut sheets').first.click();await pg.wait_for_timeout(500)
        await pg.screenshot(path='d_sheets.png')
        await pg.locator('text=3D preview').first.click();await pg.wait_for_timeout(200)
        await pg.locator('.controls').screenshot(path='d_controls.png')
        m=await b.new_page(viewport={'width':390,'height':844})
        m.on('pageerror',lambda e:errs.append(str(e)))
        await m.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await m.goto('file:///home/claude/dollhouse/index.html');await m.wait_for_timeout(400)
        await m.click('[data-preset=balcony]');await m.wait_for_timeout(400)
        print('mobile overflow:',await m.evaluate("document.documentElement.scrollWidth>innerWidth"))
        await m.screenshot(path='d_mobile.png')
        print('errors:',errs)
        await b.close()
asyncio.run(main())
