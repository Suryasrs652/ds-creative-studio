"""DS Creative Studio — static site + SEO generator.

Edit data/site.json, then run:   python tools/build.py
Outputs: index.html, services/<slug>/, work/<slug>/, 404.html, sitemap.xml (pages + images + videos),
robots.txt, llms.txt, site.webmanifest, assets/films/*.jpg (SEO file names), OG image and icons.
"""
import json, os, shutil, html, datetime
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
B, SERVICES, FILMS = D["business"], D["services"], D["films"]
URL = B["url"].rstrip("/")
SVC = {s["id"]: s for s in SERVICES}
TODAY = datetime.date.today().isoformat()
V = "9"  # asset cache-buster
e = lambda s: html.escape(str(s), quote=True)


def iso_dur(sec):
    m, s = divmod(int(sec), 60)
    return f"PT{m}M{s}S" if m else f"PT{s}S"


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, indent=1).replace("</", "<\\/") + "</script>"


def film_img(f): return f"assets/films/{f['slug']}.jpg"
def film_url(f): return f"work/{f['slug']}/"
def svc_url(s): return f"services/{s['slug']}/"
def yt(f): return f"https://youtube.com/shorts/{f['id']}" if f["v"] else f"https://youtu.be/{f['id']}"


# ---------- assets ----------
def build_assets():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    out = ROOT / "assets/films"; out.mkdir(parents=True, exist_ok=True)
    for f in FILMS:
        shutil.copyfile(ROOT / f"assets/thumbs/{f['id']}.jpg", out / f"{f['slug']}.jpg")
    mark = Image.open(ROOT / "assets/logo-mark-white.png").convert("RGBA")
    # icons: white mark on black
    for name, size in [("favicon-32.png", 32), ("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)]:
        c = Image.new("RGBA", (size, size), (8, 8, 8, 255)); m = mark.copy(); m.thumbnail((int(size * .66), int(size * .66)), Image.LANCZOS)
        c.alpha_composite(m, ((size - m.width) // 2, (size - m.height) // 2)); c.convert("RGB").save(ROOT / "assets" / name)
    # Open Graph image 1200x630
    W, H = 1200, 630
    og = Image.new("RGB", (W, H), (8, 8, 8)); d = ImageDraw.Draw(og)
    glow = Image.new("RGB", (W, H), (8, 8, 8)); ImageDraw.Draw(glow).ellipse((720, 60, 1260, 600), fill=(120, 30, 20))
    og = Image.blend(og, glow.filter(ImageFilter.GaussianBlur(120)), 1.0); d = ImageDraw.Draw(og)
    picks = ["sandhiya-suhaas-wedding-invitation", "little-superhero-3rd-birthday-video", "zudio-womens-fashion-concept-ad", "air-jordan-1-sneaker-commercial"]
    boxes = [(700, 60, 1140, 308), (760, 330, 1160, 555), (590, 250, 740, 520)]
    for p, (x0, y0, x1, y1) in zip(picks, boxes):
        im = Image.open(out / f"{p}.jpg").convert("RGB"); w, h = x1 - x0, y1 - y0
        r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
        d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), fill=(255, 73, 54)); og.paste(im, (x0, y0))
    m = mark.copy(); m.thumbnail((86, 92), Image.LANCZOS); og.paste(m, (70, 64), m)
    F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}", s) if os.path.exists(f"C:/Windows/Fonts/{n}") else ImageFont.load_default()
    d.text((176, 92), "CREATIVE  STUDIO", font=F("arialbd.ttf", 26), fill=(246, 242, 232))
    d.text((70, 210), "DESIGN", font=F("ariblk.ttf", 92), fill=(246, 242, 232))
    d.text((70, 312), "WITH", font=F("ariblk.ttf", 92), fill=(246, 242, 232))
    d.text((70, 414), "PURPOSE.", font=F("ariblk.ttf", 92), fill=(255, 73, 54))
    d.text((72, 548), "Product ads · Birthday · Wedding · Lyric · Tribute videos", font=F("arialbd.ttf", 22), fill=(180, 176, 168))
    og.save(ROOT / "assets/og-image.jpg", quality=88)


# ---------- shared page parts ----------
def head(p, title, desc, path, image="assets/og-image.jpg", og_type="website", extra=""):
    canon = f"{URL}/{path}"
    img = f"{URL}/{image}"
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="Website for DS Creative Studio, a video studio making product showcase films, birthday, wedding, musical and tribute videos. Visitors explore a 3D hero with an orbiting ring of film thumbnails, browse service pages and a filterable portfolio, read FAQs and send an enquiry. Black, ivory and vermilion brand look, like a cinematic agency portfolio.">
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en-IN" href="{canon}">
<link rel="alternate" hreflang="x-default" href="{canon}">
<meta name="author" content="{e(B['name'])}">
<meta name="theme-color" content="#080808">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(B['name'])}">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{img}">
{extra}<link rel="icon" type="image/png" sizes="32x32" href="{p}assets/favicon-32.png">
<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">
<link rel="manifest" href="{p}site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=Manrope:wght@400;500;600;700&family=JetBrains+Mono:wght@500&family=Caveat:wght@600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}css/style.css?v={V}">
"""


ARROW = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
PLAY = '<svg viewBox="0 0 24 24"><path d="M7 4v16l13-8z"/></svg>'


def roll(label):
    """Text that rolls up to a copy of itself on hover."""
    return f'<span class="bt"><span data-t="{e(label)}">{e(label)}</span></span>'


def btn(label, href, cls="", attrs="", tag="a"):
    """Animated pill button: ink fill from pointer, rolling label, shooting arrow, magnetic (JS)."""
    h = f' href="{href}"' if tag == "a" else ""
    return f'<{tag} class="btn {cls}"{h} {attrs}>{roll(label)}<i class="ba" aria-hidden="true">{ARROW}</i></{tag}>'


def vf(tl="REC", tr=("4K", "24 FPS", "ISO 800"), bl="DS-CAM A"):
    return (f'<div class="vf" aria-hidden="true"><span class="thirds"></span><i class="c c1"></i><i class="c c2"></i><i class="c c3"></i><i class="c c4"></i>'
            f'<span class="tl"><i></i>{tl} <b class="tcode">00:00:00:00</b></span><span class="tr">{"".join(f"<span>{x}</span>" for x in tr)}</span>'
            f'<span class="bl">{bl}</span><span class="br">86% <span class="bat"></span></span></div>')


def nav(p, home=False):
    h = "" if home else f"{p}index.html"
    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="shutter" aria-hidden="true"><i></i><i></i></div>
<div class="cursor" aria-hidden="true"><span class="c-dot"></span><span class="c-ring"></span></div>
<header class="nav" id="nav">
  <a href="{h}#top" class="brand" aria-label="{e(B['name'])} home">
    <img src="{p}assets/logo-mark-white.png" alt="{e(B['name'])} logo" width="30" height="32">
    <span>DS Studio</span>
  </a>
  <span class="rec" aria-hidden="true"><i></i>REC <b class="tcode">00:00:00</b></span>
  <nav class="links" id="links" aria-label="Main">
    <a href="{h}#work">{roll('Work')}</a>
    <a href="{h}#services">{roll('Services')}</a>
    <a href="{h}#faq">{roll('FAQ')}</a>
    <a href="{h}#contact">{roll('Contact')}</a>
  </nav>
  {btn('Book a video', f'{h}#contact', 'sm nav-cta')}
  <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false"><span></span><span></span></button>
</header>
"""


