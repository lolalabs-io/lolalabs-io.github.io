"""Builds lolalabs.io from _src/: the three language pages, the 404 page, the sitemap,
the icons and the share image. The logo lives in _src/logo.svg only.

Run from the repository root:  uv run --with pillow --with playwright python _src/build.py
(icons and the share image are drawn by the installed Google Chrome)
"""
import hashlib
import html
import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / '_src'
SITE = 'https://lolalabs.io'
UPDATED = '2026-12-18'
# Visits are counted in TripQuill's Umami, through tripquill.app (its site-analytics
# guide); data-domains keeps a local preview out of the numbers.
STATS = ('<script defer src="https://tripquill.app/s/t.js" data-website-id="aa1fa6b7-91c5-40ce-b709-5d89e7773604"'
         ' data-domains="lolalabs.io" data-before-send="tqBeforeSend"></script>')

# ---------------------------------------------------------------- the logo
LOGO = (SRC / 'logo.svg').read_text()
LOGO_D = re.search(r'\sd="([^"]+)"', LOGO).group(1)
LOGO_W = float(re.search(r'stroke-width="([\d.]+)"', LOGO).group(1))
BROWN, TAN, DARK, PAPER = '#4a3b30', '#bda48f', '#231c17', '#eadfd5'

# Where the photo of Lola sits in the logo's 120-unit space, so the logo's line
# lands on her outline. Only true for this photo and this logo: if either changes,
# measure again (see _src/README.md).
TRACE_PHOTO = dict(href='/img/lola-fit.webp', x=16.75, y=4.47, w=86.49, h=110.06)
TRACE_VIEW = '8 2 106 116'


def path_points(d, steps=24):
    """The path as polylines (absolute M L H V C Q Z only, which is all the logo uses)."""
    toks = re.findall(r'[MLHVCQZ]|-?\d*\.?\d+', d)
    out, cur, pos, start, cmd, i = [], [], (0.0, 0.0), (0.0, 0.0), None, 0
    num = lambda: float(toks[i])
    while i < len(toks):
        if toks[i] in 'MLHVCQZ':
            cmd = toks[i]; i += 1
            if cmd == 'Z':
                cur.append(start); pos = start
            continue
        if cmd == 'M':
            if cur: out.append(cur)
            pos = start = (num(), float(toks[i + 1])); i += 2; cur = [pos]; cmd = 'L'
        elif cmd == 'L':
            pos = (num(), float(toks[i + 1])); i += 2; cur.append(pos)
        elif cmd == 'H':
            pos = (num(), pos[1]); i += 1; cur.append(pos)
        elif cmd == 'V':
            pos = (pos[0], num()); i += 1; cur.append(pos)
        elif cmd in 'CQ':
            n = 3 if cmd == 'C' else 2
            ps = [pos] + [(float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])) for k in range(n)]; i += 2 * n
            for s in range(1, steps + 1):
                t = s / steps
                if n == 3:
                    x = (1 - t) ** 3 * ps[0][0] + 3 * (1 - t) ** 2 * t * ps[1][0] + 3 * (1 - t) * t * t * ps[2][0] + t ** 3 * ps[3][0]
                    y = (1 - t) ** 3 * ps[0][1] + 3 * (1 - t) ** 2 * t * ps[1][1] + 3 * (1 - t) * t * t * ps[2][1] + t ** 3 * ps[3][1]
                else:
                    x = (1 - t) ** 2 * ps[0][0] + 2 * (1 - t) * t * ps[1][0] + t * t * ps[2][0]
                    y = (1 - t) ** 2 * ps[0][1] + 2 * (1 - t) * t * ps[1][1] + t * t * ps[2][1]
                cur.append((x, y))
            pos = ps[-1]
    if cur: out.append(cur)
    return out


POLY = path_points(LOGO_D)
XS = [p[0] for l in POLY for p in l]; YS = [p[1] for l in POLY for p in l]
BOX = (min(XS) - LOGO_W / 2, min(YS) - LOGO_W / 2, max(XS) + LOGO_W / 2, max(YS) + LOGO_W / 2)
BOTTOM = round(BOX[3], 2)  # so the cat can sit on a line
length = lambda l: sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(l, l[1:]))
# The trace draws the logo's strokes longest first: body, then head, then the rest.
SUBPATHS = [s for _, s in sorted(((length(l), 'M' + s) for l, s in zip(POLY, LOGO_D.split('M')[1:])), reverse=True)]

