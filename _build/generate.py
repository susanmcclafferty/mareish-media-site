#!/usr/bin/env python3
"""Generate the Mareish Media static site.

Run from anywhere:
  python3 _build/generate.py                 rebuild the site in place (repository root), clean URLs for GitHub Pages
  python3 _build/generate.py OUT --preview   build a copy in OUT whose links point at index.html files (claude.ai preview)

Content lives in _build/data.json (series, works, pairings, room views).
Page text lives in this file. Artwork files live in images/<series>/; add the full-size
JPEG there and list it in data.json, and the 800px copy is made automatically.
"""
import json, os, re, shutil, sys, html
from PIL import Image, ImageOps

BASE = "https://www.mareishmedia.com"   # live address, used for canonical links, sitemap and sharing images
B = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(B)                # repository root: images/ live here
args = [a for a in sys.argv[1:] if not a.startswith("--")]
PREVIEW = "--preview" in sys.argv
OUT = os.path.abspath(args[0]) if args else ROOT
IN_PLACE = OUT == ROOT

d = json.load(open(f"{B}/data.json"))
FEATURED, MORE, ROOMS, PAIRS = d["C"], d["MORE"], d["ROOMS"], d["PAIRS"]
SERIES = FEATURED + MORE
EMAIL = "info@mareishmedia.com"
IG = "https://www.instagram.com/mareishmedia/"
FB = "https://www.facebook.com/mareishmedia"

IG_PATH = "M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"
FB_PATH = "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"

def social(cls="social"):
    def ic(url, label, d):
        return (f'<a href="{url}" aria-label="{label}" title="{label}" target="_blank" rel="noopener">'
                f'<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="{d}"/></svg></a>')
    return f'<span class="{cls}">' + ic(IG, "Mareish Media on Instagram", IG_PATH) + ic(FB, "Mareish Media on Facebook", FB_PATH) + '</span>'
GALLERY = "https://equineinstincts.com/"

esc = lambda s: html.escape(str(s), quote=True)

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

# ---------------------------------------------------------------- works index
WORKS = []          # ordered list of all works
BYTITLE = {}
for s in SERIES:
    for w in s["works"]:
        if isinstance(w, str):
            continue
        w = dict(w)
        w["series"] = s
        w["slug"] = slug(w["t"])
        WORKS.append(w)
        BYTITLE[w["t"]] = w
assert len({w["slug"] for w in WORKS}) == len(WORKS), "duplicate work slug"

# ---------------------------------------------------------------- images
def prep_images():
    if not IN_PLACE:
        if os.path.exists(f"{OUT}/images"):
            shutil.rmtree(f"{OUT}/images")
        shutil.copytree(f"{ROOT}/images", f"{OUT}/images")
    # true dimensions + 800px variants for grids and slow connections
    for root, _, files in os.walk(f"{OUT}/images"):
        for f in files:
            if not f.endswith(".jpg") or f.endswith("-800.jpg"):
                continue
            p = os.path.join(root, f)
            im = Image.open(p)
            if max(im.size) > 900 and not os.path.exists(p[:-4] + "-800.jpg"):
                sm = im.copy()
                sm.thumbnail((800, 800), Image.LANCZOS)
                sm.convert("RGB").save(p[:-4] + "-800.jpg", "JPEG", quality=80, optimize=True, progressive=True)
    for w in WORKS:
        im = Image.open(f"{OUT}/{w['img']}")
        w["w"], w["h"] = im.size
    for r in ROOMS:
        im = Image.open(f"{OUT}/images/in-situ/{r['f']}.jpg")
        r["w"], r["h"] = im.size
    # sharing image for the home page, 1200x630
    os.makedirs(f"{OUT}/images/share", exist_ok=True)
    im = Image.open(f"{OUT}/images/colorful-coats/tequila-sunrise.jpg").convert("RGB")
    im = ImageOps.fit(im, (1200, 630), Image.LANCZOS, centering=(0.5, 0.45))
    im.save(f"{OUT}/images/share/mareish-media.jpg", "JPEG", quality=84, optimize=True)

def has800(path):
    return os.path.exists(f"{OUT}/{path[:-4]}-800.jpg")

def img(pre, path, w, h, alt, sizes="100vw", lazy=True, cls="", extra=""):
    src = pre + path
    srcset = ""
    if has800(path):
        srcset = f' srcset="{esc(pre + path[:-4])}-800.jpg 800w, {esc(src)} {w}w" sizes="{sizes}"'
    c = f' class="{cls}"' if cls else ""
    ld = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img{c} src="{esc(src)}"{srcset} width="{w}" height="{h}"{ld} alt="{esc(alt)}"{extra}>'