def footer(p):
    h = f"{p}index.html"
    addr = B["address"]
    addr_txt = ", ".join(x for x in [addr.get("streetAddress"), addr.get("addressLocality"), addr.get("addressRegion"), addr.get("postalCode")] if x)
    svc_links = "".join(f'<a href="{p}{svc_url(s)}">{e(s["title"].split(" —")[0])}</a>' for s in SERVICES)
    return f"""<footer class="foot">
  <div class="wrap foot-in">
    <div>
      <div class="foot-brand">
        <img src="{p}assets/logo-mark-white.png" alt="{e(B['name'])} logo" width="46" height="49" loading="lazy">
        <div><b>{e(B['name'])}</b><span>{e(B['tagline'])}</span></div>
      </div>
    </div>
    <div><h4>Services</h4><nav class="foot-links" aria-label="Services">{svc_links}</nav></div>
    <div><h4>Contact</h4>
    <address>
      <a href="tel:{B['phone']}">{e(B['phoneDisplay'])}</a>
      <a href="mailto:{B['email']}">{e(B['email'])}</a>
      <a href="https://wa.me/{B['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a>
      <a href="{B['sameAs'][0]}" target="_blank" rel="noopener">YouTube ↗</a>
      {f'<span>{e(addr_txt)}</span>' if addr_txt else ''}
    </address></div>
  </div>
  <p class="giant" aria-hidden="true">DS STUDIO</p>
  <div class="foot-base"><span>© {datetime.date.today().year} {e(B['name'])} · That's a wrap.</span><span><a href="{h}#faq">FAQ</a> · <a href="{p}llms.txt">llms.txt</a> · <a href="{p}sitemap.xml">Sitemap</a></span></div>
</footer>
"""


MODAL = """<div class="modal" id="modal" role="dialog" aria-modal="true" aria-labelledby="mTitle" hidden>
  <div class="m-back" data-close></div>
  <div class="m-box">
    <button class="m-x" data-close aria-label="Close video">×</button>
    <div class="m-frame" id="mFrame"></div>
    <div class="m-meta">
      <div><small id="mCat"></small><h2 id="mTitle"></h2></div>
      <div class="m-acts"><a id="mPage" class="btn sm ghost">""" + roll("Details") + '<i class="ba" aria-hidden="true">' + ARROW + """</i></a><a id="mLink" class="btn sm" target="_blank" rel="noopener">""" + roll("YouTube") + '<i class="ba" aria-hidden="true">' + ARROW + """</i></a></div>
    </div>
  </div>
</div>
"""


