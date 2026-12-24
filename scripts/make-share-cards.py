import json, re, asyncio, base64
from playwright.async_api import async_playwright
SRC='/home/claude/jam-src/'; IMG='/home/claude/jam-site/images/'; FS='/home/claude/jam-work/fontsrc/package/files/'
gs=open(SRC+'part-gsface.txt').read()
defs=open(SRC+'part-defs.txt').read()
def b64(f): return base64.b64encode(open(f,'rb').read()).decode()
nr=f"""@font-face{{font-family:Newsreader;font-weight:300;font-style:normal;src:url(data:font/woff2;base64,{b64(FS+'newsreader-latin-300-normal.woff2')})}}
@font-face{{font-family:Newsreader;font-weight:300;font-style:italic;src:url(data:font/woff2;base64,{b64(FS+'newsreader-latin-300-italic.woff2')})}}"""
FOCUS={'ants':.5,'raccoon':.5,'magpie':.27,'mole':.36,'weaver':.42,'squirrel':.58,'otters':.66,'chick':.6,'pelican':.52,'octopus':.6,'butterflies':.24,'bees':.5,'spider':.45}
J=[
 dict(slug='05-nov',id='jam-05-nov',date='5 Nov 2026',kind='Jam notes',cover='ants',back=['bees','spider'],title='Let Claude do the <em>first pass</em>',
      desc='Nine ads, three sizes each, due the next day: the three ways we got Claude to help, and where it guessed.'),
 dict(slug='19-nov',id='jam-19-nov',date='19 Nov 2026',kind='Agenda',cover='raccoon',back=[],title='Three things <em>on the table</em>',
      desc='Fixing the hands issue in Trundl, the social plugin for website images, and setting it up for Salman.'),
 dict(slug='26-nov',id='jam-26-nov',date='26 Nov 2026',kind='Open topic',cover='magpie',back=[],title='Topic open. <em>Bring a problem.</em>',
      desc='An open session: anyone could bring a problem to jam on.'),
 dict(slug='24-dec',id='jam-24-dec',date='24 Dec 2026',kind='Jam notes',cover='mole',back=['pelican','octopus'],title='A theme a month, <em>starting with agents</em>',
      desc='From January, each month gets one theme and a JAM Master. First up: AI agents in how we design, plus the full workflow guide.'),
 dict(slug='07-jan',id='jam-07-jan',date='7 Jan 2027',kind='Kick-off',cover='weaver',back=[],title='What an agent is, <em>and our plan</em>',
      desc='Kick-off for January\u2019s theme: AI agents in our creative workflow. Yuga and Mayur lead the month.'),
 dict(slug='14-jan',id='jam-14-jan',date='14 Jan 2027',kind='Build',cover='squirrel',back=[],title='Build the shared <em class="nw">set-up</em>',
      desc='Client folders, the Trundl skill written with real numbers, and Claude Code connected to Figma.'),
 dict(slug='21-jan',id='jam-21-jan',date='21 Jan 2027',kind='Test run',cover='otters',back=[],title='A client each, <em>one <span class="nw">set-up</span></em>',
      desc='Each of us tries the set-up on a different client and creative, and we compare what held up.'),
 dict(slug='28-jan',id='jam-28-jan',date='28 Jan 2027',kind='Ideathon',cover='chick',back=[],title='Test it and <em>make it live</em>',
      desc='The month-end Ideathon: new social post ideas through the set-up, a one-page how-to, and Avani grades the month.'),
]
def card(j):
    fy=int(FOCUS.get(j['cover'],.5)*100)
    backs=''.join(f'<div class="cv back b{k}" style="background-image:url(file://{IMG}{c}-p.jpg);background-position:50% {int(FOCUS.get(c,.5)*100)}%"></div>' for k,c in enumerate(j['back']))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{gs}{nr}
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden;background:#111014}}
.wrap{{position:relative;width:1200px;height:630px;overflow:hidden;background:#111014}}
.glow{{position:absolute;right:-120px;top:-120px;width:900px;height:870px;background:url(file://{IMG}{j['cover']}-p.jpg) center/cover;filter:blur(70px) saturate(1.1);opacity:.42}}
.shade{{position:absolute;inset:0;background:linear-gradient(90deg,#111014 0%,#111014 34%,rgba(17,16,20,.72) 55%,rgba(17,16,20,.25) 100%)}}
.cv{{position:absolute;width:356px;height:534px;border-radius:26px;background-size:cover;box-shadow:0 30px 60px -20px rgba(0,0,0,.65),0 0 0 1px rgba(255,255,255,.06)}}
.front{{left:800px;top:48px;background:url(file://{IMG}{j['cover']}-p.jpg) 50% {fy}%/cover;transform:rotate(-2.5deg)}}
.back{{top:60px;filter:brightness(.62)}}
.b0{{left:708px;transform:rotate(-8deg)}}
.b1{{left:902px;transform:rotate(7deg)}}
.logo{{position:absolute;left:64px;top:58px;width:150px}}
.copy{{position:absolute;left:64px;top:232px;width:580px}}
.eye{{font-family:'General Sans';font-weight:500;font-size:25px;line-height:32px;color:#D2CEFF;letter-spacing:.005em}}
.eye b{{font-weight:500;color:#8E8AA8;padding:0 8px}}
h1{{margin-top:16px;font-family:Newsreader;font-weight:300;font-size:66px;line-height:1.02;letter-spacing:-.012em;color:#fff;text-wrap:balance}}
.nw{{white-space:nowrap}}
h1 em{{font-style:italic;color:#FFE64D}}
.pl{{position:absolute;left:64px;bottom:58px;width:150px;fill:#fff}}
</style></head><body>{defs}<div class="wrap"><div class="glow"></div><div class="shade"></div>{backs}<div class="cv front"></div>
<svg class="logo" viewBox="0 0 373.6 335.0"><use href="#pS" fill="#FFE64D"></use></svg>
<div class="copy"><p class="eye">{j['date']}<b>&middot;</b>{j['kind']}</p><h1>{j['title']}</h1></div>
<svg class="pl" viewBox="51.3 340.4 160.2 40.9"><g transform="matrix(1 0.152 0 1 0 -7.828)"><use href="#pLP"></use></g></svg>
</div></body></html>"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1200,'height':630})
        for j in J:
            open(f"/home/claude/jam-work/share/{j['slug']}.html",'w').write(card(j))
            await pg.goto(f"file:///home/claude/jam-work/share/{j['slug']}.html"); await pg.wait_for_timeout(600)
            await pg.evaluate('document.fonts.ready')
            h=await pg.evaluate("document.querySelector('h1').getBoundingClientRect().bottom")
            await pg.screenshot(path=f"/home/claude/thursday-jam/public/share/{j['slug']}.jpg", type='jpeg', quality=86)
            print(j['slug'], 'title bottom', round(h))
        await b.close()
    json.dump([{k:j[k] for k in ('slug','id','date','kind','desc','cover')} | {'plain': re.sub('<[^>]+>','',j['title'])} for j in J],
              open('/home/claude/thursday-jam/src/share/jams.json','w'), indent=1, ensure_ascii=False)
asyncio.run(main())
