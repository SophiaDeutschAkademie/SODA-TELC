"""Erklärungsseiten im Browser prüfen (1280, 390 und 320 px): python3 seiten.py N … [-b BILDORDNER]   (braucht Playwright)"""
import os,sys,threading,http.server,functools,urllib.parse
from playwright.sync_api import sync_playwright
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # Ordner telc-b2
R=os.path.dirname(APP); A=sys.argv[1:]; BILD=None
if '-b' in A: k=A.index('-b'); BILD=A[k+1]; del A[k:k+2]
if not A: sys.exit(__doc__)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=R)); threading.Thread(target=s.serve_forever,daemon=True).start()
B=f'http://127.0.0.1:{s.server_port}/telc-b2/'
JS=r'''()=>{const W=document.documentElement.clientWidth;const br=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>W+1&&getComputedStyle(e).position!=='fixed'&&!e.closest('.tblwrap,.scroll,nav')}).slice(0,4).map(e=>e.tagName+'.'+e.className+':'+Math.round(e.getBoundingClientRect().right));
 const ids=new Set([...document.querySelectorAll('[id]')].map(e=>e.id));const tot=[...document.querySelectorAll('a[href^="#"]')].map(a=>decodeURIComponent(a.getAttribute('href').slice(1))).filter(x=>x&&!ids.has(x));
 const leer=[...document.querySelectorAll('p,td,li,h2,h3,h4,dd,dt')].filter(e=>!e.textContent.trim()&&!e.children.length).length;
 return {sw:document.documentElement.scrollWidth,W,br,tot,leer,hoehe:document.documentElement.scrollHeight,h2:[...document.querySelectorAll('h2')].map(e=>e.textContent.trim().slice(0,34)),art:document.querySelectorAll('article,.card,.item').length,back:[...document.querySelectorAll('a')].filter(a=>/index\.html|\?/.test(a.getAttribute('href')||'')||/Modelltest \d+$/.test(a.textContent.trim())).map(a=>a.textContent.trim()+'→'+a.getAttribute('href')).slice(0,4),undef:/undefined|null|NaN|\{\{/.test(document.body.innerText)}}'''
with sync_playwright() as p:
    b=p.chromium.launch()
    for n in A:
        u=B+urllib.parse.quote(f'telc B2 Modelltest {n} 해설.html'); res=[]
        for w,h,dark in ((1280,900,False),(390,844,False),(320,700,True)):
            c=b.new_context(viewport={'width':w,'height':h},color_scheme='dark' if dark else 'light',device_scale_factor=2 if w<500 else 1); g=c.new_page(); err=[]
            g.on('pageerror',lambda e:err.append(str(e)[:120])); g.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith('data:') else r.abort())
            g.goto(u,wait_until='load'); g.wait_for_timeout(300); d=g.evaluate(JS); res.append((w,d['sw'],d['br'],err))
            if BILD:
                g.screenshot(path=f'{BILD}/erk{n}_{w}.png')
                for k,sel in enumerate(('#a5','#a23','#a35','#a45')):
                    try: g.evaluate('s=>document.querySelector(s).scrollIntoView()',sel); g.wait_for_timeout(80); g.screenshot(path=f'{BILD}/erk{n}_{w}_{k}.png')
                    except Exception as e: print(sel,str(e)[:60])
            c.close()
        print(n,'Karten',d['art'],'Höhe',d['hoehe'],'tote Sprünge',d['tot'],'leer',d['leer'],'undef',d['undef'],'zurück',d['back']); print('   ',res)
        if n==A[0]: print('   ',d['h2'])
    b.close()