def scripts(p, scene=False):
    s = f'<script src="{p}js/ui.js?v={V}" defer></script>\n'
    if scene:
        s += """<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
} }
</script>
""" + f'<script type="module" src="{p}js/scene.js?v={V}"></script>\n'
    return s


def film_card(f, p, i=0, heading="h3"):
    s = SVC[f["s"]]
    dur = f"{f['dur'] // 60:02d}:{f['dur'] % 60:02d}" if f["dur"] else "--:--"
    return f"""<a class="film{' v' if f['v'] else ''}" href="{p}{film_url(f)}" data-id="{f['id']}" data-s="{f['s']}" data-v="{f['v']}" data-cat="{e(s['name'])}" data-yt="{yt(f)}" data-cursor="Play">
    <img src="{p}{film_img(f)}" alt="{e(f['alt'])}" width="{540 if f['v'] else 960}" height="{960 if f['v'] else 540}" loading="lazy" decoding="async" draggable="false">
    <span class="tag"><span><b>▶</b> {dur}</span><span>{'9:16' if f['v'] else '16:9'}</span></span>
    <span class="play" aria-hidden="true">{PLAY}</span>
    <span class="meta"><small>{e(s['short'])}</small><{heading} class="ft">{e(f['t'])}</{heading}></span>
  </a>"""


def strip(films, p, grid_id=""):
    """35mm film-strip scroller with sprocket holes, drag, prev/next and a timeline scrubber."""
    gid = f' id="{grid_id}"' if grid_id else ""
    return f"""<div class="reelbox"><div class="strip"{gid} tabindex="0" aria-label="Films — scroll sideways" data-cursor="Drag">{''.join(film_card(f, p, i) for i, f in enumerate(films))}</div></div>
    <div class="strip-ui">
      <button class="rbtn prev" aria-label="Previous films"><svg viewBox="0 0 24 24"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></button>
      <button class="rbtn next" aria-label="Next films">{ARROW}</button>
      <div class="scrub" aria-hidden="true"><span class="fill"></span><span class="head"></span></div>
      <span class="count" aria-live="polite">{len(films):02d} films</span>
    </div>"""


def faq_list(faqs):
    return "".join(f'<details class="qa reveal"><summary><h3>{e(q["q"])}</h3></summary><p>{e(q["a"])}</p></details>' for q in faqs)


ICONS = {
    "product": '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/>',
    "wedding": '<circle cx="9" cy="14" r="5"/><circle cx="15" cy="14" r="5"/><path d="m10 4 2 3 2-3"/>',
    "kids": '<path d="M12 3v3"/><path d="M8 10h8l1 11H7z"/><path d="M12 6c-1.5 0-2 1-2 2s1 2 2 2 2-1 2-2-.5-2-2-2z"/>',
    "women": '<path d="M12 21s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z"/>',
    "men": '<path d="M3 17 5 7l4 4 3-6 3 6 4-4 2 10z"/><path d="M3 20h18"/>',
    "musical": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "tribute": '<path d="M12 3c2 3 4 4.5 4 8a4 4 0 0 1-8 0c0-3.5 2-5 4-8z"/><path d="M8 21h8M12 15v6"/>',
}


# ---------- structured data ----------
def org():
    a = {k: v for k, v in B["address"].items() if v}
    o = {
        "@type": ["ProfessionalService", "Organization"], "@id": f"{URL}/#business",
        "name": B["name"], "alternateName": B["alternateName"], "url": f"{URL}/", "slogan": B["tagline"],
        "description": B["description"], "logo": f"{URL}/assets/icon-512.png", "image": f"{URL}/assets/og-image.jpg",
        "telephone": B["phone"], "email": B["email"], "knowsLanguage": B["languages"],
        "areaServed": [{"@type": "Country", "name": "India"}, "Worldwide"],
        "address": {"@type": "PostalAddress", **a}, "sameAs": B["sameAs"], "knowsAbout": B["keywords"],
        "contactPoint": [{"@type": "ContactPoint", "telephone": B["phone"], "email": B["email"], "contactType": "customer service",
                          "availableLanguage": B["languages"], "areaServed": "IN"}],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Video services", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{URL}/{svc_url(s)}#service", "name": s["title"], "url": f"{URL}/{svc_url(s)}"}} for s in SERVICES]},
    }
    if B["geo"].get("latitude"): o["geo"] = {"@type": "GeoCoordinates", **B["geo"]}
    if B.get("openingHours"): o["openingHours"] = B["openingHours"]
    if B.get("priceRange"): o["priceRange"] = B["priceRange"]
    return o


def website():
    return {"@type": "WebSite", "@id": f"{URL}/#website", "url": f"{URL}/", "name": B["name"], "inLanguage": "en-IN", "publisher": {"@id": f"{URL}/#business"}}