SYMBOL = (f'<symbol id="logo" viewBox="0 0 120 120"><path pathLength="1" d="{LOGO_D}" fill="none" stroke="currentColor" '
          f'stroke-width="{LOGO_W:g}" stroke-linecap="round" stroke-linejoin="round"/></symbol>')
mark = lambda bottom=False: f'<svg class="mk" viewBox="0 0 120 {BOTTOM if bottom else 120}" aria-hidden="true" focusable="false"><use href="#logo"/></svg>'

# ---------------------------------------------------------------- words
TQ_STORE = 'https://apps.apple.com/app/id6830681233'
WIDGET_STORE = 'https://apps.apple.com/app/id6788485864'
WIDGET_PLAY = 'https://play.google.com/store/apps/details?id=io.lolalabs.speedtest_widget'
HELLO = 'hello@lolalabs.io'

T = {
 'en': dict(path='/', lang='en', hreflang='en', og='en_US', tq='https://tripquill.app/', press='https://tripquill.app/press',
   title='Lola Labs · A small app studio from Brazil', desc='Lola Labs is a small app studio from Brazil. We make TripQuill, a travel app for iPhone, iPad and Android.',
   skip='Skip to content', nav='Language', h1='A small app studio from Brazil.', note='(just Lola and me)', lead='We make TripQuill, a travel app for iPhone, iPad and Android.',
   tqp='Your bookings turn into an itinerary for each day, your passport shows where you can go without a visa, and the places you visit become drawings in your sketchbook.',
   visit='Visit tripquill.app', store='See it on the App Store',
   facts=[('Release', 'January 5, 2027'), ('Devices', 'iPhone, iPad and Android'), ('Languages', 'English, Portuguese and Spanish'), ('Price', 'Free, with an optional subscription')],
   shots=['TripQuill’s itinerary screen', 'TripQuill’s passport screen', 'TripQuill’s sketchbook screen'],
   dh='Open a destination and its drawing fills with color.', dc=['Rio de Janeiro, Brazil', 'Santorini, Greece', 'Mount Fuji, Japan'],
   more='Also from Lola Labs', wd='Results from your self-hosted Speedtest Tracker, as home screen widgets on iPhone and Android.',
   lh='Lola is real', lp='The studio is named after our cat. Tabby stripes, white chest, hard to impress.',
   lola='Lola, a tabby cat with a white chest and yellow eyes, looking at the camera',
   bh='That’s her in the logo.', fig='Lola sitting on a chair, with the line of the logo drawn around her',
   ch='Lola doesn’t answer email.\nWe do.', c=['Help with TripQuill', 'Press', 'Anything else'], pressl='Press page', priv='Privacy',
   nf_title='Page not found · Lola Labs', nf_h='This page isn’t here.', nf_p='Even Lola couldn’t find it.', nf_a='Go to the home page', nf_alt='Lola peeking out from behind a wall'),
 'pt': dict(path='/pt/', lang='pt-BR', hreflang='pt-BR', og='pt_BR', tq='https://tripquill.app/pt', press='https://tripquill.app/pt/press',
   title='Lola Labs · Um pequeno estúdio de apps do Brasil', desc='A Lola Labs é um pequeno estúdio de apps do Brasil. A gente faz o TripQuill, um app de viagem pra iPhone, iPad e Android.',
   skip='Pular para o conteúdo', nav='Idioma', h1='Um pequeno estúdio de apps do Brasil.', note='(só eu e a Lola)', lead='A gente faz o TripQuill, um app de viagem pra iPhone, iPad e Android.',
   tqp='Suas reservas viram o roteiro de cada dia, seu passaporte mostra aonde dá pra ir sem visto e os lugares por onde você passa viram desenhos no seu caderno.',
   visit='Conheça o tripquill.app', store='Ver na App Store',
   facts=[('Lançamento', '5 de janeiro de 2027'), ('Dispositivos', 'iPhone, iPad e Android'), ('Idiomas', 'Português, inglês e espanhol'), ('Preço', 'Grátis, com assinatura opcional')],
   shots=['Tela do roteiro no TripQuill', 'Tela do passaporte no TripQuill', 'Tela do caderno no TripQuill'],
   dh='Abra um destino e o desenho ganha cor.', dc=['Rio de Janeiro, Brasil', 'Santorini, Grécia', 'Monte Fuji, Japão'],
   more='Também da Lola Labs', wd='Os resultados do seu Speedtest Tracker auto-hospedado, em widgets na tela inicial do iPhone e do Android. App em inglês.',
   lh='A Lola existe', lp='O estúdio leva o nome da nossa gata. Rajada, de peito branco e difícil de impressionar.',
   lola='Lola, uma gata rajada de peito branco e olhos amarelos, olhando pra câmera',
   bh='É ela no logo.', fig='A Lola sentada numa cadeira, com a linha do logo desenhada em volta dela',
   ch='A Lola tá dormindo.\nFala com a gente.', c=['Ajuda com o TripQuill', 'Imprensa', 'Outros assuntos'], pressl='Página de imprensa', priv='Privacidade',
   nf_title='Página não encontrada · Lola Labs', nf_h='Essa página não existe.', nf_p='Nem a Lola achou.', nf_a='Ir pra página inicial', nf_alt='A Lola espiando de trás de uma parede'),
 'es': dict(path='/es/', lang='es-419', hreflang='es', og='es_LA', tq='https://tripquill.app/es', press='https://tripquill.app/es/press',
   title='Lola Labs · Un pequeño estudio de apps de Brasil', desc='Lola Labs es un pequeño estudio de apps de Brasil. Hacemos TripQuill, una app de viajes para iPhone, iPad y Android.',
   skip='Saltar al contenido', nav='Idioma', h1='Un pequeño estudio de apps de Brasil.', note='(solo Lola y yo)', lead='Hacemos TripQuill, una app de viajes para iPhone, iPad y Android.',
   tqp='Tus reservas se convierten en el itinerario de cada día, tu pasaporte muestra a dónde puedes ir sin visa y los lugares que visitas se vuelven dibujos en tu cuaderno.',
   visit='Conoce tripquill.app', store='Ver en el App Store',
   facts=[('Lanzamiento', '5 de enero de 2027'), ('Dispositivos', 'iPhone, iPad y Android'), ('Idiomas', 'Español, inglés y portugués'), ('Precio', 'Gratis, con suscripción opcional')],
   shots=['Pantalla del itinerario en TripQuill', 'Pantalla del pasaporte en TripQuill', 'Pantalla del cuaderno en TripQuill'],
   dh='Abre un destino y el dibujo se llena de color.', dc=['Río de Janeiro, Brasil', 'Santorini, Grecia', 'Monte Fuji, Japón'],
   more='También de Lola Labs', wd='Los resultados de tu Speedtest Tracker autoalojado, en widgets en la pantalla de inicio de iPhone y Android. App en inglés.',
   lh='Lola existe', lp='El estudio lleva el nombre de nuestra gata. Atigrada, de pecho blanco y difícil de impresionar.',
   lola='Lola, una gata atigrada de pecho blanco y ojos amarillos, mirando a la cámara',
   bh='Es la del logo.', fig='Lola sentada en una silla, con la línea del logo dibujada a su alrededor',
   ch='Lola te deja en visto.\nNosotros no.', c=['Ayuda con TripQuill', 'Prensa', 'Otros temas'], pressl='Página de prensa', priv='Privacidad',
   nf_title='Página no encontrada · Lola Labs', nf_h='Esta página no existe.', nf_p='Ni Lola la encontró.', nf_a='Ir a la página de inicio', nf_alt='Lola asomándose detrás de una pared'),
}
NL = '\n'  # a line break inside a heading
LANGS = list(T)
NAMES = {'en': 'English', 'pt': 'Português', 'es': 'Español'}

