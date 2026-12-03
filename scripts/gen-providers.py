#!/usr/bin/env python3
import json, re, html, os, sys

import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = str(ROOT / "site" / "providers")
SB = "https://udvbjvwavgrjwsziqtxl.supabase.co/storage/v1/object/public/previews/"

# Provider + game data pulled from Supabase (thumbnails table), regenerated with:
#   select provider, count(*), json_agg({n:name, i:id}) ...  — see git history.
data = json.load(open(ROOT / "scripts" / "providers-data.json", encoding="utf-8"))

# DB provider name -> (slug, display). Unlisted => slugify + verbatim display.
OV = {
 "PRAGMATIC": ("pragmatic-play", "Pragmatic Play"),
 "PlayTech": ("playtech", "Playtech"),
 "Play'n Go": ("playn-go", "Play'n GO"),
 "Hacksaw G.": ("hacksaw-gaming", "Hacksaw Gaming"),
 "BGAMING": ("bgaming", "BGaming"),
 "Relax": ("relax-gaming", "Relax Gaming"),
 "NETENT": ("netent", "NetEnt"),
 "Red Tiger": ("red-tiger", "Red Tiger"),
 "Endrophina": ("endorphina", "Endorphina"),
 "BetSoft Gaming": ("betsoft-gaming", "Betsoft Gaming"),
 "EGT Digital": ("egt-digital", "EGT Digital"),
 "3OAKS": ("3-oaks-gaming", "3 Oaks Gaming"),
 "Pragmatic Live": ("pragmatic-play-live", "Pragmatic Play Live"),
 "Big Time Gaming": ("big-time-gaming", "Big Time Gaming"),
 "Tada Gaming": ("tada-gaming", "Tada Gaming"),
 "TurboGames": ("turbo-games", "Turbo Games"),
 "Mancala": ("mancala-gaming", "Mancala Gaming"),
 "Blueprint": ("blueprint-gaming", "Blueprint Gaming"),
 "SA Gaming": ("sa-gaming", "SA Gaming"),
 "Shady Lady": ("shady-lady", "Shady Lady"),
 "Belatra Games": ("belatra-games", "Belatra Games"),
 "JILI gaming": ("jili-gaming", "JILI Gaming"),
 "KA Gaming": ("ka-gaming", "KA Gaming"),
 "PG Soft": ("pg-soft", "PG Soft"),
 "FC gaming": ("fc-gaming", "FC Gaming"),
 "Amigo gaming": ("amigo-gaming", "Amigo Gaming"),
 "Games Global": ("games-global", "Games Global"),
 "Amatic": ("amatic", "Amatic"),
 "Esoterica": ("esoterica", "Esoterica"),
 "Shady Lady": ("shady-lady", "Shady Lady"),
}