def faq_ld(faqs, page):
    return {"@type": "FAQPage", "@id": f"{page}#faq", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faqs]}


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def video_ld(f):
    v = {"@type": "VideoObject", "@id": f"{URL}/{film_url(f)}#video", "name": f["t"], "description": f["d"],
         "thumbnailUrl": [f"{URL}/{film_img(f)}", f"https://i.ytimg.com/vi/{f['id']}/hqdefault.jpg"],
         "uploadDate": f["up"], "embedUrl": f"https://www.youtube.com/embed/{f['id']}", "url": f"{URL}/{film_url(f)}",
         "inLanguage": {"musical": "ta", "tribute": "hi"}.get(f["s"], "en"), "isFamilyFriendly": True,
         "publisher": {"@id": f"{URL}/#business"}, "creator": {"@id": f"{URL}/#business"},
         "genre": SVC[f["s"]]["name"], "keywords": SVC[f["s"]]["title"]}
    if f["dur"]: v["duration"] = iso_dur(f["dur"])
    return v


# ---------- pages ----------
def page(path, body_html, p, title, desc, graph, scene=False, home=False, **kw):
    out = head(p, title, desc, path, **kw) + ld({"@context": "https://schema.org", "@graph": graph}) + "\n</head>\n<body>\n"
    out += nav(p, home) + body_html + footer(p) + MODAL + scripts(p, scene) + "</body>\n</html>\n"
    dest = ROOT / (path or "index.html") if path.endswith(".html") or not path else ROOT / path / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(out, encoding="utf-8")


def contact_cards(p):
    t = lambda href, ic, k, v, ext="": f'<a class="ticket reveal" href="{href}"{ext}><span class="stub"><svg viewBox="0 0 24 24">{ic}</svg></span><span class="tx"><small>{k}</small><b>{v}</b></span><span class="tgo" aria-hidden="true">{ARROW}</span></a>'
    return '<div class="tickets">' + "".join([
        t(f"tel:{B['phone']}", '<path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/>', "Call the studio", e(B['phoneDisplay'])),
        t(f"https://wa.me/{B['whatsapp']}", '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .1-3.3-.8-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.7-.1l2 1c.3.1.5.2.5.3.1.2.1.7-.1 1.3z"/>', "WhatsApp", "Chat with DS", ' target="_blank" rel="noopener"'),
        t(f"mailto:{B['email']}", '<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zm0 2v.5l8 5 8-5V6zm16 2.8-8 5-8-5V18h16z"/>', "Email", e(B['email'])),
    ]) + "</div>"


def cta_band(p, line="Want a video like this?"):
    return f"""<section class="cta-band band-verm"><div class="wrap cta-in">
  <h2 class="h2">{e(line)}</h2>
  <div class="btn-row">{btn('WhatsApp us', f"https://wa.me/{B['whatsapp']}", 'dark', 'target="_blank" rel="noopener"')}{btn('Call ' + B['phoneDisplay'], f"tel:{B['phone']}", 'ink')}</div>
</div></section>
"""


