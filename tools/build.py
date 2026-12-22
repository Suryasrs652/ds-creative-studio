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
GUIDES = json.loads((ROOT / "data/guides.json").read_text(encoding="utf-8"))
LOCS = json.loads((ROOT / "data/locations.json").read_text(encoding="utf-8"))
URL = B["url"].rstrip("/")
SVC = {s["id"]: s for s in SERVICES}
TODAY = datetime.date.today().isoformat()
V = "16"  # asset cache-buster
e = lambda s: html.escape(str(s), quote=True)


def iso_dur(sec):
    m, s = divmod(int(sec), 60)
    return f"PT{m}M{s}S" if m else f"PT{s}S"


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, indent=1).replace("</", "<\\/") + "</script>"


def film_img(f): return f"assets/films/{f['slug']}.jpg"
def film_url(f): return f"work/{f['slug']}/"
def svc_url(s): return f"services/{s['slug']}/"
def guide_url(g): return f"guides/{g['slug']}/"
def loc_url(l): return f"video-editing-{l['slug']}/"
AG = D.get("agency")
def ag_url(): return f"{AG['slug']}/"
def svid(s): return s["name"] if s["name"].endswith(("Films", "Videos")) else s["name"] + " Videos"
def vone(s): return s.get("vone", s["name"].lower() + " video")
def addr_line(): a = B["address"]; return ", ".join(x for x in [a.get("streetAddress"), a.get("addressLocality"), a.get("addressRegion") + " " + a.get("postalCode", "") if a.get("addressRegion") else a.get("postalCode")] if x)
def yt(f): return f"https://youtube.com/shorts/{f['id']}" if f["v"] else f"https://youtu.be/{f['id']}"


# ---------- assets ----------
def build_assets():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    out = ROOT / "assets/films"; out.mkdir(parents=True, exist_ok=True)
    for f in FILMS:
        shutil.copyfile(ROOT / f"assets/thumbs/{f['id']}.jpg", out / f"{f['slug']}.jpg")
        w = out / f"{f['slug']}.webp"
        if not w.exists(): Image.open(out / f"{f['slug']}.jpg").convert("RGB").save(w, "WEBP", quality=78, method=6)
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
def ga_tag():
    """Analytics tags, loaded only after the visitor accepts the cookie banner
    (choice kept in localStorage 'ds-consent'; window.dsCookies() reopens it).
    business.googleTagId -> Google tag (GA4); business.clarityId -> Microsoft Clarity.
    Empty when neither is set."""
    tid, cid = B.get("googleTagId", ""), B.get("clarityId", "")
    if not (tid or cid): return ""
    tools = " and ".join(x for x in ["Google Analytics" if tid else "", "Microsoft Clarity" if cid else ""] if x)
    return """
<script>
(function(){
  var GID='%s', CID='%s', K='ds-consent', c=null;
  window.dataLayer=window.dataLayer||[];
  function gtag(){dataLayer.push(arguments);} window.gtag=gtag; gtag('js',new Date());
  function add(src){ var s=document.createElement('script'); s.async=true; s.src=src; document.head.appendChild(s); }
  function load(){ if(window.__dsAn) return; window.__dsAn=1;
    if(GID) add('https://www.googletagmanager.com/gtm.js?id='+GID);
    if(CID){ window.clarity=window.clarity||function(){(window.clarity.q=window.clarity.q||[]).push(arguments)};
      add('https://www.clarity.ms/tag/'+CID); window.clarity('consent'); } }
  function clear(){ document.cookie.split(';').forEach(function(x){ var n=x.split('=')[0].trim();
    if(/^(_ga|_gid|_gat|_clck|_clsk|CLID|MUID)/.test(n)){ [location.hostname,'.'+location.hostname,''].forEach(function(d){
      document.cookie=n+'=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/'+(d?'; domain='+d:''); }); } }); }
  function save(v){ try{localStorage.setItem(K,v);}catch(e){} }
  try{ c=localStorage.getItem(K); }catch(e){}
  if(c==='granted') load(); else if(c==='denied') clear();
  function banner(){
    var old=document.getElementById('ck'); if(old) old.remove();
    var b=document.createElement('div'); b.id='ck'; b.className='ck'; b.setAttribute('role','dialog'); b.setAttribute('aria-live','polite'); b.setAttribute('aria-label','Cookie choice');
    b.innerHTML='<p class="ck-tag">Cookies · Take 1</p><p class="ck-txt">We use %s cookies to see which films and pages people enjoy, so we can make the site better. Nothing is shared for ads. Is that okay?</p><div class="ck-row"><button type="button" class="ck-btn yes">Accept</button><button type="button" class="ck-btn no">Decline</button></div>';
    b.querySelector('.yes').onclick=function(){ save('granted'); load(); close(); };
    b.querySelector('.no').onclick=function(){ var had=window.__dsAn; save('denied'); clear(); close(); if(had) location.reload(); };
    function close(){ b.classList.add('out'); setTimeout(function(){ b.remove(); },350); }
    document.body.appendChild(b); requestAnimationFrame(function(){ b.classList.add('in'); });
  }
  window.dsCookies=banner;
  if(!c){ if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',banner); else banner(); }
})();
</script>""" % (tid, cid, tools)