def slugify(s):
    s = s.lower().replace("&", " and ").replace("'", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s

def esc(s): return html.escape(str(s), quote=True)

HEAD_GTM = '<!-- Google Tag Manager --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-NM4N9BZD"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag(\'js\',new Date());</script><!-- End Google Tag Manager -->'
HEADER = '<header class="sh"><a class="sh-brand" href="/"><svg viewBox="0 0 47 43" width="26" height="24" fill="none" aria-hidden="true"><path d="M41.7042 4.77305V0H20.9914C17.7229 0 15.6381 1.04435 13.4141 2.98993L2.98993 13.2748C1.04435 15.4989 0 17.5837 0 20.8521V38.227H5.14824V43H25.8572C29.1257 43 31.2105 41.9557 33.4346 40.0101L43.8587 29.7252C45.8043 27.5011 46.8486 25.4124 46.8486 22.1479V4.77305H41.7042ZM38.5093 30.3479C38.5093 33.129 36.146 35.3531 33.3649 35.3531H8.34317V12.6521C8.34317 9.87101 10.7026 7.64694 13.4837 7.64694H38.5093V30.3479Z" fill="#FFF050"/></svg><b>thumbs.store</b></a><nav class="sh-nav"><a href="/providers">Providers</a><a href="/studio">Studio</a><a href="/aggregators">Aggregators</a><a href="/localized-thumbnails">Localized</a><a href="/blog">Blog</a><a class="sh-cta" href="https://app.thumbs.store/signup">Sign up</a></nav></header>'

# assign slug/display, keep order by cnt desc
provs = []
used = set()
for row in data:
    name = row["provider"]; cnt = row["cnt"]; games = row["games"] or []
    if name in OV:
        slug, disp = OV[name]
    else:
        slug, disp = slugify(name), name
    if slug in used:  # collision guard
        slug = slug + "-games"
    used.add(slug)
    provs.append({"name": name, "slug": slug, "disp": disp, "cnt": cnt, "games": games})

by_slug = {p["slug"]: p for p in provs}
N = len(provs)

def footer(related):
    cols = "".join(f'<a href="/providers/{esc(r["slug"])}">{esc(r["disp"])}</a>' for r in related[:9])
    return ('<footer class="sf"><div class="sf-cols"><div><b>Browse</b><a href="/providers">All providers</a>'
            + cols + '</div><div><b>Product</b><a href="/studio">Studio</a><a href="/aggregators">Aggregators</a>'
            '<a href="/casino-game-thumbnails-api">API</a><a href="/pricing">Pricing</a><a href="/roadmap">Roadmap</a>'
            '<a href="/blog">Blog</a><a href="/license">API license</a></div><div><b>Account</b>'
            '<a href="https://app.thumbs.store/login">Log in</a><a href="https://app.thumbs.store/signup">Sign up</a>'
            '<a href="https://cal.com/cubicle">Book a demo</a></div></div>'
            '<div class="sf-base"><span>© 2026 thumbs.store · By <a href="https://www.cubicle.design" target="_blank" rel="noopener">Cubicle</a></span>'
            '<span>Full-resolution thumbnails are available to signed-in customers.</span></div></footer>')

count = 0
def good_name(n):
    n = (n or "").strip()
    if len(n) < 2: return False
    if re.fullmatch(r"[0-9]+", n): return False          # pure numbers: "1", "3"
    if not re.search(r"[A-Za-z]", n): return False
    if re.match(r"^[0-9]", n) and " " not in n: return False  # "2riant3" junk, keep "10,000 Wonders"
    return True

for i, p in enumerate(provs):
    disp, slug, cnt = p["disp"], p["slug"], p["cnt"]
    games = [g for g in p["games"] if good_name(g["n"])]
    url = f"https://www.thumbs.store/providers/{slug}"
    grid = games[:30]
    more = games[30:42]
    top3 = [g["n"] for g in games[:3]]
    ogimg = SB + grid[0]["i"] + ".webp" if grid else ""
    desc = (f"Brand-accurate lobby thumbnails for {disp} games — "
            + ", ".join(top3) + " and more. One template, five sizes, original "
            f"logotypes, part of a 15,000+ game library.")
    title = f"{disp} Casino Game Thumbnails | thumbs.store"

    # related = rotating window of other providers
    related = [provs[(i + k) % N] for k in range(1, 13)]

    faq = [
        (f"How many {disp} thumbnails does thumbs.store have?",
         f"All {cnt:,} {disp} games in the catalogue are rendered, each in five sizes from one template, and new {disp} releases are added every two weeks."),
        (f"What sizes and formats do {disp} thumbnails come in?",
         "Every game is delivered in 3:4, 2:3, 47:66, 1:1 and 16:9 — as PNG, WebP or AVIF, over API and CDN."),
        (f"Can I match {disp} thumbnails to my own lobby style?",
         f"Yes. Your frame, colours, badges and logotype style apply to every {disp} game from one template — tune it once in the studio or over the API and the whole set follows."),
    ]
    faq_html = "".join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)

    ld = [
      {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":"https://www.thumbs.store/"},
        {"@type":"ListItem","position":2,"name":"Providers","item":"https://www.thumbs.store/providers"},
        {"@type":"ListItem","position":3,"name":disp,"item":url}]},
      {"@context":"https://schema.org","@type":"CollectionPage","name":f"{disp} game thumbnails","url":url,
       "description":f"{disp} casino game thumbnails, part of a 15,000+ game library rendered by the thumbs.store template.",
       "isPartOf":{"@type":"WebSite","name":"thumbs.store","url":"https://www.thumbs.store/"}},
      {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]},
    ]
    ldjson = json.dumps(ld, ensure_ascii=False)

    tiles = ""
    for g in grid:
        gi, gn = g["i"], g["n"]
        alt = f"{gn} by {disp} thumbnail"
        tiles += (f'<figure class="tile"><span class="tw"><img src="{SB}{esc(gi)}.webp" width="480" height="640" '
                  f'loading="lazy" decoding="async" draggable="false" '
                  f'onerror="this.closest(\'.tile\')?.classList.add(\'noimg\')" alt="{esc(alt)}" /></span>'
                  f'<figcaption>{esc(gn)}</figcaption></figure>')
    # locked teaser tile (only when there are more games than shown)
    if cnt > len(grid):
        tiles += ('<figure class="tile locked"><span class="tw"><span class="lockart" aria-hidden="true"></span>'
                  '<span class="lockbadge" aria-hidden="true">🔒</span></span>'
                  f'<figcaption>+{cnt-len(grid):,} more <span class="lk">Locked</span></figcaption></figure>')

    morelist = ""
    if more:
        morelist = ('<div class="subs rowh"><h2>More ' + esc(disp) + ' games</h2></div>'
                    '<div class="glist">' + "".join(f'<span>{esc(g["n"])}</span>' for g in more) + '</div>')

    chips = "".join(f'<a href="/providers/{esc(r["slug"])}">{esc(r["disp"])}</a>' for r in related)

    body = f'''<main><nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a><i>/</i><a href="/providers">Providers</a><i>/</i><span>{esc(disp)}</span></nav>
<section class="phead"><p class="eyebrow">{esc(disp)}</p><h1>{esc(disp)} thumbnails</h1>
<p class="lede">Every {esc(disp)} game, rendered on one template — brand-accurate in all five sizes, with original logotypes, badges and motion. Drop them straight into your lobby over API and CDN.</p>
<p class="lede"><strong>{cnt:,} {esc(disp)} games</strong> in the thumbs.store catalogue, each rendered in five sizes from a single template, with new releases added every two weeks.</p>
<div class="ctas"><a class="btn btn-y" href="https://app.thumbs.store/signup">Unlock the full set</a><a class="btn btn-o" href="/studio">Open one in the studio</a></div></section>
<div class="ggrid">{tiles}</div>
<section class="unlock"><p>🔒 The rest of the {esc(disp)} catalogue is available to signed-in customers.</p><a class="btn btn-y" href="https://app.thumbs.store/signup">Sign up to see them all</a></section>
{morelist}
<div class="subs rowh"><h2>Every {esc(disp)} game, on your template.</h2></div>
<div class="prose"><p>Every provider ships its own crops, sizes and styles, so a mixed lobby looks stitched together. thumbs.store re-renders the whole {esc(disp)} catalogue on <strong>your</strong> frame — your colours, corner radius, badge set and logotype treatment — so {esc(disp)} tiles sit beside every other studio as one product.</p>
<p>Pick a game in the studio, tune the template once, and the change flows to all {cnt:,} {esc(disp)} games at once. White, colour and text logotypes, NEW / HOT / Jackpot badges, promo frames and CSS or AI motion are all built in.</p></div>
<div class="subs rowh"><h2>Delivered over API and CDN.</h2></div>
<div class="prose"><p>One API call returns the right size, format and variant for any {esc(disp)} game — 3:4, 2:3, 47:66, 1:1 or 16:9, as PNG, WebP or AVIF, from the CDN. New {esc(disp)} releases are rendered and added every two weeks, finished, so your lobby is never waiting on placeholder art. See the <a href="/casino-game-thumbnails-api">API</a> and <a href="/pricing">pricing</a>.</p></div>
<div class="subs rowh"><h2>{esc(disp)} thumbnails — questions</h2></div>
<div class="faq">{faq_html}</div>
<section class="browse"><b>Browse other providers</b><div class="chips">{chips}<a href="/providers">All providers →</a></div></section>
</main>'''

    doc = (f'<!doctype html><html lang="en"><head><meta charset="UTF-8" />{HEAD_GTM}'
           f'<meta name="viewport" content="width=device-width, initial-scale=1" />'
           f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}" />'
           f'<link rel="canonical" href="{url}" /><meta name="theme-color" content="#000000" />'
           f'<link rel="preconnect" href="https://fonts.googleapis.com" /><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />'
           f'<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />'
           f'<link rel="stylesheet" href="/seo.css" /><link rel="icon" type="image/svg+xml" href="/favicon.svg" />'
           f'<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png" /><link rel="apple-touch-icon" href="/apple-touch-icon.png" />'
           f'<meta property="og:type" content="website" /><meta property="og:site_name" content="thumbs.store" />'
           f'<meta property="og:title" content="{esc(title)}" /><meta property="og:description" content="{esc(desc)}" />'
           f'<meta property="og:url" content="{url}" /><meta property="og:image" content="{esc(ogimg)}" />'
           f'<meta name="twitter:card" content="summary_large_image" /><meta name="twitter:title" content="{esc(title)}" />'
           f'<meta name="twitter:description" content="{esc(desc)}" /><meta name="twitter:image" content="{esc(ogimg)}" />'
           f'<script type="application/ld+json">{ldjson}</script></head><body>'
           f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-NM4N9BZD" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
           f'{HEADER}{body}{footer(related)}<script defer src="/crisp.js"></script></body></html>')

    open(os.path.join(OUT, slug + ".html"), "w").write(doc)
    count += 1

print(f"generated {count} provider pages into {OUT}")