# ---------------------------------------------------------------- pages
e = html.escape
ver = lambda f: hashlib.sha1((ROOT / f).read_bytes()).hexdigest()[:10]


def head(t, title, desc, url, extra=''):
    return f'''<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="{PAPER}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{DARK}" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/outfit-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={ver('assets/site.css')}">
<script>document.documentElement.classList.add('js')</script>
{STATS}{extra}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Lola Labs">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Lola Labs">
<meta property="og:locale" content="{t['og']}">
<meta name="twitter:card" content="summary_large_image">
</head>'''


def lang_nav(cur):
    t = T[cur]
    here = ' aria-current="page"'
    # Visible "EN", spoken "EN, English": the name people see stays part of the name they hear.
    links = ''.join(f'<a href="{T[l]["path"]}" lang="{T[l]["lang"]}" hreflang="{T[l]["hreflang"]}"'
                    f'{here if l == cur else ""}>{l.upper()}<span class="sr">, {NAMES[l]}</span></a>' for l in LANGS)
    return f'<nav class="lang" aria-label="{t["nav"]}">{links}</nav>'


ARROW = ('<svg class="ar" viewBox="0 0 40 30" aria-hidden="true" focusable="false">'
         '<path d="M37 4C30 17 19 24 5 25M12 19L5 25L13 29"/></svg>')