def build_home():
    p = ""
    svc_rows = "".join(f"""<a class="srow reveal" href="{svc_url(s)}" data-img="{film_img(next(f for f in FILMS if f['s'] == s['id']))}" data-cursor="Open">
      <span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[s['id']]}</svg></span>
      <span class="thumb" aria-hidden="true"><img src="{film_img(next(f for f in FILMS if f['s'] == s['id']))}" alt="" loading="lazy"></span>
      <h3>{e(s['name'])}</h3><p>{e(s['desc'])}</p>
      <span class="go">{sum(f['s'] == s['id'] for f in FILMS)} film{'s' if sum(f['s'] == s['id'] for f in FILMS) > 1 else ''}<i aria-hidden="true">{ARROW}</i></span></a>""" for s in SERVICES)
    chips = [("all", "All work", len(FILMS))] + [(s["id"], s["short"], sum(f["s"] == s["id"] for f in FILMS)) for s in SERVICES]
    chip_html = "".join(f'<button class="chip" role="tab" data-f="{c}" aria-selected="{str(c == "all").lower()}">{e(n)}<sup>{k}</sup></button>' for c, n, k in chips)
    n = len(D["steps"])
    steps = "".join(f'<li class="clip reveal" data-n="V1 · clip {i + 1} of {n}"><h3>{e(s["t"])}</h3><p>{e(s["d"])}</p></li>' for i, s in enumerate(D["steps"]))
    ruler = "".join(f"<span>00:{i * 15:02d}:00</span>" for i in range(5))
    opts = "".join(f"<option>{e(s['name'])}</option>" for s in SERVICES) + "<option>Something else</option>"
    on = ' class="on"'
    reel = "".join(f'<img src="{film_img(f)}" alt=""{on if i == 0 else ""}>' for i, f in enumerate([FILMS[x] for x in (5, 0, 8, 11, 9, 2, 13)]))
    body = f"""<div id="loader" aria-hidden="true">
  <div class="leader"><span class="ld-sweep"></span><b id="ldNum">3</b></div>
  <p class="ld-pct">LOADING REEL · <span id="ldPct">0</span>%</p>
</div>
<main id="main">
<section class="hero" id="top">
  <canvas id="scene" aria-hidden="true"></canvas>
  <div class="hero-glow" aria-hidden="true"></div>
  {vf()}
  <div class="hero-in">
    <h1 class="hero-title">
      <span class="kicker">DS Creative Studio — video editing &amp; production</span>
      <span class="line"><span>Design</span></span>
      <span class="line"><span><span class="out">with</span> <span class="reel" aria-hidden="true">{reel}</span></span></span>
      <span class="line"><span class="acc">purpose.</span></span>
    </h1>
    <p class="hero-sub reveal">Cinematic product ads, birthday, wedding, lyric and tribute videos — made for bold brands and every moment worth remembering.</p>
    <div class="btn-row reveal">{btn('Explore work', '#work')}{btn('Book a video', '#contact', 'ghost')}</div>
  </div>
  <a class="spin" href="#contact" aria-label="Book a video" data-cursor="Book">
    <svg class="ring" viewBox="0 0 132 132" aria-hidden="true"><defs><path id="sp" d="M66,66 m-52,0 a52,52 0 1,1 104,0 a52,52 0 1,1 -104,0"/></defs><text><textPath href="#sp">Book a video · Book a video · Book a video ·</textPath></text></svg>
    <span class="core">{PLAY}</span>
  </a>
</section>

<div class="marquee" aria-hidden="true"><div class="mq-track" id="mq"></div></div>

<section class="studio band-ivory" id="studio" aria-labelledby="studio-h">
  <div class="wrap">
    <p class="label reveal">The studio</p>
    <h2 class="statement" id="studio-h">A creative studio for <strong>bold brands</strong>, meaningful stories and moments you'll want to <strong>replay forever</strong>.</h2>
    <div class="studio-row">
      <p class="reveal"><strong>{e(B['name'])}</strong> is a video editing and production studio. From a 10-second sneaker commercial to a wedding invitation your family will replay for years, every film is scripted, cut and colour graded with the same care. We blend cinematic editing, motion design and AI-generated visuals, and work in English, Tamil and Hindi.</p>
      <div class="tcs reveal">
        <div class="tc"><b data-count="{len(FILMS)}">{len(FILMS)}</b><span>Featured films</span></div>
        <div class="tc"><b data-count="{len(SERVICES)}">{len(SERVICES)}</b><span>Video services</span></div>
        <div class="tc"><b>9:16</b><span>Shorts &amp; 16:9 full-length</span></div>
      </div>
    </div>
  </div>
</section>

<section class="services" id="services" aria-labelledby="svc-h">
  <div class="wrap">
    <div class="sec-head row"><div><p class="label reveal">Services</p><h2 class="h2 reveal" id="svc-h">Seven ways we make<br>your moment move.</h2></div>
      <p class="muted reveal" style="max-width:34ch;margin:0">Seven specialities, one studio. Each service has its own page with examples, inclusions and answers.</p></div>
    <div class="srows">{svc_rows}</div>
  </div>
  <div class="sfloat" aria-hidden="true"><img alt=""></div>
</section>

<section class="work" id="work" aria-labelledby="work-h">
  <div class="wrap">
    <div class="sec-head row">
      <div><p class="label reveal">Selected work</p><h2 class="h2 reveal" id="work-h">Films we've made.</h2></div>
      <a class="yt-link reveal" href="{B['sameAs'][0]}" target="_blank" rel="noopener">Full channel on YouTube ↗</a>
    </div>
    <div class="filters scroll" id="filters" role="tablist" aria-label="Filter films by service">{chip_html}</div>
    {strip(FILMS, p, 'workGrid')}
  </div>
</section>

<section class="process band-ivory" id="process" aria-labelledby="proc-h">
  <div class="wrap">
    <div class="sec-head"><p class="label reveal">How it works</p><h2 class="h2 reveal" id="proc-h">From your idea<br>to the final cut.</h2></div>
    <div class="tline"><div class="ruler" aria-hidden="true">{ruler}</div><ol class="clips">{steps}</ol><span class="phead" aria-hidden="true"><b class="ptc">00:00:00</b></span></div>
  </div>
</section>

<section class="attrs" aria-label="Brand attributes">
  <div class="attr-row" id="attrRow" aria-hidden="true"><span>Creative</span><i></i><span>Modern</span><i></i><span>Bold</span><i></i><span class="acc">Purposeful</span><i></i><span>Creative</span><i></i><span>Modern</span></div>
</section>

<section class="faq" id="faq" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><p class="label reveal">FAQ</p><h2 class="h2 reveal" id="faq-h">Questions people ask before booking.</h2>
      <p class="muted reveal">Can't see yours? Ask on WhatsApp at {e(B['phoneDisplay'])}.</p></div>
    <div class="qas">{faq_list(D['faqs'])}</div>
  </div>
</section>

<section class="contact" id="contact" aria-labelledby="contact-h">
  <div class="wrap contact-grid">
    <div class="contact-l">
      <p class="label reveal">Contact</p>
      <h2 class="h2 big reveal" id="contact-h">Let's make your<br><span class="acc">moment</span> move.</h2>
      <p class="reveal muted">Tell us the occasion and the date — we'll reply with ideas, timeline and pricing.</p>
      {contact_cards(p)}
    </div>
    <form class="slate reveal" id="form" novalidate>
      <div class="clapper" aria-hidden="true"><span class="clap top"></span><span class="clap bot"></span></div>
      <div class="slate-body">
        <div class="sl-head"><h3>Request a video</h3><span>Prod. DS Creative Studio</span></div>
        <div class="sl-grid">
          <label class="cell"><span class="k">Scene · video type</span><select id="fType" name="type">{opts}</select></label>
          <label class="cell"><span class="k">Shoot date · event date</span><input id="fDate" name="date" type="date"></label>
          <label class="cell"><span class="k">Director · your name</span><input id="fName" name="name" autocomplete="name" required placeholder="Your name"></label>
          <label class="cell"><span class="k">Roll · phone</span><input id="fPhone" name="phone" type="tel" autocomplete="tel" placeholder="+91"></label>
        </div>
        <label class="cell wide"><span class="k">Notes · tell us about it</span><textarea id="fMsg" name="message" rows="3" placeholder="Names, theme, songs you love, photos you have…"></textarea></label>
        <div class="f-actions">{btn('Send on WhatsApp', '', '', 'type="submit" data-via="wa"', 'button')}{btn('Send by email', '', 'ghost', 'type="submit" data-via="mail"', 'button')}</div>
        <p class="f-note" id="fNote" role="status"></p>
      </div>
    </form>
  </div>
</section>
</main>
"""
    graph = [org(), website(),
             {"@type": "WebPage", "@id": f"{URL}/#webpage", "url": f"{URL}/", "name": f"{B['name']} — {B['tagline']}", "isPartOf": {"@id": f"{URL}/#website"},
              "about": {"@id": f"{URL}/#business"}, "primaryImageOfPage": f"{URL}/assets/og-image.jpg", "inLanguage": "en-IN", "dateModified": TODAY},
             {"@type": "ItemList", "name": "Portfolio films", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{URL}/{film_url(f)}", "name": f["t"]} for i, f in enumerate(FILMS)]},
             faq_ld(D["faqs"], f"{URL}/")]
    page("", body, p, "Birthday, Wedding & Product Videos | DS Creative Studio",
         "Cinematic Amazon product videos, birthday videos, wedding invitations, Tamil lyric videos and tribute videos by DS Creative Studio. Call +91 63834 50233.",
         graph, scene=True, home=True)
    # keep the hot-restore snippet for the form (Claude artifact viewer)
    idx = ROOT / "index.html"
    idx.write_text(idx.read_text(encoding="utf-8").replace("</body>", HOT + "\n</body>"), encoding="utf-8")


HOT = (ROOT / "tools/hot.html").read_text(encoding="utf-8").strip() if (ROOT / "tools/hot.html").exists() else ""


def build_service(s):
    p = "../../"
    films = [f for f in FILMS if f["s"] == s["id"]]
    path = svc_url(s)
    others = "".join(f'<a class="chip" href="{p}{svc_url(o)}">{e(o["name"])}</a>' for o in SERVICES if o is not s)
    body = f"""<main id="main">
<section class="page-hero">
  {vf('SCENE', ('16:9', '9:16'), e(s['short']).upper())}
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><a href="{p}index.html#services">Services</a><span>/</span><span aria-current="page">{e(s['name'])}</span></nav>
    <h1 class="h1">{e(s['title'])}</h1>
    <p class="lead">{e(s['desc'])}</p>
    <div class="btn-row">{btn('Get a quote on WhatsApp', "https://wa.me/" + B['whatsapp'] + "?text=" + quote('Hi DS Creative Studio, I would like a ' + s['name'] + ' video.'), '', 'target="_blank" rel="noopener"')}{btn('See examples', '#films', 'ghost')}</div>
  </div>
</section>
<section class="band-ivory sec-pad">
  <div class="wrap prose-grid">
    <div class="prose">{''.join(f'<p class="reveal">{e(x)}</p>' for x in s['intro'])}</div>
    <div><h2 class="h3">What's included</h2><ul class="incl">{''.join(f'<li>{e(x)}</li>' for x in s['includes'])}</ul></div>
  </div>
</section>
<section class="work sec-pad work-small" id="films" aria-labelledby="films-h">
  <div class="wrap">
    <p class="label">On the reel</p>
    <h2 class="h2" id="films-h">{e(s['name'])} video examples</h2>
    {strip(films, p)}
  </div>
</section>
<section class="faq sec-pad" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><p class="label">FAQ</p><h2 class="h2" id="faq-h">{e(s['name'])} video questions</h2></div>
    <div class="qas">{faq_list(s['faqs'])}</div>
  </div>
</section>
<section class="sec-pad more-svc"><div class="wrap"><h2 class="h3">More video services</h2><div class="filters wrap-chips">{others}</div></div></section>
{cta_band(p, 'Ready for your ' + s['name'].lower() + ' video?')}
</main>
"""
    page_url = f"{URL}/{path}"
    graph = [org(), website(),
             {"@type": "Service", "@id": f"{page_url}#service", "name": s["title"], "serviceType": s["name"] + " video", "description": " ".join(s["intro"]),
              "provider": {"@id": f"{URL}/#business"}, "areaServed": [{"@type": "Country", "name": "India"}, "Worldwide"], "url": page_url,
              "subjectOf": [{"@id": f"{URL}/{film_url(f)}#video"} for f in films]},
             {"@type": "WebPage", "@id": f"{page_url}#webpage", "url": page_url, "name": s["metaTitle"], "isPartOf": {"@id": f"{URL}/#website"}, "inLanguage": "en-IN", "dateModified": TODAY},
             crumbs_ld([("Home", f"{URL}/"), ("Services", f"{URL}/#services"), (s["name"], page_url)]),
             faq_ld(s["faqs"], page_url)] + [video_ld(f) for f in films]
    page(path, body, p, s["metaTitle"], s["metaDesc"], graph, image=film_img(films[0]))


def build_film(f, i):
    p = "../../"
    s = SVC[f["s"]]
    path = film_url(f)
    related = [x for x in FILMS if x["s"] == f["s"] and x is not f] + [x for x in FILMS if x["s"] != f["s"]]
    related = related[:6]
    when = datetime.date.fromisoformat(f["up"][:10]).strftime("%d %B %Y")
    body = f"""<main id="main">
<section class="page-hero watch">
  {vf('PLAY', ('9:16' if f['v'] else '16:9', 'HD'), e(s['short']).upper())}
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><a href="{p}{svc_url(s)}">{e(s['name'])}</a><span>/</span><span aria-current="page">{e(f['t'])}</span></nav>
    <div class="watch-grid{' v' if f['v'] else ''}">
      <div class="player{' v' if f['v'] else ''}">
        <iframe src="https://www.youtube-nocookie.com/embed/{f['id']}?rel=0&amp;modestbranding=1&amp;playsinline=1" title="{e(f['t'])}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
        <a class="player-poster" href="{yt(f)}" target="_blank" rel="noopener" hidden><img src="{p}{film_img(f)}" alt="{e(f['alt'])}"><span class="play"><svg viewBox="0 0 24 24"><path d="M7 4v16l13-8z"/></svg></span></a>
      </div>
      <div class="watch-info">
        <p class="label">{e(s['name'])}</p>
        <h1 class="h1 sm">{e(f['t'])}</h1>
        <p class="lead">{e(f['d'])}</p>
        <dl class="facts">
          <div><dt>Service</dt><dd><a href="{p}{svc_url(s)}">{e(s['title'].split(' —')[0])}</a></dd></div>
          <div><dt>Format</dt><dd>{'Vertical 9:16 (YouTube Short)' if f['v'] else 'Widescreen 16:9'}</dd></div>
          {f'<div><dt>Length</dt><dd>{f["dur"] // 60}:{f["dur"] % 60:02d}</dd></div>' if f['dur'] else ''}
          <div><dt>Published</dt><dd><time datetime="{f['up'][:10]}">{when}</time></dd></div>
          <div><dt>Made by</dt><dd>{e(B['name'])}</dd></div>
        </dl>
        <div class="btn-row">{btn('Order a video like this', "https://wa.me/" + B['whatsapp'], '', 'target="_blank" rel="noopener"')}{btn('Watch on YouTube', yt(f), 'ghost', 'target="_blank" rel="noopener"')}</div>
      </div>
    </div>
  </div>
</section>
<section class="work sec-pad work-small" aria-labelledby="rel-h"><div class="wrap">
  <p class="label">Up next</p>
  <h2 class="h2" id="rel-h">More films</h2>
  {strip(related, p)}
</div></section>
{cta_band(p)}
</main>
"""
    page_url = f"{URL}/{path}"
    graph = [org(), website(),
             {"@type": "WebPage", "@id": f"{page_url}#webpage", "url": page_url, "name": f["t"], "isPartOf": {"@id": f"{URL}/#website"},
              "primaryImageOfPage": f"{URL}/{film_img(f)}", "mainEntity": {"@id": f"{page_url}#video"}, "inLanguage": "en-IN"},
             crumbs_ld([("Home", f"{URL}/"), (s["name"], f"{URL}/{svc_url(s)}"), (f["t"], page_url)]),
             video_ld(f)]
    extra = (f'<meta property="og:video" content="https://www.youtube.com/embed/{f["id"]}">\n'
             f'<meta property="og:video:type" content="text/html">\n')
    page(path, body, p, f"{f['t']} | {B['name']}" if len(f['t']) < 44 else f['t'], f["d"][:155], graph, image=film_img(f), og_type="video.other", extra=extra)


def build_404():
    body = f"""<main id="main"><section class="page-hero center">{vf('NO SIGNAL', ('404',), 'DS-CAM A')}<div class="wrap">
<p class="label">404</p><h1 class="h1">This frame is missing.</h1>
<p class="lead">The page you're looking for isn't here. Try the portfolio or get in touch.</p>
<div class="btn-row">{btn('See our work', URL + '/#work')}{btn('Contact', URL + '/#contact', 'ghost')}</div>
</div></section></main>
"""
    r = URL + "/"
    out = head(r, f"Page not found | {B['name']}", "Page not found.", "404.html").replace('content="index, follow', 'content="noindex, follow')
    out += "</head>\n<body>\n" + nav(r) + body + footer(r) + scripts(r) + "</body>\n</html>\n"
    (ROOT / "404.html").write_text(out, encoding="utf-8")


# ---------- crawl files ----------
def build_sitemap():
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
    img = lambda u, t: f"<image:image><image:loc>{URL}/{u}</image:loc><image:title>{e(t)}</image:title></image:image>"
    x.append(f"<url><loc>{URL}/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority>"
             + img("assets/og-image.jpg", B["name"]) + "".join(img(film_img(f), f["alt"]) for f in FILMS) + "</url>")
    for s in SERVICES:
        x.append(f"<url><loc>{URL}/{svc_url(s)}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority>"
                 + "".join(img(film_img(f), f["alt"]) for f in FILMS if f["s"] == s["id"]) + "</url>")
    for f in FILMS:
        dur = f"<video:duration>{f['dur']}</video:duration>" if f["dur"] else ""
        pub = f["up"] if "T" in f["up"] else f["up"] + "T00:00:00+05:30"
        x.append(f"<url><loc>{URL}/{film_url(f)}</loc><lastmod>{TODAY}</lastmod><priority>0.7</priority>"
                 f"<video:video><video:thumbnail_loc>{URL}/{film_img(f)}</video:thumbnail_loc><video:title>{e(f['t'])}</video:title>"
                 f"<video:description>{e(f['d'])}</video:description><video:player_loc>https://www.youtube.com/embed/{f['id']}</video:player_loc>"
                 f"{dur}<video:publication_date>{pub}</video:publication_date><video:family_friendly>yes</video:family_friendly>"
                 f"<video:uploader info=\"{URL}/\">{e(B['name'])}</video:uploader></video:video></url>")
    x.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(x) + "\n", encoding="utf-8")


