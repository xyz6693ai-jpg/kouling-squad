import asyncio, sys, os
from playwright.async_api import async_playwright
OUT = os.path.join(os.path.dirname(__file__), '..', 'shots')
os.makedirs(OUT, exist_ok=True)
URL = sys.argv[1] if len(sys.argv) > 1 else 'file:///home/antigravity/kouling-squad/index.html'

BOT = """
window.__bot = setInterval(()=>{
  const K=window.__K, G=K.G; if(!G) return;
  const now=K.clock(); const gt=now-K.t0-K.outLat; const k=Math.round(gt/0.6); const off=gt-k*0.6;
  if(Math.abs(off)>0.02 || window.__lastK===k) return;
  if(window.__botMode==='idle') return;
  window.__lastK=k;
  if((k%2)!==0) return;  // 每兩拍下一次口令
  const human=window.__human; let jit=0;
  if(human){ if(Math.random()<0.15) return; jit = Math.random()<0.7 ? (Math.random()-.5)*0.3 : (Math.random()<.5?-1:1)*(0.22+Math.random()*0.08); }
  const es=G.enemies.filter(e=>e.hp>0);
  const boss=es.find(e=>e.boss);
  let c=0;
  if(boss && boss.tele>0 && now>G.blockUntil-0.3 && (!human || Math.random()<0.6)) c=2;
  else if(es.length && es[0] && Math.min(...es.map(e=>e.x))-G.sx<330) c=1;
  if(window.__botMode==='walkonly') c=0;
  if(jit>0) setTimeout(()=>K.command(c, K.clock(), 'button'), jit*1000); else K.command(c, now+jit, 'button');
}, 5);
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
        ctx = await b.new_context(viewport={'width':844,'height':390}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        errs=[]
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.on('console', lambda m: m.type=='error' and errs.append(m.text))
        await page.goto(URL)
        await page.wait_for_timeout(500)
        await page.screenshot(path=f'{OUT}/0_menu.png')
        # settings: custom word persistence + duplicate check
        await page.click('#setBtn')
        await page.fill('#w1', '走')
        dup = await page.text_content('#setErr')
        await page.fill('#w1', '砍')
        await page.screenshot(path=f'{OUT}/3_settings.png')
        await page.click('#saveBtn')
        await page.reload(); await page.wait_for_timeout(300)
        saved = await page.evaluate("JSON.parse(localStorage.getItem('kouling_cfg')).words")
        print('dup msg:', dup, '| saved after reload:', saved)
        # restore default word
        await page.click('#setBtn'); await page.click('#resetBtn'); await page.click('#saveBtn')
        # play (button mode)
        await page.check('input[value=button]')
        await page.click('#startBtn')
        await page.evaluate(BOT)
        if os.environ.get('HUMAN'): await page.evaluate("window.__human=true")
        t=0; shotF=shotB=False
        while t<200:
            await page.wait_for_timeout(250); t+=0.25
            s = await page.evaluate("({st:document.getElementById('result').style.display, fever:__K.G.fever, boss:__K.G.enemies.some(e=>e.boss&&e.tele>0), en:__K.G.enemies.filter(e=>e.hp>0).length, sx:__K.G.sx})")
            if s['fever']>0 and s['en']>0 and not shotF:
                await page.wait_for_timeout(150); await page.screenshot(path=f'{OUT}/1_fever.png'); shotF=True
            if s['boss'] and not shotB:
                await page.screenshot(path=f'{OUT}/2_boss.png'); shotB=True
            if s['st']=='flex': break
        await page.screenshot(path=f'{OUT}/4_result_win.png')
        print('WIN run:', await page.evaluate("'wave '+__K.G.wave+' bossHP '+(__K.G.enemies.find(e=>e.boss)||{hp:'-'}).hp"), await page.text_content('#resTitle'), '|', await page.inner_text('#resBody'))
        if os.environ.get('ONLYWIN'): await b.close(); return
        # lose run: walk only, never attack
        await page.evaluate("window.__botMode='walkonly'")
        await page.click('#againBtn')
        t=0
        while t<200:
            await page.wait_for_timeout(250); t+=0.25
            if await page.evaluate("document.getElementById('result').style.display")=='flex': break
        await page.screenshot(path=f'{OUT}/5_result_lose.png')
        print('LOSE run:', await page.text_content('#resTitle'), '|', await page.inner_text('#resBody'))
        print('errors:', errs)
        await b.close()
asyncio.run(main())