def headline(t):
    """The headline with a handwritten note on its second word ("small"); the first line ends there on wide screens."""
    w = t['h1'].split(' ')
    return (f'{e(w[0])} <span class="nw">{e(w[1])}<span class="hn"> {e(t["note"])}{ARROW}</span></span>'
            f'<br class="wb"> {e(" ".join(w[2:]))}')


def page(code):
    t = T[code]
    url = SITE + t['path']
    alts = ''.join(f'\n<link rel="alternate" hreflang="{T[l]["hreflang"]}" href="{SITE}{T[l]["path"]}">' for l in LANGS)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Lola Labs', 'url': SITE + '/',
                     'logo': SITE + '/icon-512.png', 'email': HELLO}, ensure_ascii=False)
    extra = (f'\n<link rel="canonical" href="{url}">{alts}\n<link rel="alternate" hreflang="x-default" href="{SITE}/">'
             f'\n<script type="application/ld+json">{ld}</script>')
    phones = ''.join(f'<div class="ph"><img src="/img/{code}-{i}.webp" width="480" height="1043" alt="{e(t["shots"][i - 1])}" loading="lazy"></div>' for i in (1, 2, 3))
    facts = ''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in t['facts'])
    pics = ''.join(
        f'<figure class="pic"><div><img src="/img/{n}-ink.webp" width="{w}" height="{h}" alt="" loading="lazy">'
        f'<img src="/img/{n}-color.webp" width="{w}" height="{h}" alt="" loading="lazy"></div><figcaption>{e(t["dc"][i])}</figcaption></figure>'
        for i, (n, w, h) in enumerate([('br-sugarloaf', 761, 391), ('gr-santorini', 640, 580), ('jp-fuji', 640, 238)]))
    p = TRACE_PHOTO
    trace = ''.join(f'<path pathLength="1" d="{s}"/>' for s in SUBPATHS)
    return head(t, t['title'], t['desc'], url, extra) + f'''
<body>
<a class="skip" href="#intro">{t['skip']}</a>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{SYMBOL}</svg>
<div id="site">
<svg id="yarn" aria-hidden="true" focusable="false"><path id="yp"/><g id="ball"><circle r="19" fill="var(--yarn)"/><g fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.8" stroke-linecap="round"><path d="M-14 -9Q0 -17 13 -11M-17 -1Q0 -10 17 -2M-15 9Q-2 -1 15 8"/><path d="M-6 16Q-2 4 9 15"/></g></g></svg>
<div class="hero">
<header class="w top"><a class="logo" href="{t['path']}">{mark()}Lola Labs</a>{lang_nav(code)}</header>
<div class="w in" id="intro" tabindex="-1"><div class="txt"><h1>{headline(t)}</h1><p class="lead">{e(t['lead'])}</p></div><div class="sit">{mark(True)}</div></div>
</div>
<main id="main">
<section class="app" aria-labelledby="tq"><div class="w"><div>
<div class="tq"><img src="/img/tripquill.png" width="192" height="192" alt=""><h2 id="tq">TripQuill</h2></div>
<p class="lead">{e(t['tqp'])}</p>
<div class="btns"><a class="b f" href="{t['tq']}">{e(t['visit'])}</a><a class="b" href="{TQ_STORE}">{e(t['store'])}</a></div>
<dl>{facts}</dl>
</div><div class="fan">{phones}</div></div></section>
<section class="draw" aria-labelledby="dh"><div class="w"><h2 id="dh">{e(t['dh'])}</h2><div class="pics">{pics}</div></div></section>
<section class="more" aria-labelledby="more"><div class="w"><h2 id="more">{e(t['more'])}</h2>
<div class="card"><img src="/img/speedtest-widget.png" width="192" height="192" alt=""><div><h3>Widget for Speedtest Tracker</h3><p>{e(t['wd'])}</p>
<div class="links"><a href="{WIDGET_STORE}">App Store</a><a href="{WIDGET_PLAY}">Google Play</a></div></div></div>
</div></section>
<section class="lola" aria-labelledby="lh"><div class="w"><img src="/img/lola.webp" width="846" height="963" alt="{e(t['lola'])}" loading="lazy"><div class="txt"><h2 id="lh">{e(t['lh'])}</h2><p>{e(t['lp'])}</p></div></div></section>
<section class="bec" aria-labelledby="bh"><div class="stk"><div class="w"><h2 id="bh">{e(t['bh'])}</h2><div class="fig"><svg viewBox="{TRACE_VIEW}" role="img" aria-label="{e(t['fig'])}"><image href="{p['href']}" x="{p['x']}" y="{p['y']}" width="{p['w']}" height="{p['h']}"/><g id="tr">{trace}</g></svg></div></div></div></section>
<div class="end"><section class="w con" aria-labelledby="ch"><h2 id="ch">{e(t['ch']).replace(NL, ' <br>')}</h2><ul class="ct">
<li><span>{e(t['c'][0])}</span><a href="mailto:support@tripquill.app">support@tripquill.app</a></li>
<li><span>{e(t['c'][1])}</span><a href="{t['press']}">{e(t['pressl'])}</a></li>
<li><span>{e(t['c'][2])}</span><a href="mailto:{HELLO}">{HELLO}</a></li></ul></section></div>
</main>
<div class="end"><div class="word" aria-hidden="true"><span>Lola</span>{mark(True)}<span>Labs</span></div>
<footer class="w foot"><span>© 2026 Lola Labs</span><a href="https://tripquill.app/privacy/policy?lang={code}">{e(t['priv'])}</a><span>lolalabs.io</span></footer></div>
</div>
<script src="/assets/site.js?v={ver('assets/site.js')}" defer></script>
</body>
</html>
'''