# ---------------------------------------------------------------- links
def href(pre, page):
    """page: '' for home, or 'about', 'series/x', 'works/y', 'pairings'."""
    if page == "":
        return pre + "index.html" if PREVIEW else (pre or "./")
    return pre + page + ("/index.html" if PREVIEW else "/")

def url(page):
    return BASE + "/" + (page + "/" if page else "")

# ---------------------------------------------------------------- shared chrome
CSS = open(f"{B}/base.css").read() + open(f"{B}/extra.css").read()

def head(pre, page, title, desc, image, jsonld, imgw=1200, imgh=630):
    canon = url(page)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Mareish Media">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/{image}">
<meta property="og:image:width" content="{imgw}">
<meta property="og:image:height" content="{imgh}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{pre}favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="{pre}icon-512.png">
<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,500;1,6..96,400&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/site.css">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

def header(pre, current):
    def a(page, label):
        cur = ' aria-current="page"' if current and current == page else ""
        if page.startswith("#"):
            target = href(pre, "") + page
        else:
            target = href(pre, page)
        return f'<a href="{esc(target)}"{cur}>{label}</a>'
    return f"""<header class="top">
  <div class="wrap">
    <a class="brand" href="{href(pre, '')}"><b>Mareish Media</b><small>Susan McClafferty</small></a>
    <nav aria-label="Main">
      {a('#series', 'Series')}
      {a('pairings', 'Pairings')}
      {a('about', 'About')}
      {a('#press', 'Press')}
      <a href="mailto:{EMAIL}" class="inq" data-inquire="">Inquire</a>
    </nav>
    {social("social hdr")}
  </div>
</header>
<main id="main">
"""

def footer(pre):
    return f"""</main>
<footer class="band">
  <div class="wrap">
    <div><b>Mareish Media</b><br>Fine art equine photographs by Susan McClafferty<br>Ocala, Florida</div>
    <div>Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br>{social("social foot")}<br><a href="#" data-news>Join the newsletter</a><br>Works available by private inquiry<br>&copy; 2026 Mareish Media LLC. All images are the property of the artist.</div>
  </div>
</footer>

<div class="veil" id="veil" role="dialog" aria-modal="true" aria-labelledby="inqTitle">
  <div class="sheet" id="sheet">
    <form id="inqForm" novalidate>
      <h2 id="inqTitle">Inquire</h2>
      <p class="sub" id="inqSub">Tell Susan which work interests you. She replies personally.</p>
      <input type="hidden" name="_subject" value="Website inquiry, Mareish Media">
      <div class="row2">
        <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name"></div>
        <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
      </div>
      <div class="field"><label for="f-work">Work</label><input id="f-work" name="work" placeholder="Title of the work, or a series"></div>
      <div class="row2">
        <div class="field"><label for="f-size">Size in mind</label><select id="f-size" name="size"><option>Not sure yet</option><option>Up to 24 in</option><option>30 to 40 in</option><option>48 in and larger</option></select></div>
        <div class="field"><label for="f-where">Where it will hang</label><select id="f-where" name="where"><option>Home</option><option>Office or hospitality</option><option>Interior design project</option><option>Other</option></select></div>
      </div>
      <div class="field"><label for="f-msg">Message</label><textarea id="f-msg" name="message"></textarea></div>
      <p class="err" id="inqErr" aria-live="polite"></p>
      <p class="note" style="margin-top:0">You can also email <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <div class="acts"><button class="btn acc" type="submit">Send inquiry</button><button class="linkbtn" type="button" data-close>Cancel</button></div>
    </form>
    <div class="done" aria-live="polite">
      <h2>Thank you</h2>
      <p class="sub" id="doneMsg"></p>
      <button class="btn" type="button" data-close>Close</button>
    </div>
  </div>
</div>
<div class="nveil" id="nveil" role="dialog" aria-modal="true" aria-labelledby="newsTitle" hidden>
  <div class="nsheet" id="nsheet">
    <button class="nx" type="button" data-nclose aria-label="Close">&times;</button>
    <div class="npic"><img src="{pre}images/colorful-coats/lilac-fizz-1-800.jpg" alt="" width="600" height="800" loading="lazy"></div>
    <div class="nbody">
      <form id="newsForm" novalidate>
        <p class="nkick">The Mareish Media list</p>
        <h2 id="newsTitle">See new work first</h2>
        <p class="sub">A short monthly letter from Susan's traveling studio: new work before it appears on social media, the story behind each piece, exhibition news, and first word when a unique work is offered. Unsubscribe anytime.</p>
        <div class="nnames"><div class="field"><label for="n-name">First name</label><input id="n-name" name="fields[first_name]" autocomplete="given-name"></div><div class="field"><label for="n-last">Last name</label><input id="n-last" name="fields[last_name]" autocomplete="family-name"></div></div>
        <div class="field"><label for="n-email">Email</label><input id="n-email" name="email_address" type="email" autocomplete="email" required></div>
        <p class="err" id="newsErr" aria-live="polite"></p>
        <button class="btn acc" type="submit">Join the list</button>
        <button class="linkbtn" type="button" data-nclose>No thanks</button>
      </form>
      <div class="ndone" aria-live="polite"><h2>Thank you</h2><p class="sub" id="newsDone"></p><button class="btn" type="button" data-nclose>Close</button></div>
    </div>
  </div>
</div>
<script src="{pre}assets/site.js" defer></script>
</body>
</html>
"""