def head(p, title, desc, path, image="assets/og-image.jpg", og_type="website", extra=""):
    canon = f"{URL}/{path}"
    img = f"{URL}/{image}"
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{ga_tag()}
<title>{e(title)}</title>
<meta name="claude:search" content="Website for DS Creative Studio, an AI video production agency in Chennai making product ads, brand films, social videos and music videos for brands, plus wedding, birthday and tribute films. Visitors land on a hero with a fanned reel of product ads, browse work and services, compare AI video with a shoot and send a project brief. Black, ivory and vermilion cinematic agency look.">
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en-IN" href="{canon}">
<link rel="alternate" hreflang="x-default" href="{canon}">
<meta name="author" content="{e(B['name'])}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="format-detection" content="telephone=yes">
<meta name="geo.region" content="IN-TN">
<meta name="geo.placename" content="{e(B['address']['addressLocality'] or 'India')}">
{f'<meta name="geo.position" content="{B["geo"]["latitude"]};{B["geo"]["longitude"]}"><meta name="ICBM" content="{B["geo"]["latitude"]}, {B["geo"]["longitude"]}">' if B["geo"].get("latitude") else ""}
{f'<meta name="google-site-verification" content="{e(B["gscVerification"])}">' if B.get("gscVerification") else ""}
{f'<meta name="msvalidate.01" content="{e(B["bingVerification"])}">' if B.get("bingVerification") else ""}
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
<link rel="dns-prefetch" href="https://www.youtube-nocookie.com">
<link rel="dns-prefetch" href="https://cdn.jsdelivr.net">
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
    <a href="{p}guides/">{roll('Guides')}</a>
    <a href="{p}about/">{roll('About')}</a>
    <a href="{h}#contact">{roll('Contact')}</a>
  </nav>
  {btn('Start a project', f'{h}#contact', 'sm nav-cta')}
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
    <div><h4>Studio</h4><nav class="foot-links one" aria-label="Studio">
      <a href="{p}about/">About DS Creative Studio</a><a href="{p}{ag_url()}">AI video production agency</a><a href="{p}guides/">Video guides</a>
      {''.join(f'<a href="{p}{loc_url(l)}">Video editing in {e(l["name"])}</a>' for l in LOCS)}
    </nav></div>
    <div><h4>Contact</h4>
    <address>
      <a href="tel:{B['phone']}">{e(B['phoneDisplay'])}</a>
      <a href="mailto:{B['email']}">{e(B['email'])}</a>
      <a href="https://wa.me/{B['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a>
      <a href="{B['sameAs'][0]}" target="_blank" rel="noopener">YouTube ↗</a>
      {f'<a href="{e(B["facebookUrl"])}" target="_blank" rel="noopener">Facebook ↗</a>' if B.get("facebookUrl") else ''}
      {f'<a href="{e(B["mapUrl"])}" target="_blank" rel="noopener">{e(addr_line())}, India ↗</a>' if B.get("mapUrl") else (f'<span>{e(addr_txt)}</span>' if addr_txt else '')}
      {f'<a href="{e(B["gbpUrl"])}" target="_blank" rel="noopener">Google reviews ↗</a>' if B.get("gbpUrl") else ''}
    </address></div>
  </div>
  <p class="giant" aria-hidden="true">DS STUDIO</p>
  <div class="foot-base"><span>© {datetime.date.today().year} {e(B['name'])} · That's a wrap.</span><span><a href="{h}#faq">FAQ</a> · <a href="{p}llms.txt">llms.txt</a> · <a href="{p}sitemap.xml">Sitemap</a>{' · <button type="button" class="ck-link" onclick="window.dsCookies&&dsCookies()">Cookie settings</button>' if (B.get("googleTagId") or B.get("clarityId")) else ''}</span></div>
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
    <picture><source srcset="{p}{film_img(f)[:-4]}.webp" type="image/webp"><img src="{p}{film_img(f)}" alt="{e(f['alt'])}" width="{540 if f['v'] else 960}" height="{960 if f['v'] else 540}" loading="lazy" decoding="async" draggable="false"></picture>
    <span class="tag"><span><b>▶</b> {dur}</span><span>{'9:16' if f['v'] else '16:9'}</span></span>
    <span class="play" aria-hidden="true">{PLAY}</span>
    <span class="meta"><small>{e(s['short'])}{' · Concept ad' if f.get('concept') else ''}</small><{heading} class="ft">{e(f['t'])}</{heading}></span>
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
        "areaServed": [{"@type": "City", "name": "Chennai"}, *[{"@type": "Place", "name": f"{l['name']}, Chennai"} for l in LOCS if l["slug"] != "chennai"],
                       {"@type": "State", "name": "Tamil Nadu"}, {"@type": "Country", "name": "India"}],
        "hasMap": B.get("mapUrl", ""), "foundingLocation": {"@type": "Place", "name": "Chromepet, Chennai, Tamil Nadu, India"},
        "address": {"@type": "PostalAddress", **a}, "sameAs": B["sameAs"], "knowsAbout": B["keywords"],
        "contactPoint": [{"@type": "ContactPoint", "telephone": B["phone"], "email": B["email"], "contactType": "customer service",
                          "availableLanguage": B["languages"], "areaServed": "IN"}],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Video services", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{URL}/{svc_url(s)}#service", "name": s["title"], "url": f"{URL}/{svc_url(s)}"}} for s in SERVICES]},
    }
    if B.get("gbpUrl"): o["sameAs"] = B["sameAs"] + [B["gbpUrl"]]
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
    brand_svcs = [s for s in SERVICES if s.get("group") == "brands"]
    occ_svcs = [s for s in SERVICES if s.get("group") != "brands"]
    home_svcs = brand_svcs + occ_svcs
    home_films = sorted(FILMS, key=lambda f: [s["id"] for s in home_svcs].index(f["s"]))
    def svc_row(s):
        k = sum(f['s'] == s['id'] for f in FILMS)
        return f"""<a class="srow reveal" href="{svc_url(s)}" data-img="{film_img(next(f for f in FILMS if f['s'] == s['id']))}" data-cursor="Open">
      <span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[s['id']]}</svg></span>
      <span class="thumb" aria-hidden="true"><img src="{film_img(next(f for f in FILMS if f['s'] == s['id']))}" alt="" loading="lazy"></span>
      <h3>{e(s['name'])}</h3><p>{e(s['desc'])}</p>
      <span class="go">{k} film{'s' if k > 1 else ''}<i aria-hidden="true">{ARROW}</i></span></a>"""
    svc_rows = (f'<p class="sgroup reveal"><b>For brands &amp; artists</b><span>Our main work</span></p>' + "".join(svc_row(s) for s in brand_svcs)
                + f'<p class="sgroup reveal"><b>For families &amp; occasions</b><span>Invitations, birthdays, tributes</span></p>' + "".join(svc_row(s) for s in occ_svcs))
    chips = [("all", "All work", len(FILMS))] + [(s["id"], s["short"], sum(f["s"] == s["id"] for f in FILMS)) for s in home_svcs]
    chip_html = "".join(f'<button class="chip" role="tab" data-f="{c}" aria-selected="{str(c == "all").lower()}">{e(n)}<sup>{k}</sup></button>' for c, n, k in chips)
    cmp_rows = "".join(f"<tr><th scope=\"row\">{e(x)}</th><td>{e(y)}</td><td>{e(z)}</td></tr>" for x, y, z in AG["compare"])
    n = len(D["steps"])
    steps = "".join(f'<li class="clip reveal" data-n="V1 · clip {i + 1} of {n}"><h3>{e(s["t"])}</h3><p>{e(s["d"])}</p></li>' for i, s in enumerate(D["steps"]))
    ruler = "".join(f"<span>00:{i * 15:02d}:00</span>" for i in range(5))
    opts = "".join(f"<option>{e(s['name'])}</option>" for s in home_svcs) + "<option>Something else</option>"
    on = ' class="on"'
    reel = [f for f in FILMS if f["s"] == "product" and f["v"]][:3]
    hero_reel = "".join(f'''<a class="hr-card hr-{k}" href="{film_url(f)}" data-cursor="Play" aria-label="{e(f['t'])}"><picture><source srcset="{film_img(f)[:-4]}.webp" type="image/webp"><img src="{film_img(f)}" alt="" width="540" height="960"{' fetchpriority="high"' if k == 1 else ' loading="lazy"'} decoding="async"></picture><span class="hr-tag">{'Concept ad' if f.get('concept') else e(SVC[f['s']]['short'])} · {f['dur']}s</span></a>''' for k, f in enumerate(reel))
    body = f"""<main id="main">
<section class="hero hero-min hero-agency" id="top">
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-in">
    <p class="kicker">DS Creative Studio <span aria-hidden="true">—</span> AI video production agency, Chennai</p>
    <h1 class="hero-title">
      <span class="sr">DS Creative Studio, AI video production company in Chennai — </span>
      <span class="line"><span>AI ad films</span></span>
      <span class="line"><span>for brands<i class="dot">.</i></span></span>
    </h1>
    <p class="hero-sub reveal">We script, generate, edit and colour grade product ads, brand films and social videos for brands across India, in English, Tamil and Hindi. AI builds the scenes, people direct the film, and there's no shoot to book.</p>
    <div class="hero-cta reveal">{btn('Start a project', '#contact')}<a class="hero-link" href="#work">See the work <i aria-hidden="true">{ARROW}</i></a></div>
    <ul class="hero-trust reveal"><li>Script before we generate</li><li>Quote before any work starts</li><li>English · தமிழ் · हिन्दी</li></ul>
  </div>
  <div class="hero-reel" aria-label="Recent product ads">{hero_reel}</div>
  <div class="hero-meta" aria-hidden="true">
    <span>Product ads · Brand films · Reels &amp; Shorts · Music videos</span>
    <span>Chromepet, Chennai · Online across India</span>
    <span class="hm-scroll">Scroll</span>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="mq-track" id="mq"></div></div>

<section class="studio band-ivory" id="studio" aria-labelledby="studio-h">
  <div class="wrap">
    <p class="label reveal">The studio</p>
    <h2 class="statement" id="studio-h">An AI video agency for <strong>brands that need to be seen</strong>, and the stories worth <strong>replaying</strong>.</h2>
    <div class="studio-row">
      <p class="reveal"><strong>{e(B['name'])}</strong> is an AI video production company in Chennai and an <a class="ul" href="{ag_url()}">AI video production agency</a> for brands across India. You bring the product and the goal. We write the idea and script, generate the scenes, sets and product shots, then edit, score and colour grade the film by hand, with no crew, location or studio shoot to pay for. We work in English, Tamil and Hindi from <a class="ul" href="{loc_url(LOCS[0])}">Chromepet, Chennai</a>, and deliver online across India and abroad.</p>
      <div class="tcs reveal">
        <div class="tc"><b data-count="{len(FILMS)}">{len(FILMS)}</b><span>Films on the reel</span></div>
        <div class="tc"><b data-count="{len(B['languages'])}">{len(B['languages'])}</b><span>Languages</span></div>
        <div class="tc"><b>0</b><span>Shoot days needed</span></div>
      </div>
    </div>
  </div>
</section>

<section class="work" id="work" aria-labelledby="work-h">
  <div class="wrap">
    <div class="sec-head row">
      <div><p class="label reveal">Selected work</p><h2 class="h2 reveal" id="work-h">Films we've made.</h2><p class="muted reveal work-note">Ads marked "Concept ad" are our own concept work with well-known brand names. They weren't made for or approved by those brands.</p></div>
      <a class="yt-link reveal" href="{B['sameAs'][0]}" target="_blank" rel="noopener">Full channel on YouTube ↗</a>
    </div>
    <div class="filters scroll" id="filters" role="tablist" aria-label="Filter films by service">{chip_html}</div>
    {strip(home_films, p, 'workGrid')}
  </div>
</section>

<section class="services" id="services" aria-labelledby="svc-h">
  <div class="wrap">
    <div class="sec-head row"><div><p class="label reveal">Services</p><h2 class="h2 reveal" id="svc-h">What we make<br>for you.</h2></div>
      <p class="muted reveal" style="max-width:34ch;margin:0">Ads and brand films are our main work. We also make occasion films for families. Each service has its own page with examples and answers.</p></div>
    <div class="srows">{svc_rows}</div>
  </div>
  <div class="sfloat" aria-hidden="true"><img alt=""></div>
</section>

<section class="band-ivory sec-pad cmp-home" id="compare" aria-labelledby="cmp-h"><div class="wrap">
  <div class="sec-head row"><div><p class="label reveal">AI vs a shoot</p><h2 class="h2 reveal" id="cmp-h">Same film. <span class="acc">No shoot day.</span></h2></div>
    <p class="muted reveal" style="max-width:36ch;margin:0">What changes when AI builds the scenes and people make the film.</p></div>
  <div class="cmp-wrap reveal"><table class="cmp"><thead><tr><th scope="col"></th><th scope="col">AI video with DS</th><th scope="col">Traditional shoot</th></tr></thead><tbody>{cmp_rows}</tbody></table></div>
</div></section>

<section class="ai-way" id="ai" aria-labelledby="ai-h">
  <div class="wrap">
    <div class="ai-head">
      <p class="label reveal">Why brands use us</p>
      <h2 class="h2 reveal" id="ai-h">AI builds the world. <span class="acc">People make the film.</span></h2>
    </div>
    <ol class="ai-grid">
      <li class="ai-card reveal"><span class="ai-n">01</span><h3>No shoot to book</h3><p>Studios, streets, rooftops, outer space: generative AI creates the set, the light and the product shots, so there's no crew, location or props to pay for.</p></li>
      <li class="ai-card reveal"><span class="ai-n">02</span><h3>From your product photos</h3><p>Send product photos, your logo or a few clips. We keep the product, colours and characters the same from the first shot to the last.</p></li>
      <li class="ai-card reveal"><span class="ai-n">03</span><h3>Every format from one project</h3><p>Vertical 9:16 for Reels and Shorts, 16:9 for YouTube, square and 4:5 for ads, and versions in English, Tamil or Hindi.</p></li>
      <li class="ai-card reveal"><span class="ai-n">04</span><h3>Directed by people</h3><p>Every film is scripted, storyboarded, edited to the beat and colour graded by hand. We never imitate real celebrities, and we tell you which parts are AI-generated. <a class="ul" href="{ag_url()}">How AI video production works</a>.</p></li>
    </ol>
  </div>
</section>




<section class="process band-ivory" id="process" aria-labelledby="proc-h">
  <div class="wrap">
    <div class="sec-head"><p class="label reveal">How it works</p><h2 class="h2 reveal" id="proc-h">From your brief<br>to the final cut.</h2></div>
    <div class="tline"><div class="ruler" aria-hidden="true">{ruler}</div><ol class="clips">{steps}</ol><span class="phead" aria-hidden="true"><b class="ptc">00:00:00</b></span></div>
  </div>
</section>

<section class="attrs" aria-label="Brand attributes">
  <div class="attr-row" id="attrRow" aria-hidden="true"><span>Brief</span><i></i><span>Script</span><i></i><span>Generate</span><i></i><span class="acc">Grade</span><i></i><span>Deliver</span><i></i><span>Brief</span></div>
</section>

{guides_band(p, [g for g in GUIDES if g["slug"] in ("how-to-choose-an-ai-video-production-company", "amazon-product-video-guide", "custom-video-cost-factors")] or GUIDES[:3], "Answers before you book")}
<section class="faq" id="faq" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><p class="label reveal">FAQ</p><h2 class="h2 reveal" id="faq-h">Questions brands ask before starting.</h2>
      <p class="muted reveal">Can't see yours? Ask on WhatsApp at {e(B['phoneDisplay'])}.</p></div>
    <div class="qas">{faq_list(D['faqs'])}</div>
  </div>
</section>

<section class="contact" id="contact" aria-labelledby="contact-h">
  <div class="wrap contact-grid">
    <div class="contact-l">
      <p class="label reveal">Contact</p>
      <h2 class="h2 big reveal" id="contact-h">Let's make your<br><span class="acc">next ad.</span></h2>
      <p class="reveal muted">Tell us what the video is for, where it will run and when you need it. We reply with an idea, a timeline and a price.</p>
      {contact_cards(p)}
      <p class="nap reveal"><b>{e(B['name'])}</b><br><a href="{e(B['mapUrl'])}" target="_blank" rel="noopener">{e(addr_line())}, India</a><br>{e(B['phoneDisplay'])} · {e(B['email'])}</p>
    </div>
    <form class="slate reveal" id="form" novalidate>
      <div class="clapper" aria-hidden="true"><span class="clap top"></span><span class="clap bot"></span></div>
      <div class="slate-body">
        <div class="sl-head"><h3>Start a project</h3><span>Prod. DS Creative Studio</span></div>
        <div class="sl-grid">
          <label class="cell"><span class="k">Your name</span><input id="fName" name="name" autocomplete="name" required placeholder="Your name"></label>
          <label class="cell"><span class="k">Brand or company</span><input id="fBrand" name="brand" autocomplete="organization" placeholder="Optional"></label>
          <label class="cell"><span class="k">Phone / WhatsApp</span><input id="fPhone" name="phone" type="tel" autocomplete="tel" placeholder="+91"></label>
          <label class="cell"><span class="k">Video type</span><select id="fType" name="type">{opts}</select></label>
          <label class="cell"><span class="k">Where it will run</span><select id="fWhere" name="where"><option>Instagram &amp; Facebook</option><option>YouTube</option><option>Amazon / e-commerce</option><option>Ads on several platforms</option><option>TV, cinema or event screen</option><option>Not sure yet</option></select></label>
          <label class="cell"><span class="k">Needed by</span><input id="fDate" name="date" type="date"></label>
        </div>
        <label class="cell wide"><span class="k">Brief</span><textarea id="fMsg" name="message" rows="3" placeholder="What's the video for, where will it run, what do you have (product photos, logo, footage)…"></textarea></label>
        <div class="f-actions">{btn('Send on WhatsApp', '', '', 'type="submit" data-via="wa"', 'button')}{btn('Send by email', '', 'ghost', 'type="submit" data-via="mail"', 'button')}</div>
        <p class="f-note" id="fNote" role="status"></p>
      </div>
    </form>
  </div>
</section>
<div class="mbar" id="mbar" aria-label="Quick contact"><a class="mb-wa" href="https://wa.me/{B['whatsapp']}?text={quote('Hi DS Creative Studio, I would like to start a video project.')}" target="_blank" rel="noopener">WhatsApp us</a><a class="mb-go" href="#contact">Start a project</a></div>
</main>
"""
    graph = [org(), website(),
             {"@type": "WebPage", "@id": f"{URL}/#webpage", "url": f"{URL}/", "name": f"{B['name']} — {B['tagline']}", "isPartOf": {"@id": f"{URL}/#website"},
              "about": {"@id": f"{URL}/#business"}, "primaryImageOfPage": f"{URL}/assets/og-image.jpg", "inLanguage": "en-IN", "dateModified": TODAY,
              "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".statement", ".studio-row p"]}},
             {"@type": "ItemList", "name": "Portfolio films", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{URL}/{film_url(f)}", "name": f["t"]} for i, f in enumerate(FILMS)]},
             faq_ld(D["faqs"], f"{URL}/")]
    page("", body, p, "AI Video Production Company in Chennai | DS Creative Studio",
         "AI video production company in Chennai: AI product ads for brands and Amazon sellers, plus cinematic birthday, wedding, lyric and tribute films. +91 63834 50233",
         graph, home=True)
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
    <div class="btn-row">{btn('Get a quote on WhatsApp', "https://wa.me/" + B['whatsapp'] + "?text=" + quote('Hi DS Creative Studio, I would like a ' + vone(s) + '.'), '', 'target="_blank" rel="noopener"')}{btn('See examples', '#films', 'ghost')}</div>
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
    <h2 class="h2" id="films-h">Examples of {e(svid(s).lower())}</h2>
    {strip(films, p)}
  </div>
</section>
<section class="faq sec-pad" aria-labelledby="faq-h">
  <div class="wrap faq-grid">
    <div><p class="label">FAQ</p><h2 class="h2" id="faq-h">Questions about {e(svid(s).lower())}</h2></div>
    <div class="qas">{faq_list(s['faqs'])}</div>
  </div>
</section>
{guides_band(p, [g for g in GUIDES if g["service"] == s["id"]] + [g for g in GUIDES if not g["service"]], "Guides for your " + vone(s))}
<section class="sec-pad more-svc"><div class="wrap"><h2 class="h3">More video services</h2><div class="filters wrap-chips">{others}</div>
<h2 class="h3" style="margin-top:40px">Made in Chennai, delivered anywhere</h2><div class="filters wrap-chips">{''.join(f'<a class="chip" href="{p}{loc_url(l)}">{e(svid(s))} in {e(l["name"])}</a>' for l in LOCS)}</div></div></section>
{cta_band(p, 'Ready for your ' + vone(s) + '?')}
</main>
"""
    page_url = f"{URL}/{path}"
    graph = [org(), website(),
             {"@type": "Service", "@id": f"{page_url}#service", "name": s["title"], "serviceType": svid(s), "description": " ".join(s["intro"]),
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
          {'<div><dt>Note</dt><dd>Concept ad made to show our work. Not made for or approved by the brand named.</dd></div>' if f.get('concept') else ''}
        </dl>
        <div class="btn-row">{btn('Order a video like this', "https://wa.me/" + B['whatsapp'], '', 'target="_blank" rel="noopener"')}{btn('Watch on YouTube', yt(f), 'ghost', 'target="_blank" rel="noopener"')}</div>
        {share(f"{URL}/{path}", f["t"])}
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


# ---------- guides, local pages, about ----------
SHARE_IC = {
    "WhatsApp": '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2z"/>',
    "Facebook": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H8v4h2v8h4v-8h3l1-4h-4V8z"/>',
    "X": '<path d="M4 4l16 16M20 4 4 20"/>',
    "LinkedIn": '<path d="M4 9h4v11H4zM6 4a2 2 0 1 1 0 4 2 2 0 0 1 0-4zM10 9h4v2c.6-1.2 2-2.2 4-2.2 3 0 4 2 4 5V20h-4v-5.5c0-1.4-.4-2.5-1.8-2.5S14 13 14 14.5V20h-4z"/>',
}


def share(url, text):
    u, t = quote(url, safe=""), quote(text, safe="")
    links = [("WhatsApp", f"https://wa.me/?text={t}%20{u}"), ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
             ("X", f"https://twitter.com/intent/tweet?url={u}&text={t}"), ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}")]
    a = "".join(f'<a href="{h}" target="_blank" rel="noopener" aria-label="Share on {n}"><svg viewBox="0 0 24 24" aria-hidden="true">{SHARE_IC[n]}</svg></a>' for n, h in links)
    return f'<div class="share"><span>Share</span>{a}<button type="button" class="copy" data-url="{e(url)}">Copy link</button></div>'


def guide_card(g, p):
    s = SVC.get(g["service"])
    return (f'<a class="gcard reveal" href="{p}{guide_url(g)}"><small>{e(s["short"] if s else "Planning")} · guide</small>'
            f'<h3>{e(g["title"])}</h3><p>{e(g["answer"][:150].rsplit(" ", 1)[0])}…</p><span class="go">Read the answer<i aria-hidden="true">{ARROW}</i></span></a>')


def guides_band(p, gs, heading):
    if not gs: return ""
    return f"""<section class="guides-band sec-pad" aria-label="{e(heading)}"><div class="wrap">
  <div class="sec-head row"><div><p class="label reveal">Guides</p><h2 class="h2 reveal">{e(heading)}</h2></div><a class="yt-link reveal" href="{p}guides/">All guides ↗</a></div>
  <div class="gcards">{''.join(guide_card(g, p) for g in gs[:3])}</div>
</div></section>
"""


def article_ld(g, page_url):
    return {"@type": "Article", "@id": f"{page_url}#article", "headline": g["title"], "description": g["metaDesc"], "url": page_url,
            "datePublished": g["date"], "dateModified": TODAY, "inLanguage": "en-IN", "mainEntityOfPage": {"@id": f"{page_url}#webpage"},
            "author": {"@id": f"{URL}/#business"}, "publisher": {"@id": f"{URL}/#business"},
            "image": f"{URL}/{film_img(next((f for f in FILMS if f['s'] == g['service']), FILMS[0]))}",
            "about": {"@id": f"{URL}/{svc_url(SVC[g['service']])}#service"} if g["service"] else {"@id": f"{URL}/#business"},
            "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".answer p", "h1"]}}


def build_guide(g):
    p = "../../"
    path = guide_url(g); page_url = f"{URL}/{path}"
    s = SVC.get(g["service"])
    def sec(x):
        h = f'<h2>{e(x["h"])}</h2>'
        h += "".join(f"<p>{e(t)}</p>" for t in x.get("p", []))
        if x.get("list"): h += "<ul>" + "".join(f"<li>{e(t)}</li>" for t in x["list"]) + "</ul>"
        return h
    films = [f for f in FILMS if s and f["s"] == s["id"]] or FILMS[:6]
    words = len((g["answer"] + " ".join(" ".join(x.get("p", []) + x.get("list", [])) for x in g["sections"])).split())
    toc = "".join(f'<li><a href="#s{i}">{e(x["h"])}</a></li>' for i, x in enumerate(g["sections"]))
    body_secs = "".join(f'<section id="s{i}">{sec(x)}</section>' for i, x in enumerate(g["sections"]))
    when = datetime.date.fromisoformat(g["date"]).strftime("%d %B %Y")
    body = f"""<main id="main">
<section class="page-hero">
  {vf('GUIDE', (f'{max(2, -(-words // 200))} MIN READ',), 'DS NOTES')}
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><a href="{p}guides/">Guides</a><span>/</span><span aria-current="page">{e(g['title'][:40])}…</span></nav>
    <h1 class="h1 sm">{e(g['title'])}</h1>
    <p class="byline">By <a href="{p}about/">{e(B['name'])}</a> · <time datetime="{g['date']}">{when}</time> · {max(2, -(-words // 200))} min read</p>
    <div class="answer"><b>Quick answer</b><p>{e(g['answer'])}</p></div>
  </div>
</section>
<article class="band-ivory sec-pad"><div class="wrap article-grid">
  <aside class="toc"><b>In this guide</b><ol>{toc}<li><a href="#faq">Questions</a></li></ol>{share(page_url, g['title'])}</aside>
  <div class="article">{body_secs}
    <div class="art-cta"><p>{'Want a ' + e(vone(s)) + ' made for you?' if s else 'Want an exact quote for your video?'}</p>
    <div class="btn-row">{btn('WhatsApp us', 'https://wa.me/' + B['whatsapp'], 'dark', 'target="_blank" rel="noopener"')}{btn('See the service', p + svc_url(s), 'ink') if s else btn('Contact the studio', p + 'index.html#contact', 'ink')}</div></div>
  </div>
</div></article>
<section class="faq sec-pad" id="faq" aria-labelledby="faq-h"><div class="wrap faq-grid">
  <div><p class="label">FAQ</p><h2 class="h2" id="faq-h">Quick questions</h2></div><div class="qas">{faq_list(g['faqs'])}</div>
</div></section>
<section class="work sec-pad work-small" aria-labelledby="ex-h"><div class="wrap">
  <p class="label">Examples</p><h2 class="h2" id="ex-h">See finished videos</h2>{strip(films, p)}
</div></section>
{guides_band(p, [x for x in GUIDES if x is not g], "More guides")}
</main>
"""
    graph = [org(), website(),
             {"@type": "WebPage", "@id": f"{page_url}#webpage", "url": page_url, "name": g["metaTitle"], "isPartOf": {"@id": f"{URL}/#website"}, "inLanguage": "en-IN"},
             article_ld(g, page_url),
             crumbs_ld([("Home", f"{URL}/"), ("Guides", f"{URL}/guides/"), (g["title"], page_url)]),
             faq_ld(g["faqs"], page_url)]
    page(path, body, p, g["metaTitle"], g["metaDesc"], graph, image=film_img(films[0]), og_type="article",
         extra=f'<meta property="article:published_time" content="{g["date"]}">\n<meta property="article:author" content="{e(B["name"])}">\n')


def build_guides_index():
    p = "../"
    body = f"""<main id="main">
<section class="page-hero">{vf('INDEX', (f'{len(GUIDES)} GUIDES',), 'DS NOTES')}<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><span aria-current="page">Guides</span></nav>
  <h1 class="h1">Video guides &amp; answers</h1>
  <p class="lead">Straight answers to what people ask before ordering a birthday, wedding, product, lyric or tribute video — written by the editors at {e(B['name'])}.</p>
</div></section>
<section class="guides-band sec-pad"><div class="wrap"><div class="gcards">{''.join(guide_card(g, p) for g in GUIDES)}</div></div></section>
{cta_band(p, 'Have a question we did not answer?')}
</main>
"""
    page_url = f"{URL}/guides/"
    graph = [org(), website(),
             {"@type": "CollectionPage", "@id": f"{page_url}#webpage", "url": page_url, "name": "Video guides", "isPartOf": {"@id": f"{URL}/#website"},
              "hasPart": [{"@id": f"{URL}/{guide_url(g)}#article"} for g in GUIDES]},
             {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{URL}/{guide_url(g)}", "name": g["title"]} for i, g in enumerate(GUIDES)]},
             crumbs_ld([("Home", f"{URL}/"), ("Guides", page_url)])]
    page("guides/", body, p, f"Video Guides: Birthday, Wedding & Product Videos | {B['name']}"[:62],
         "Answers and checklists for wedding invitation videos, kids birthday themes, Amazon product videos, tribute videos, lyric videos and video costs.", graph)


def build_location(l):
    p = "../"
    path = loc_url(l); page_url = f"{URL}/{path}"
    pop = [SVC[i] for i in l["popular"]]
    films = [f for f in FILMS if f["s"] in l["popular"]][:8]
    cards = "".join(f"""<a class="srow reveal" href="{p}{svc_url(s)}"><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[s['id']]}</svg></span>
      <span class="thumb" aria-hidden="true"><img src="{p}{film_img(next(f for f in FILMS if f['s'] == s['id']))}" alt="" loading="lazy"></span>
      <h3>{e(s['name'])} videos in {e(l['name'])}</h3><p>{e(s['desc'])}</p><span class="go">View<i aria-hidden="true">{ARROW}</i></span></a>""" for s in pop)
    others = "".join(f'<a class="chip" href="{p}{loc_url(o)}">{e(o["name"])}</a>' for o in LOCS if o is not l)
    body = f"""<main id="main">
<section class="page-hero">{vf('LOCATION', ('13.0°N', '80.1°E'), e(l['name']).upper())}<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><a href="{p}about/">Studio</a><span>/</span><span aria-current="page">{e(l['name'])}</span></nav>
  <h1 class="h1 sm">{e(l['title'])}</h1>
  <p class="lead">{e(l['lead'])}</p>
  <div class="btn-row">{btn('WhatsApp the studio', 'https://wa.me/' + B['whatsapp'] + '?text=' + quote('Hi DS Creative Studio, I am in ' + l['name'] + ' and would like a video.'), '', 'target="_blank" rel="noopener"')}{btn('Get directions', B['mapUrl'], 'ghost', 'target="_blank" rel="noopener"')}</div>
</div></section>
<section class="band-ivory sec-pad"><div class="wrap prose-grid">
  <div class="prose">{''.join(f'<p class="reveal">{e(x)}</p>' for x in l['intro'])}</div>
  <div><h2 class="h3">Studio details</h2>
    <dl class="nap-card">
      <div><dt>Studio</dt><dd>{e(B['name'])}</dd></div>
      <div><dt>Address</dt><dd><a href="{e(B['mapUrl'])}" target="_blank" rel="noopener">{e(addr_line())}, India</a></dd></div>
      <div><dt>Phone / WhatsApp</dt><dd><a href="tel:{B['phone']}">{e(B['phoneDisplay'])}</a></dd></div>
      <div><dt>Email</dt><dd><a href="mailto:{B['email']}">{e(B['email'])}</a></dd></div>{f'<div><dt>Hours</dt><dd>{e(B["hoursText"])}</dd></div>' if B.get("hoursText") else ''}
      <div><dt>Areas we serve</dt><dd>{e(', '.join(l['areas']))}</dd></div>
      <div><dt>Languages</dt><dd>{e(', '.join(B['languages']))}</dd></div>
    </dl>
  </div>
</div></section>
<section class="services sec-pad" aria-labelledby="ls-h"><div class="wrap">
  <div class="sec-head"><p class="label">Popular in {e(l['name'])}</p><h2 class="h2" id="ls-h">Videos we make for {e(l['name'])}</h2></div>
  <div class="srows">{cards}</div>
</div></section>
<section class="work sec-pad work-small" aria-labelledby="lw-h"><div class="wrap"><p class="label">Recent work</p><h2 class="h2" id="lw-h">Films from the studio</h2>{strip(films, p)}</div></section>
<section class="faq sec-pad" aria-labelledby="faq-h"><div class="wrap faq-grid">
  <div><p class="label">FAQ</p><h2 class="h2" id="faq-h">{e(l['name'])} questions</h2></div><div class="qas">{faq_list(l['faqs'])}</div>
</div></section>
<section class="sec-pad more-svc"><div class="wrap"><h2 class="h3">Also serving</h2><div class="filters wrap-chips">{others}</div></div></section>
{cta_band(p, 'Planning a video in ' + l['name'] + '?')}
</main>
"""
    place = {"@type": "City", "name": "Chennai"} if l["slug"] == "chennai" else {"@type": "Place", "name": f"{l['name']}, Chennai, Tamil Nadu"}
    graph = [org(), website(),
             {"@type": "WebPage", "@id": f"{page_url}#webpage", "url": page_url, "name": l["metaTitle"], "isPartOf": {"@id": f"{URL}/#website"},
              "about": {"@id": f"{URL}/#business"}, "inLanguage": "en-IN", "dateModified": TODAY},
             {"@type": "Service", "@id": f"{page_url}#service", "name": l["title"], "serviceType": "AI video production and video editing",
              "provider": {"@id": f"{URL}/#business"}, "areaServed": [place] + [{"@type": "Place", "name": a} for a in l["areas"]], "url": page_url,
              "hasOfferCatalog": {"@type": "OfferCatalog", "name": f"Videos in {l['name']}", "itemListElement": [
                  {"@type": "Offer", "itemOffered": {"@id": f"{URL}/{svc_url(s)}#service"}} for s in pop]}},
             crumbs_ld([("Home", f"{URL}/"), ("Studio", f"{URL}/about/"), (l["name"], page_url)]),
             faq_ld(l["faqs"], page_url)]
    page(path, body, p, l["metaTitle"], l["metaDesc"], graph, image=film_img(films[0]))


def build_agency():
    p = "../"
    path = ag_url(); page_url = f"{URL}/{path}"
    order = ["product", "musical", "wedding", "kids", "women", "men", "tribute"]
    svcs = sorted(SERVICES, key=lambda s: order.index(s["id"]) if s["id"] in order else 99)
    films = sorted(FILMS, key=lambda f: order.index(f["s"]) if f["s"] in order else 99)[:8]
    cards = "".join(f"""<a class="srow reveal" href="{p}{svc_url(s)}"><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[s['id']]}</svg></span>
      <span class="thumb" aria-hidden="true"><img src="{p}{film_img(next(f for f in FILMS if f['s'] == s['id']))}" alt="" loading="lazy"></span>
      <h3>AI {e(svid(s).lower())}</h3><p>{e(s['desc'])}</p><span class="go">View<i aria-hidden="true">{ARROW}</i></span></a>""" for s in svcs)
    rows = "".join(f"<tr><th scope=\"row\">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in AG["compare"])
    n = len(AG["steps"])
    steps = "".join(f'<li class="clip reveal" data-n="Step {i + 1} of {n}"><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, (a, b) in enumerate(AG["steps"]))
    li = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    choose = next((g for g in GUIDES if g["slug"] == "how-to-choose-an-ai-video-production-company"), None)
    body = f"""<main id="main">
<section class="page-hero">{vf('AI PRODUCTION', ('INDIA', 'ONLINE'), 'DS-CAM A')}<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><span aria-current="page">AI video production agency</span></nav>
  <h1 class="h1 sm">{e(AG['h1'])}</h1>
  <p class="lead">{e(AG['lead'])}</p>
  <div class="answer"><b>Quick answer</b><p>{e(AG['answer'])}</p></div>
  <div class="btn-row">{btn('WhatsApp the studio', 'https://wa.me/' + B['whatsapp'] + '?text=' + quote('Hi DS Creative Studio, I would like an AI video made.'), '', 'target="_blank" rel="noopener"')}{btn('See the work', p + 'index.html#work', 'ghost')}</div>
</div></section>
<section class="band-ivory sec-pad"><div class="wrap prose-grid">
  <div class="prose">{''.join(f'<p class="reveal">{e(x)}</p>' for x in AG['intro'])}</div>
  <div><h2 class="h3">Studio details</h2>
    <dl class="nap-card">
      <div><dt>Company</dt><dd>{e(B['name'])}</dd></div>
      <div><dt>What we do</dt><dd>AI video production: script, generation, edit, sound and colour</dd></div>
      <div><dt>Based in</dt><dd><a href="{e(B['mapUrl'])}" target="_blank" rel="noopener">{e(addr_line())}, India</a></dd></div>
      <div><dt>Works with</dt><dd>Clients across India and abroad, online</dd></div>
      <div><dt>Languages</dt><dd>{e(', '.join(B['languages']))}</dd></div>
      <div><dt>Phone / WhatsApp</dt><dd><a href="tel:{B['phone']}">{e(B['phoneDisplay'])}</a></dd></div>
      <div><dt>Email</dt><dd><a href="mailto:{B['email']}">{e(B['email'])}</a></dd></div>
    </dl>
  </div>
</div></section>
<section class="services sec-pad" aria-labelledby="as-h"><div class="wrap">
  <div class="sec-head"><p class="label">What we make</p><h2 class="h2" id="as-h">AI videos we produce</h2></div>
  <div class="srows">{cards}</div>
</div></section>
<section class="band-ivory sec-pad" aria-labelledby="cmp-h"><div class="wrap">
  <div class="sec-head"><p class="label">Compare</p><h2 class="h2" id="cmp-h">AI video production vs a traditional shoot</h2></div>
  <div class="cmp-wrap reveal"><table class="cmp"><thead><tr><th scope="col"></th><th scope="col">AI video production</th><th scope="col">Traditional shoot</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
<section class="process sec-pad" aria-labelledby="ap-h"><div class="wrap">
  <div class="sec-head"><p class="label">How it works</p><h2 class="h2" id="ap-h">How an AI video is made here</h2></div>
  <ol class="clips ag-steps">{steps}</ol>
</div></section>
<section class="band-ivory sec-pad" aria-labelledby="fit-h"><div class="wrap">
  <div class="sec-head"><p class="label">Honest fit</p><h2 class="h2" id="fit-h">When to choose us, and when not to</h2></div>
  <div class="fitlists article">
    <div><h3 class="h3">A good fit</h3>{li(AG['fit'])}</div>
    <div><h3 class="h3">Choose someone else for</h3>{li(AG['notfit'])}</div>
  </div>
  {f'<p class="muted" style="margin-top:24px">Comparing studios? Read <a class="ul" href="{p}{guide_url(choose)}">{e(choose["title"])}</a>.</p>' if choose else ''}
</div></section>
<section class="work sec-pad work-small" aria-labelledby="aw-h"><div class="wrap"><p class="label">Selected work</p><h2 class="h2" id="aw-h">AI films from the studio</h2>{strip(films, p)}</div></section>
<section class="faq sec-pad" aria-labelledby="faq-h"><div class="wrap faq-grid">
  <div><p class="label">FAQ</p><h2 class="h2" id="faq-h">AI video production questions</h2></div><div class="qas">{faq_list(AG['faqs'])}</div>
</div></section>
<section class="sec-pad more-svc"><div class="wrap"><h2 class="h3">Local pages</h2><div class="filters wrap-chips">{''.join(f'<a class="chip" href="{p}{loc_url(l)}">Video editing in {e(l["name"])}</a>' for l in LOCS)}</div></div></section>
{cta_band(p, 'Have an AI video in mind?')}
</main>
"""
    graph = [org(), website(),
             {"@type": "WebPage", "@id": f"{page_url}#webpage", "url": page_url, "name": AG["metaTitle"], "isPartOf": {"@id": f"{URL}/#website"},
              "about": {"@id": f"{URL}/#business"}, "inLanguage": "en-IN", "dateModified": TODAY,
              "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".answer p", "h1"]}},
             {"@type": "Service", "@id": f"{page_url}#service", "name": "AI video production", "alternateName": ["AI video production agency", "AI video production company"],
              "serviceType": "AI video production", "description": AG["answer"], "provider": {"@id": f"{URL}/#business"}, "url": page_url,
              "areaServed": [{"@type": "Country", "name": "India"}, {"@type": "City", "name": "Chennai"}, {"@type": "State", "name": "Tamil Nadu"}],
              "availableLanguage": B["languages"],
              "hasOfferCatalog": {"@type": "OfferCatalog", "name": "AI video services", "itemListElement": [
                  {"@type": "Offer", "itemOffered": {"@id": f"{URL}/{svc_url(s)}#service"}} for s in svcs]}},
             crumbs_ld([("Home", f"{URL}/"), ("AI video production agency", page_url)]),
             faq_ld(AG["faqs"], page_url)]
    page(path, body, p, AG["metaTitle"], AG["metaDesc"], graph, image=film_img(films[0]))


def build_about():
    p = "../"
    page_url = f"{URL}/about/"
    rows = [("Name", B["name"]), ("Also known as", ", ".join(B["alternateName"])), ("What it is", "AI video production agency: ad films, product videos and brand content, plus occasion videos"),
            ("Tagline", B["tagline"]), ("Based in", addr_line() + ", India"), ("Hours", B.get("hoursText", "")), ("Serves", ", ".join(B["areaServed"])),
            ("Services", ", ".join(s["title"] for s in SERVICES)), ("Languages", ", ".join(B["languages"])),
            ("Formats", "Vertical 9:16 (WhatsApp, Reels, Shorts), widescreen 16:9, square and 4:5"),
            ("Phone / WhatsApp", B["phoneDisplay"]), ("Email", B["email"]), ("YouTube", B["sameAs"][0]), ("Facebook", B.get("facebookUrl", "")),
            ("Who we work with", "Brands, D2C and Amazon sellers, artists and music labels, and families"),
            ("Brand values", "Creative · Modern · Bold · Purposeful")]
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows)
    body = f"""<main id="main">
<section class="page-hero">{vf('ABOUT', ('EST. CHENNAI',), 'DS-CAM A')}<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}index.html">Home</a><span>/</span><span aria-current="page">About</span></nav>
  <h1 class="h1">About {e(B['name'])}</h1>
  <div class="answer"><b>In one line</b><p>{e(B['description'])}</p></div>
</div></section>
<section class="band-ivory sec-pad"><div class="wrap prose-grid">
  <div class="prose">
    <p class="reveal">{e(B['name'])} is an <a class="ul" href="{p}{ag_url()}">AI video production agency</a> in Chromepet, Chennai. We make product ads, brand and concept films, social videos and Amazon listing videos for brands, and music and lyric videos for artists. We also make wedding invitation, birthday and tribute films for families. Our tagline, "{e(B['tagline'])}", is how we start every project: from what the video has to do for you.</p>
    <p class="reveal">We work like a small agency. We shape the idea and write the script, generative AI creates the scenes, sets and product shots, and people direct, edit, score and colour grade the film. We work in English, Tamil and Hindi, and deliver in the formats you'll use: Instagram Reels, YouTube Shorts, YouTube, Amazon listings, ads and screens at events.</p>
    <p class="reveal">Clients brief us on WhatsApp, by phone or by email. They tell us what the video is for, where it will run and when they need it, and send product photos, a logo or footage if they have them. We reply with an idea, a timeline and a price, then share drafts until the film is right.</p>
  </div>
  <div><h2 class="h3">Fact sheet</h2><dl class="nap-card">{facts}</dl></div>
</div></section>
<section class="services sec-pad"><div class="wrap"><div class="sec-head"><p class="label">Where we work</p><h2 class="h2">Local studio, worldwide delivery</h2></div>
  <div class="filters wrap-chips">{''.join(f'<a class="chip" href="{p}{loc_url(l)}">Video editing in {e(l["name"])}</a>' for l in LOCS)}</div>
  <div class="filters wrap-chips" style="margin-top:14px"><a class="chip" href="{p}{ag_url()}">AI video production agency</a>{''.join(f'<a class="chip" href="{p}{svc_url(s)}">{e(s["name"])}</a>' for s in SERVICES)}</div>
</div></section>
{guides_band(p, GUIDES[:3], "Read our guides")}
{cta_band(p, "Let's make your next ad.")}
</main>
"""
    graph = [org(), website(),
             {"@type": "AboutPage", "@id": f"{page_url}#webpage", "url": page_url, "name": f"About {B['name']}", "isPartOf": {"@id": f"{URL}/#website"},
              "about": {"@id": f"{URL}/#business"}, "mainEntity": {"@id": f"{URL}/#business"}, "inLanguage": "en-IN", "dateModified": TODAY},
             crumbs_ld([("Home", f"{URL}/"), ("About", page_url)])]
    page("about/", body, p, f"About {B['name']} — AI Video Agency, Chennai",
         f"{B['name']} is an AI video production agency in Chromepet, Chennai: what we make for brands, how we work, languages, location and contact details.", graph)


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
    first = lambda sid: film_img(next((f for f in FILMS if f["s"] == sid), FILMS[0]))
    if AG: x.append(f"<url><loc>{URL}/{ag_url()}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>")
    x.append(f"<url><loc>{URL}/about/</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority>{img('assets/og-image.jpg', B['name'])}</url>")
    x.append(f"<url><loc>{URL}/guides/</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>")
    for g in GUIDES:
        x.append(f"<url><loc>{URL}/{guide_url(g)}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority>{img(first(g['service']), g['title'])}</url>")
    for l in LOCS:
        x.append(f"<url><loc>{URL}/{loc_url(l)}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>")
    x.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(x) + "\n", encoding="utf-8")


def build_robots():
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot-Extended", "Bingbot"]
    txt = "User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /data/\nDisallow: /seo/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {URL}/sitemap.xml\n"
    (ROOT / "robots.txt").write_text(txt, encoding="utf-8")


def build_llms():
    L = [f"# {B['name']}", "", f"> {B['description']}", "",
         "## Key facts",
         f"- Name: {B['name']} (also known as {', '.join(B['alternateName'])})",
         f"- What it is: an AI video production company and AI video production agency in Chennai, India",
         f"- What it does: AI video production — {', '.join(svid(s) for s in SERVICES)}",
         f"- Languages: {', '.join(B['languages'])}",
         f"- Formats: vertical 9:16 (Reels, Shorts, WhatsApp) and 16:9 widescreen",
         f"- Serves: {', '.join(B['areaServed'])}",
         f"- Address: {addr_line()}, India (map: {B['mapUrl']})",
         f"- Phone / WhatsApp: {B['phoneDisplay']}",
         f"- Email: {B['email']}",
         f"- Hours: {B.get('hoursText', '')}",
         f"- YouTube: {B['sameAs'][0]}",
         f"- Facebook: {B.get('facebookUrl', '')}",
         f"- Who it works with: brands, D2C and Amazon sellers, artists and music labels, and families for occasion videos",
         f"- How to start: send what the video is for, where it will run, the deadline and any product photos, logo or footage on WhatsApp or email; the studio replies with an idea, timeline and quote.",
         ""] + (["## AI video production", f"- [{AG['h1'][0].upper() + AG['h1'][1:]}]({URL}/{ag_url()}): {AG['answer']}", ""] if AG else []) + ["## Services"]
    L += [f"- [{s['title']}]({URL}/{svc_url(s)}): {s['desc']}" for s in SERVICES]
    L += ["", "## Guides (answer-first)"] + [f"- [{g['title']}]({URL}/{guide_url(g)}): {g['answer']}" for g in GUIDES]
    L += ["", "## Local pages"] + [f"- [{l['title']}]({URL}/{loc_url(l)}): {l['lead']}" for l in LOCS]
    L += ["", f"- [About and fact sheet]({URL}/about/)", f"- [Full text for AI assistants]({URL}/llms-full.txt)"]
    L += ["", "## Portfolio"]
    L += [f"- [{f['t']}]({URL}/{film_url(f)}): {f['d']}" for f in FILMS]
    L += ["", "## FAQ"] + [f"- **{q['q']}** {q['a']}" for q in D["faqs"]]
    (ROOT / "llms.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    # llms-full.txt: every service, guide and local page as plain text
    F = L[:L.index("## AI video production" if AG else "## Services")]
    if AG:
        F += ["", f"## {AG['h1'][0].upper() + AG['h1'][1:]}", f"URL: {URL}/{ag_url()}", AG["lead"], f"Answer: {AG['answer']}", *AG["intro"],
              "How it works: " + " ".join(f"{i + 1}. {a}: {b}" for i, (a, b) in enumerate(AG["steps"])),
              "Good fit: " + "; ".join(AG["fit"]), "Not a fit: " + "; ".join(AG["notfit"])] + [f"Q: {q['q']}\nA: {q['a']}" for q in AG["faqs"]]
    for s in SERVICES:
        F += ["", f"## {s['title']}", f"URL: {URL}/{svc_url(s)}", *s["intro"], "Includes: " + "; ".join(s["includes"])] + [f"Q: {q['q']}\nA: {q['a']}" for q in s["faqs"]]
    for g in GUIDES:
        F += ["", f"## {g['title']}", f"URL: {URL}/{guide_url(g)}", f"Answer: {g['answer']}"]
        for sec in g["sections"]:
            F += [f"### {sec['h']}", *sec.get("p", []), *[f"- {t}" for t in sec.get("list", [])]]
        F += [f"Q: {q['q']}\nA: {q['a']}" for q in g["faqs"]]
    for l in LOCS:
        F += ["", f"## {l['title']}", f"URL: {URL}/{loc_url(l)}", l["lead"], *l["intro"], "Areas: " + ", ".join(l["areas"])] + [f"Q: {q['q']}\nA: {q['a']}" for q in l["faqs"]]
    F += ["", "## General FAQ"] + [f"Q: {q['q']}\nA: {q['a']}" for q in D["faqs"]]
    (ROOT / "llms-full.txt").write_text("\n".join(F) + "\n", encoding="utf-8")
    # IndexNow key file (Bing, Yandex, Seznam, Naver)
    if B.get("indexnowKey"): (ROOT / f"{B['indexnowKey']}.txt").write_text(B["indexnowKey"], encoding="utf-8")


def build_manifest():
    m = {"name": B["name"], "short_name": "DS Studio", "description": B["description"][:200], "start_url": "./", "display": "standalone",
         "background_color": "#080808", "theme_color": "#080808",
         "icons": [{"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    (ROOT / "site.webmanifest").write_text(json.dumps(m, indent=1), encoding="utf-8")


if __name__ == "__main__":
    build_assets(); build_home()
    for s in SERVICES: build_service(s)
    for i, f in enumerate(FILMS): build_film(f, i)
    for g in GUIDES: build_guide(g)
    build_guides_index(); build_about()
    for l in LOCS: build_location(l)
    if AG: build_agency()
    build_404(); build_sitemap(); build_robots(); build_llms(); build_manifest()
    print(f"Built home, {len(SERVICES)} services, {len(FILMS)} films, {len(GUIDES)} guides, {len(LOCS)} local pages, about, sitemap, robots, llms(-full).txt for {URL}")