def not_found():
    t = T['en']
    words = {c: {k: T[c][k] for k in ('lang', 'path', 'nf_title', 'nf_h', 'nf_p', 'nf_a', 'nf_alt')} for c in LANGS}
    # One file serves every missing address: it speaks the language of the address, else the browser's.
    pick = (f'<script>(()=>{{const W={json.dumps(words, ensure_ascii=False)},p=location.pathname,n=(navigator.language||"").slice(0,2),'
            f'c=p.startsWith("/pt/")?"pt":p.startsWith("/es/")?"es":p.startsWith("/legal/")?"en":(W[n]?n:"en"),w=W[c];if(c==="en")return;'
            f'document.documentElement.lang=w.lang;document.title=w.nf_title;addEventListener("DOMContentLoaded",()=>{{'
            f'for(const[k,v]of Object.entries(w)){{const el=document.querySelector(`[data-t="${{k}}"]`);if(el)el.textContent=v}}'
            f'const h=document.querySelector("[data-home]");h.href=w.path;document.querySelector(".logo").href=w.path;'
            f'document.querySelector(".nf img").alt=w.nf_alt}})}})()</script>')
    return head(t, t['nf_title'], t['desc'], SITE + '/', '\n<meta name="robots" content="noindex">\n' + pick) + f'''
<body class="nf">
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{SYMBOL}</svg>
<header class="w top"><a class="logo" href="/">{mark()}Lola Labs</a></header>
<main class="w"><div><h1 data-t="nf_h">{e(t['nf_h'])}</h1><p class="lead" data-t="nf_p">{e(t['nf_p'])}</p>
<div class="btns"><a class="b f" href="/" data-home data-t="nf_a">{e(t['nf_a'])}</a></div></div>
<img src="/img/lola-hide.webp" width="640" height="923" alt="{e(t['nf_alt'])}"></main>
</body>
</html>
'''


