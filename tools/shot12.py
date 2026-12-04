import asyncio,time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':800});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('file') else r.abort())
        await pg.goto('file:///home/claude/dollhouse/index.html')
        # old saved state (before T8 options existed)
        old={'W':200,'D':160,'N':2,'rooms':2,'openF':True,'gable':'front','door':True,'frontWinN':3,'backWinN':'auto','porch':True}
        await pg.evaluate("s=>localStorage.setItem('dollhouse-gen',JSON.stringify(s))",old);await pg.reload();await pg.wait_for_timeout(600)
        print('old state ok; overflow:',await pg.evaluate("document.documentElement.scrollWidth>window.innerWidth+1"),'parts text:',await pg.evaluate("document.body.innerText.match(/\\d+\\s*\\n?Parts/)?.[0]"))
        # all options on, mobile
        for i in ['trim','trimSill','shutters']: await pg.check('#'+i)
        await pg.select_option('#siding','vertical');await pg.select_option('#shingles','scallop');await pg.wait_for_timeout(600)
        print('overflow with options:',await pg.evaluate("document.documentElement.scrollWidth>window.innerWidth+1"))
        await pg.screenshot(path='m_mobile.png',full_page=False)
        # toggling disables dependent inputs
        await pg.uncheck('#shutters');print('shW disabled when shutters off:',await pg.evaluate("document.getElementById('shW').disabled"),'| shStyle disabled:',await pg.evaluate("document.getElementById('shStyle').disabled"))
        await pg.uncheck('#trim');print('trimSill disabled when trim off:',await pg.evaluate("document.getElementById('trimSill').disabled"))
        # worst case timing: big house, tiny scallops
        t=await pg.evaluate("""()=>{const set=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));};
          set('W',600);set('D',500);set('shRow',3);set('shWd',4);set('sdGap',3);const t0=performance.now();
          const cb=document.getElementById('trim');cb.checked=true;cb.dispatchEvent(new Event('change',{bubbles:true}));const e2=document.getElementById('shutters');e2.checked=true;e2.dispatchEvent(new Event('change',{bubbles:true}));return performance.now()-t0;}""")
        await pg.wait_for_timeout(1500)
        print('big scallop update ms (two toggles):',round(t));print('errors',errs);await b.close()
asyncio.run(main())