def crumbs(pre, items):
    out = []
    for i, (label, page) in enumerate(items):
        if page is None:
            out.append(f'<span aria-current="page">{esc(label)}</span>')
        else:
            out.append(f'<a href="{href(pre, page)}">{esc(label)}</a>')
        if i < len(items) - 1:
            out.append('<span aria-hidden="true">/</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + "".join(out) + "</nav>"

def crumb_ld(items):
    """items: list of (label, page) where page is a site page key."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": label, "item": url(page)}
                                for i, (label, page) in enumerate(items)]}

PERSON = {"@type": "Person", "@id": BASE + "/#susan", "name": "Susan McClafferty",
          "jobTitle": "Fine art photographer", "url": BASE + "/about/",
          "image": BASE + "/images/about/susan-mcclafferty.jpg", "email": "mailto:" + EMAIL,
          "address": {"@type": "PostalAddress", "addressLocality": "Ocala", "addressRegion": "FL", "addressCountry": "US"},
          "sameAs": [IG, FB], "knowsAbout": ["Fine art photography", "Equine photography", "Contemporary art"],
          "affiliation": {"@type": "ArtGallery", "name": "The Gallery Off 80th", "url": GALLERY}}

def write(page, content):
    path = f"{OUT}/{page}/index.html" if page else f"{OUT}/index.html"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(content)

# ---------------------------------------------------------------- shared blocks
def cover_tile(pre, s):
    w = next((x for x in WORKS if x["series"] is s and s.get("cover") and s["cover"] in x["img"]), None)
    if not w:
        w = next(x for x in WORKS if x["series"] is s)
    light = " light" if w.get("light") else ""
    return f'<div class="pic{light}">{img(pre, w["img"], w["w"], w["h"], w["alt"], "(max-width:600px) 100vw, 50vw")}</div>'

def pair_name(p):
    return p.get("name") or " + ".join(p["works"])

def pair_type(n):
    words = ["", "", "", "", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
    return "Diptych" if n == 2 else "Triptych" if n == 3 else "Set of " + (words[n] if n < len(words) else str(n))

def pair_series(p):
    seen = []
    for t in p["works"]:
        n = BYTITLE[t]["series"]["name"]
        if n not in seen:
            seen.append(n)
    return " and ".join(seen)

def hang(pre, p, link=True):
    xs = [BYTITLE[t] for t in p["works"]]
    def one(x, style=""):
        cls = "lt" if x.get("light") else ""
        im = img(pre, x["img"], x["w"], x["h"], x["alt"], "200px", cls=cls, extra=style)
        return f'<a href="{href(pre, "works/" + x["slug"])}">{im}</a>' if link else im
    if len(xs) > 4 and not p.get("row"):
        cols = -(-len(xs) // 2)
        return (f'<div class="hang grid" style="--c:{cols};max-width:calc({cols} * clamp(90px,10vw,150px) + {cols-1} * 14px)">'
                + "".join(one(x) for x in xs) + "</div>")
    R = sum(x["w"] / x["h"] for x in xs)
    return (f'<div class="hang" style="--r:{R:.3f};--n:{len(xs)}">'
            + "".join(one(x, f' style="flex:{x["w"]/x["h"]:.3f} 1 0"') for x in xs) + "</div>")

PRESS = [
    ("https://www.erahc.org/articles#marishmedia", "Iberian Horse Alliance", "“A Hunter-Jumper Finds Her Baroque,” written by Susan McClafferty, June 2026"),
    ("https://issuu.com/wynnwood/docs/equestrian_living_-_november_december_2025", "Equestrian Living", "“The Unique Photography of Susan McClafferty,” November/December 2025"),
    ("https://www.theplaidhorse.com/2025/02/17/behind-the-art/", "The Plaid Horse", "“Behind the Art,” written by Susan McClafferty, February 2025"),
    ("https://sidelinesmagazine.com/general/susan-mcclafferty-a-unique-angle-on-horse/", "Sidelines", "“Susan McClafferty: A Unique Angle on Horses,” January 2025"),
    ("https://online.anyflip.com/rtndf/lsxt/mobile/index.html", "EQLuxe", "Feature Q&A with Susan McClafferty, Holiday 2024"),
    ("https://www.youtube.com/watch?v=p_ZvKRBlqn0", "Equine Mastery", "“The Celebration of Horses with Susan McClafferty,” video, August 2024"),
]
press_li = "".join(f'<li><a href="{esc(u)}">{esc(n)}</a><small>{esc(s)}</small></li>' for u, n, s in PRESS)
YJ = "https://www.yjcontemporary.com/exhibitions/womenbehindthelens2026"

COLLECT_TEXT = f"""<p>Works are offered by private inquiry. Each is produced for its placement, on fine art paper, including metallic papers, as a dye sublimation print on aluminum, or as a UV print on Dibond. Scale and presentation are decided with the artist, so every piece suits the space it will live in.</p>
      <p><strong>Unique works.</strong> An image that has not yet been sold can be acquired as a unique work, and is then not sold to anyone else. The artist retains two artist’s proofs and may reproduce the image in publications and exhibitions, but no other print is offered for sale.</p>
      <p>To see the work in person, visit <a href="{GALLERY}">The Gallery Off 80th</a> at the World Equestrian Center in Ocala, Florida, which represents and sells Susan’s work.</p>"""

# ---------------------------------------------------------------- home
def build_home():
    pre = ""
    hero = BYTITLE["Tequila Sunrise"]
    tiles = "".join(f'\n      <a class="tile" href="{href(pre, "series/" + s["id"])}">{cover_tile(pre, s)}<h3>{esc(s["name"])}</h3><p>{esc(s["line"])}</p></a>' for s in FEATURED)
    more = "".join(f'<a href="{href(pre, "series/" + s["id"])}">{esc(s["name"])}</a>' for s in MORE)
    rooms = "".join(f'<figure class="slide">{img(pre, "images/in-situ/" + r["f"] + ".jpg", r["w"], r["h"], r["c"] + ", shown in a room", "(max-width:600px) 86vw, 40vw")}<figcaption>{esc(r["c"])}</figcaption></figure>' for r in ROOMS)
    gw = next(r for r in ROOMS if r["f"] == "cc-gallery-wall")
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#site", "name": "Mareish Media", "url": BASE + "/",
           "description": "Fine art equine photographs by Susan McClafferty", "publisher": {"@id": BASE + "/#susan"}},
          dict({"@context": "https://schema.org"}, **PERSON)]
    body = f"""<section class="hero" aria-label="Featured work">
  <div class="name"><h1>Susan McClafferty</h1><p>Fine art equine photographs. Ocala, Florida.</p><p><a href="{href(pre, 'works/' + hero['slug'])}">Tequila Sunrise, from Colorful Coats</a></p></div>
  <figure>{img(pre, hero['img'], hero['w'], hero['h'], hero['alt'], '(max-width:760px) 100vw, 63vw', lazy=False)}</figure>
</section>
<section class="band" id="intro">
  <div class="wrap statement">
    <h2>The equine as surface, canvas and mark</h2>
    <div>
      <p>Susan McClafferty makes fine art equine photographs in which horses and their kin are at once the subject, the surface and the brushstroke. Color, pattern and light are pushed until a familiar animal reads as a painting, an abstraction or a line of ink.</p>
      <p>Based in Ocala, Florida, she works with a traveling studio that she brings to her subjects. Her series are built slowly and released as finished bodies of work, made for collectors who want equines taken seriously as a subject of contemporary art.</p>
      <div class="acts"><a class="btn" href="#series">View the series</a><a class="btn" href="{href(pre, 'about')}">About the artist</a></div>
    </div>
  </div>
</section>
<section class="band" id="series">
  <div class="wrap">
    <div class="sechead"><h2>Series</h2><p>Each series follows one approach, repeated across different animals until it becomes a body of work.</p></div>
    <div class="tiles">{tiles}
    </div>
    <div class="more"><span>Also</span>{more}</div>
  </div>
</section>
<section class="band pteaser">
  <div class="wrap ptwrap">
    <div class="wall">{hang(pre, PAIRS[0])}</div>
    <div><h2>Pairings</h2><p>Works chosen to hang together, from diptychs to larger sets, within a series or across series.</p><a class="btn" href="{href(pre, 'pairings')}">View the pairings</a></div>
  </div>
</section>
<section class="band" id="on-the-wall">
  <div class="wrap">
    <div class="sechead"><h2>On the wall</h2><p>How the work reads at scale, in homes, offices and public spaces. These room views are digital visualizations.</p></div>
    <div class="rail" id="rail" tabindex="0" aria-label="Room views">{rooms}</div>
    <div class="railnav"><button class="btn" type="button" data-rail="-1" aria-label="Previous room view">Previous</button><button class="btn" type="button" data-rail="1" aria-label="Next room view">Next</button></div>
  </div>
</section>
<section class="band wallband" id="press">
  <div class="wrap">
    <div class="sechead"><h2>Press and galleries</h2></div>
    <div class="recog">
      <div><h3>Press</h3><ul>{press_li}</ul></div>
      <div><h3>Galleries and collections</h3><ul>
        <li><a href="{GALLERY}">The Gallery Off 80th</a><small>Representing gallery, World Equestrian Center, Ocala, Florida</small></li>
        <li><a href="{YJ}">YJ Contemporary Fine Art</a><small>Women Behind the Lens VI, group exhibition, East Greenwich, Rhode Island, March 2026</small></li>
        <li>Lori Bruno Designs<small>Five works in the studio collection, Bucks County, Pennsylvania</small></li></ul></div>
    </div>
  </div>
</section>
<section class="band" id="collect">
  <div class="wrap collect">
    <div>
      <h2>Collecting the work</h2>
      {COLLECT_TEXT}
      <button class="btn acc" type="button" data-inquire="">Begin an inquiry</button>
      <p class="note">Or email <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
    <figure class="roomfig">{img(pre, 'images/in-situ/cc-gallery-wall.jpg', gw['w'], gw['h'], 'Colorful Coats works hung along a gallery wall', '(max-width:860px) 100vw, 45vw')}<figcaption>Colorful Coats on a gallery wall. Digital visualization.</figcaption></figure>
  </div>
</section>
"""
    title = "Susan McClafferty | Fine Art Equine Photography | Mareish Media"
    desc = "Fine art equine photography by Susan McClafferty, Ocala, Florida. Colorful Coats, Lofty Looks, Painterly Patterns and more, available by private inquiry."
    write("", head(pre, "", title, desc, "images/share/mareish-media.jpg", ld) + header(pre, "") + body + footer(pre))

# ---------------------------------------------------------------- series
def series_desc(s):
    base = s["intro"]
    if len(base) > 150:
        base = base[:base.rfind(" ", 0, 147)].rstrip(",.;") + "…"
    return base

def build_series(i, s):
    pre = "../../"
    page = "series/" + s["id"]
    prev, nxt = SERIES[i - 1], SERIES[(i + 1) % len(SERIES)]
    main = [w for w in WORKS if w["series"] is s and not w.get("sub")]
    subs = s.get("subs") or {}
    blocks = []
    for k, w in enumerate(main):
        wl = href(pre, "works/" + w["slug"])
        light = ' class="light"' if w.get("light") else ""
        ex = f'<dt>Exhibited</dt><dd>{esc(w["ex"])}</dd>' if w.get("ex") else ""
        pw = "".join(f'<dt>Pairs with</dt><dd><a href="{href(pre, "pairings")}#p-{p["id"]}">{esc(p.get("name") or " + ".join(x for x in p["works"] if x != w["t"]))}</a></dd>' for p in PAIRS if w["t"] in p["works"])
        blocks.append(f"""
    <article class="work">
      <figure{light}><a href="{wl}">{img(pre, w['img'], w['w'], w['h'], w['alt'], '(max-width:700px) 100vw, 66vw', lazy=k > 0)}</a></figure>
      <div class="label"><h2><a href="{wl}">{esc(w['t'])}</a></h2>
        <dl><dt>Series</dt><dd>{esc(s['name'])}</dd>{ex}{pw}</dl>
        <a class="viewlink" href="{wl}">View this work</a><br>
        <button class="btn acc" type="button" data-inquire="{esc(w['t'])}">Inquire about this work</button></div>
    </article>""")
    subhtml = ""
    for sname, stext in subs.items():
        sw = [w for w in WORKS if w["series"] is s and w.get("sub") == sname]
        pid = next((p["id"] for p in PAIRS if set(p["works"]) == {w["t"] for w in sw}), None)
        wall = f'<p class="instl"><a class="btn" href="{href(pre, "pairings")}#p-{pid}">See the {esc(sname)} wall</a></p>' if pid else ""
        cards = "".join(f'<article><a href="{href(pre, "works/" + w["slug"])}"><div class="pic">{img(pre, w["img"], w["w"], w["h"], w["alt"], "(max-width:600px) 50vw, 20vw")}</div></a><h3><a href="{href(pre, "works/" + w["slug"])}">{esc(w["t"])}</a></h3><button class="linkbtn acc2" type="button" data-inquire="{esc(w["t"])}">Inquire</button></article>' for w in sw)
        subhtml += f"""<section class="subser" id="sub-{slug(sname)}"><div class="chead"><div><p class="ptype">Sub-series</p><h2>{esc(sname)}</h2></div><div><p>{esc(stext)}</p>{wall}</div></div>
    <div class="subgrid">{cards}</div></section>"""
    room = ""
    if s.get("room"):
        r = next(x for x in ROOMS if x["f"] == s["room"])
        room = f'<figure class="roomfig">{img(pre, "images/in-situ/" + r["f"] + ".jpg", r["w"], r["h"], r["c"] + ", shown in a room", "100vw", lazy=False)}<figcaption>{esc(r["c"])}. Digital visualization showing scale.</figcaption></figure>'
    note = f'<p class="note">{esc(s["note"])}</p>' if s.get("note") else ""
    inst = f'<p class="instl"><button class="btn acc" type="button" data-inquire="{esc(s["name"])} installation">Inquire about an installation</button></p>' if s.get("install") else ""
    allw = [w for w in WORKS if w["series"] is s]
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": s["name"] + ", a series by Susan McClafferty",
           "url": url(page), "description": s["intro"], "author": {"@id": BASE + "/#susan"},
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": url("works/" + w["slug"]), "name": w["t"]} for n, w in enumerate(allw)]}},
          crumb_ld([("Home", ""), (s["name"], page)])]
    body = f"""<section class="band"><div class="wrap">
  <div class="chead"><div>{crumbs(pre, [("Home", ""), (s["name"], None)])}<h1>{esc(s["name"])}</h1></div><div><p>{esc(s["intro"])}</p>{note}{inst}</div></div>
  {room}
  <div class="works">{"".join(blocks)}
  </div>
  {subhtml}
  <nav class="pager" aria-label="Other series"><a href="{href(pre, 'series/' + prev['id'])}"><small>Previous series</small>{esc(prev['name'])}</a><a href="{href(pre, 'series/' + nxt['id'])}" style="text-align:right"><small>Next series</small>{esc(nxt['name'])}</a></nav>
</div></section>
"""
    cw = next((x for x in allw if s.get("cover") and s["cover"] in x["img"]), allw[0])
    title = f"{s['name']} | Fine Art Equine Photography by Susan McClafferty"
    write(page, head(pre, page, title, series_desc(s), cw["img"], ld, cw["w"], cw["h"]) + header(pre, "") + body + footer(pre))

# ---------------------------------------------------------------- works
def build_work(w):
    pre = "../../"
    page = "works/" + w["slug"]
    s = w["series"]
    sib = [x for x in WORKS if x["series"] is s and x.get("sub") == w.get("sub")]
    k = sib.index(w)
    prev, nxt = sib[k - 1], sib[(k + 1) % len(sib)]
    sub = f'<dt>Sub-series</dt><dd><a href="{href(pre, "series/" + s["id"])}#sub-{slug(w["sub"])}">{esc(w["sub"])}</a></dd>' if w.get("sub") else ""
    ex = f'<dt>Exhibited</dt><dd>{esc(w["ex"])}</dd>' if w.get("ex") else ""
    pw = "".join(f'<dt>Pairs with</dt><dd><a href="{href(pre, "pairings")}#p-{p["id"]}">{esc(p.get("name") or " + ".join(x for x in p["works"] if x != w["t"]))}</a></dd>' for p in PAIRS if w["t"] in p["works"])
    others = [x for x in WORKS if x["series"] is s and x is not w][:4]
    rel = "".join(f'<a href="{href(pre, "works/" + x["slug"])}"><div class="pic{" light" if x.get("light") else ""}">{img(pre, x["img"], x["w"], x["h"], x["alt"], "(max-width:900px) 50vw, 25vw")}</div><h3>{esc(x["t"])}</h3></a>' for x in others)
    light = ' class="light"' if w.get("light") else ""
    ld = [{"@context": "https://schema.org", "@type": "VisualArtwork", "name": w["t"], "url": url(page),
           "image": BASE + "/" + w["img"], "description": w["alt"] + ".", "artform": "Photograph",
           "creator": {"@type": "Person", "@id": BASE + "/#susan", "name": "Susan McClafferty"},
           "isPartOf": {"@type": "CreativeWorkSeries", "name": s["name"], "url": url("series/" + s["id"])},
           "copyrightHolder": {"@type": "Organization", "name": "Mareish Media LLC"}},
          crumb_ld([("Home", ""), (s["name"], "series/" + s["id"]), (w["t"], page)])]
    body = f"""<section class="band"><div class="wrap">
  <div class="wp">
    <figure{light}>{img(pre, w['img'], w['w'], w['h'], w['alt'], '(max-width:860px) 100vw, 68vw', lazy=False)}</figure>
    <div class="label">
      {crumbs(pre, [("Home", ""), (s["name"], "series/" + s["id"]), (w["t"], None)])}
      <h1>{esc(w['t'])}</h1>
      <p>{esc(w['alt'])}.</p>
      <dl><dt>Artist</dt><dd>Susan McClafferty</dd><dt>Series</dt><dd><a href="{href(pre, 'series/' + s['id'])}">{esc(s['name'])}</a></dd>{sub}{ex}{pw}</dl>
      <div class="acts"><button class="btn acc" type="button" data-inquire="{esc(w['t'])}">Inquire about this work</button></div>
      <p class="unique">Available by private inquiry. If this image has not yet been sold, it can also be acquired as a unique work.</p>
    </div>
  </div>
  <div class="related"><h2>More from {esc(s['name'])}</h2><div class="relgrid">{rel}</div></div>
  <nav class="pager" aria-label="More works"><a href="{href(pre, 'works/' + prev['slug'])}"><small>Previous work</small>{esc(prev['t'])}</a><a href="{href(pre, 'works/' + nxt['slug'])}" style="text-align:right"><small>Next work</small>{esc(nxt['t'])}</a></nav>
</div></section>
"""
    title = f"{w['t']}, {s['name']} | Susan McClafferty Fine Art Photography"
    desc = f"{w['t']}, from the {s['name']} series by Susan McClafferty. {w['alt']}. Fine art equine photograph, available by private inquiry."
    if len(desc) > 300:
        desc = desc[:297] + "…"
    write(page, head(pre, page, title, desc, w["img"], ld, w["w"], w["h"]) + header(pre, "") + body + footer(pre))

# ---------------------------------------------------------------- pairings
def build_pairings():
    pre = "../"
    page = "pairings"
    items = ""
    for p in PAIRS:
        n = pair_name(p)
        t = pair_type(len(p["works"]))
        items += f"""
    <article class="pairing" id="p-{p['id']}">
      <div class="wall">{hang(pre, p)}</div>
      <div class="plabel"><p class="ptype">{t}, {esc(pair_series(p))}</p><h2>{esc(n)}</h2><p>{esc(p['note'])}</p>
        <button class="btn acc" type="button" data-inquire="{esc(n)} ({t.lower()})">Inquire about this pairing</button></div>
    </article>"""
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Pairings by Susan McClafferty", "url": url(page),
           "description": "Diptychs, triptychs and larger sets of fine art equine photographs chosen to hang together."},
          crumb_ld([("Home", ""), ("Pairings", page)])]
    body = f"""<section class="band"><div class="wrap">
  <div class="chead"><div>{crumbs(pre, [("Home", ""), ("Pairings", None)])}<h1>Pairings</h1></div><p>Some works speak to each other. These suggested pairings hang two or more works together, from a single series or across series, and each can be sized and arranged for the wall it will live on.</p></div>
  <div class="pairs">{items}
  </div></div></section>
"""
    title = "Pairings: Diptychs, Triptychs and Sets | Susan McClafferty Fine Art Photography"
    desc = "Diptychs, triptychs and larger sets of fine art equine photographs by Susan McClafferty, chosen to hang together, including the Mixed Veg wall."
    write(page, head(pre, page, title, desc, "images/share/mareish-media.jpg", ld) + header(pre, "pairings") + body + footer(pre))

# ---------------------------------------------------------------- about
def build_about():
    pre = "../"
    page = "about"
    ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "url": url(page), "mainEntity": PERSON},
          crumb_ld([("Home", ""), ("About", page)])]
    body = f"""<section class="band"><div class="wrap">
  <div class="abhead">
    <figure class="abfig">{img(pre, 'images/about/susan-mcclafferty.jpg', 1600, 1355, 'Susan McClafferty standing between two of her framed works, with prints laid out on a table in front of her', '(max-width:860px) 100vw, 53vw', lazy=False)}<figcaption>Susan McClafferty with her work</figcaption></figure>
    <div>{crumbs(pre, [("Home", ""), ("About", None)])}<h1>Susan McClafferty</h1><p class="lede">Fine art equine photographer. Ocala, Florida.</p>
      <p>Susan McClafferty (American, based in Ocala, Florida) is a photographer whose work treats the equine as both subject and medium. She works in series, taking up a single formal concern (color, surface pattern, line, or the view from directly above) and pursuing it across many animals. Each series reads less as a record of individual animals than as a sustained study of form.</p>
      <p>In <a href="{href(pre, 'series/colorful-coats')}"><i>Colorful Coats</i></a>, saturated color turns mane and coat into gestural fields that recall abstract painting. <a href="{href(pre, 'series/lofty-looks')}"><i>Lofty Looks</i></a>, photographed from overhead, reduces the animal to shape and contour. <a href="{href(pre, 'series/painterly-patterns')}"><i>Painterly Patterns</i></a> treats coat markings as abstraction, and <a href="{href(pre, 'series/strikingly-striped')}"><i>Strikingly Striped</i></a>, made in black and white under natural light, renders the zebra in motion as an almost calligraphic line.</p>
      <p>McClafferty works with a traveling studio that she brings to her subjects. Her work was included in <a href="{YJ}"><i>Women Behind the Lens VI</i></a> at YJ Contemporary Fine Art (2026) and is represented by <a href="{GALLERY}">The Gallery Off 80th</a> at the World Equestrian Center.</p>
      <div class="acts"><button class="btn acc" type="button" data-inquire="">Contact Susan</button><a class="btn" href="{href(pre, '')}#series">View the series</a></div>
    </div>
  </div>
  <div class="abtext">
    <h2>Artist statement</h2>
    <div>
      <p>I photograph the equine as surface, canvas and mark. A coat can hold color the way a painted ground does; a mane can fall like a stroke of ink; a pattern of spots can read as pure abstraction once the whole animal leaves the frame.</p>
      <p>Each series begins with one question about how these animals can be seen, and I return to it again and again until the answer becomes a body of work. The aim is not to describe a particular animal but to let the equine stand as a legitimate subject of contemporary art, looked at as closely and as seriously as any figure in a painting.</p>
    </div>
  </div>
  <div class="cv">
    <h2>Curriculum vitae</h2>
    <div class="cvgrid">
      <div><h3>Representation</h3><ul><li><a href="{GALLERY}">The Gallery Off 80th</a><small>World Equestrian Center, Ocala, Florida</small></li></ul></div>
      <div><h3>Exhibitions</h3><ul><li><a href="{YJ}">Women Behind the Lens VI</a><small>Group exhibition, YJ Contemporary Fine Art, East Greenwich, Rhode Island, March 2026</small></li></ul></div>
      <div><h3>Collections</h3><ul><li>Lori Bruno Designs<small>Five works in the studio collection, Bucks County, Pennsylvania</small></li></ul></div>
      <div><h3>Press</h3><ul>{press_li}</ul></div>
    </div>
  </div>
  <div class="abcontact"><p>For inquiries, press and exhibitions: <a href="mailto:{EMAIL}">{EMAIL}</a></p><p>Instagram: <a href="{IG}">@mareishmedia</a></p><p>Facebook: <a href="{FB}">@mareishmedia</a></p></div>
</div></section>
"""
    title = "About Susan McClafferty | Fine Art Equine Photographer, Ocala, Florida"
    desc = "Susan McClafferty is a fine art equine photographer based in Ocala, Florida, represented by The Gallery Off 80th at the World Equestrian Center. Statement, CV and press."
    write(page, head(pre, page, title, desc, "images/about/susan-mcclafferty.jpg", ld, 1600, 1355) + header(pre, "about") + body + footer(pre))

# ---------------------------------------------------------------- 404, sitemap, robots
def build_extras():
    # 404 is served from any depth on GitHub Pages, so it uses absolute links to the live root
    pre = "/"
    body = f"""<section class="band err404"><div class="wrap">
  <h1>This page has moved</h1>
  <p>The site has a new layout. You can find every work through the series, or start from the home page.</p>
  <div class="acts" style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn" href="/">Home</a><a class="btn" href="/#series">Series</a><a class="btn" href="/about/">About</a></div>
</div></section>
"""
    h = head(pre, "", "Page not found | Mareish Media", "This page could not be found.", "images/share/mareish-media.jpg", [])
    h = h.replace(f'<link rel="canonical" href="{BASE}/">\n', '<meta name="robots" content="noindex">\n')
    open(f"{OUT}/404.html", "w").write(h + header(pre, "x") + body + footer(pre))
    pages = [""] + ["series/" + s["id"] for s in SERIES] + ["works/" + w["slug"] for w in WORKS] + ["pairings", "about"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages:
        sm.append(f"  <url><loc>{url(p)}</loc></url>")
    sm.append("</urlset>")
    open(f"{OUT}/sitemap.xml", "w").write("\n".join(sm) + "\n")
    open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /_build/\n\nSitemap: {BASE}/sitemap.xml\n")
    open(f"{OUT}/.nojekyll", "w").write("")
    return pages

# ---------------------------------------------------------------- run
GENERATED = ["index.html", "404.html", "sitemap.xml", "robots.txt", ".nojekyll", "favicon.ico", "icon-512.png",
             "apple-touch-icon.png", "assets", "about", "pairings", "series", "works"]
os.makedirs(OUT, exist_ok=True)
for f in GENERATED:
    p = os.path.join(OUT, f)
    if os.path.isdir(p):
        shutil.rmtree(p)
    elif os.path.exists(p):
        os.remove(p)
os.makedirs(f"{OUT}/assets", exist_ok=True)
prep_images()
open(f"{OUT}/assets/site.css", "w").write(CSS)
shutil.copy(f"{B}/site.js", f"{OUT}/assets/site.js")
for f in ("favicon.ico", "icon-512.png", "apple-touch-icon.png"):
    shutil.copy(f"{B}/icons/{f}", f"{OUT}/{f}")
build_home()
for i, s in enumerate(SERIES):
    build_series(i, s)
for w in WORKS:
    build_work(w)
build_pairings()
build_about()
pages = build_extras()
print(f"built {len(pages)} pages, {len(WORKS)} works, preview={PREVIEW}")