def sitemap():
    alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{T[l]["hreflang"]}" href="{SITE}{T[l]["path"]}"/>' for l in LANGS)
    urls = ''.join(f'<url><loc>{SITE}{T[l]["path"]}</loc><lastmod>{UPDATED}</lastmod>{alts}'
                   f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/></url>\n' for l in LANGS)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n')


# ---------------------------------------------------------------- icons and share image
def centered(scale, size=120):
    cx, cy = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2
    return f'translate({size / 2} {size / 2}) scale({scale}) translate({-cx:.2f} {-cy:.2f})'


def favicon_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect width="120" height="120" rx="26" fill="{DARK}"/>'
            f'<path transform="{centered(.8)}" d="{LOGO_D}" fill="none" stroke="{TAN}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')


def logo_svg(size, color, stroke, scale, bg=None, radius=0):
    rect = f'<rect width="120" height="120" rx="{radius}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 120 120">{rect}'
            f'<path transform="{centered(scale)}" d="{LOGO_D}" fill="none" stroke="{color}" stroke-width="{stroke}" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def render(shots):
    """Draws each (file, html, width, height) with Chrome, the same engine that draws the site."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        for name, body, w, h in shots:
            pg = browser.new_page(viewport={'width': w, 'height': h})
            pg.set_content(f'<!DOCTYPE html><html><body style="margin:0;background:transparent">{body}</body></html>')
            pg.evaluate('document.fonts.ready')
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(ROOT / name), omit_background=True)
            pg.close()
        browser.close()
    for name, *_ in shots:  # smaller files, same pixels
        Image.open(ROOT / name).save(ROOT / name, optimize=True)


def og_html():
    import base64
    font = base64.b64encode((ROOT / 'assets/fonts/outfit-latin.woff2').read_bytes()).decode()
    return (f'<style>@font-face{{font-family:O;font-weight:500 600;src:url(data:font/woff2;base64,{font})}}'
            f'.og{{width:1200px;height:630px;background:{PAPER};display:flex;align-items:center;gap:58px;padding-left:150px;box-sizing:border-box;font-family:O}}'
            f'b{{display:block;font-weight:600;font-size:150px;line-height:1;letter-spacing:-.02em;color:{BROWN}}}'
            f'i{{display:block;font-style:normal;font-weight:500;font-size:44px;color:#6b5d52;margin-top:26px;padding-left:6px}}</style>'
            f'<div class="og">{logo_svg(330, BROWN, LOGO_W, 1.1)}<div><b>Lola Labs</b><i>lolalabs.io</i></div></div>')


def write(rel, text):
    f = ROOT / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)


if __name__ == '__main__':
    for code in LANGS:
        write(T[code]['path'].strip('/') + '/index.html' if T[code]['path'] != '/' else 'index.html', page(code))
    write('404.html', not_found())
    write('sitemap.xml', sitemap())
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    write('favicon.svg', favicon_svg())
    render([('favicon-32.png', logo_svg(32, TAN, 10, .8, DARK, 26), 32, 32),
            ('apple-touch-icon.png', logo_svg(180, TAN, 8, .7, DARK), 180, 180),
            ('icon-512.png', logo_svg(512, TAN, 7, .64, DARK), 512, 512),
            ('og.png', og_html(), 1200, 630)])
    print('built', ', '.join(T[c]['path'] for c in LANGS), '404.html, sitemap.xml, robots.txt, icons, og.png')