def build_robots():
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot-Extended", "Bingbot"]
    txt = "User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /data/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {URL}/sitemap.xml\n"
    (ROOT / "robots.txt").write_text(txt, encoding="utf-8")


def build_llms():
    L = [f"# {B['name']}", "", f"> {B['description']}", "",
         "## Key facts",
         f"- Name: {B['name']} (also known as {', '.join(B['alternateName'])})",
         f"- What it does: video editing and production — {', '.join(s['name'] for s in SERVICES)} videos",
         f"- Languages: {', '.join(B['languages'])}",
         f"- Formats: vertical 9:16 (Reels, Shorts, WhatsApp) and 16:9 widescreen",
         f"- Serves: {', '.join(B['areaServed'])}",
         f"- Phone / WhatsApp: {B['phoneDisplay']}",
         f"- Email: {B['email']}",
         f"- YouTube: {B['sameAs'][0]}",
         f"- How to order: message the occasion, date and photos on WhatsApp or email; the studio replies with an idea, timeline and quote.",
         "", "## Services"]
    L += [f"- [{s['title']}]({URL}/{svc_url(s)}): {s['desc']}" for s in SERVICES]
    L += ["", "## Portfolio"]
    L += [f"- [{f['t']}]({URL}/{film_url(f)}): {f['d']}" for f in FILMS]
    L += ["", "## FAQ"] + [f"- **{q['q']}** {q['a']}" for q in D["faqs"]]
    (ROOT / "llms.txt").write_text("\n".join(L) + "\n", encoding="utf-8")


def build_manifest():
    m = {"name": B["name"], "short_name": "DS Studio", "description": B["description"][:200], "start_url": "./", "display": "standalone",
         "background_color": "#080808", "theme_color": "#080808",
         "icons": [{"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    (ROOT / "site.webmanifest").write_text(json.dumps(m, indent=1), encoding="utf-8")


if __name__ == "__main__":
    build_assets(); build_home()
    for s in SERVICES: build_service(s)
    for i, f in enumerate(FILMS): build_film(f, i)
    build_404(); build_sitemap(); build_robots(); build_llms(); build_manifest()
    print(f"Built home, {len(SERVICES)} service pages, {len(FILMS)} film pages, sitemap, robots, llms.txt for {URL}")
