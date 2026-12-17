#!/usr/bin/env python3
"""Build the LockPilot site pages from _src/*.html fragments.

Each fragment starts with a JSON block between <!--META and META--> giving
title, description, path, ct (campaign code), type (home|guide|index|plain),
and for guides: published, modified, breadcrumb name.

Run:  python3 _tools/build.py      (writes the .html files at the repo root)
Fill APP_ID, PT and GSC below once anh Vu has them, then rebuild.
Jekyll ignores folders that start with "_", so _src and _tools are not published.
"""
import json, re, html, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://lockpilot-app.github.io"
APP_NAME = "LockPilot: App Lock"
APP_ID = "6821534844"        # numeric App Store ID, e.g. 6740000000
PT = "129195868"                # provider token from App Store Connect campaign link
GSC = ""  # optional meta token; ownership is verified by googled8ae660351fd5485.html in the repo root
CONTACT = "lockapppilot@gmail.com"


def store_url(ct):
    return f"https://apps.apple.com/app/apple-store/id{APP_ID}?pt={PT}&ct={ct}&mt=8"


LOCK_SVG = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="15" fill="#FF6B35"/>'
            '<path d="M22 28v-5a10 10 0 0 1 20 0v5" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
            '<rect x="16" y="28" width="32" height="24" rx="6" fill="#fff"/><circle cx="32" cy="38" r="3.4" fill="#FF6B35"/>'
            '<rect x="30.4" y="39" width="3.2" height="7" rx="1.6" fill="#FF6B35"/></svg>')
APPLE_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M16.4 12.6c0-2.5 2-3.7 2.1-3.8-1.2-1.7-3-1.9-3.6-1.9-1.5-.2-3 .9-3.8.9-.8 0-2-.9-3.3-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.7-1-2.9-4.3zM13.9 5.3c.7-.9 1.2-2 1-3.2-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.1 1.2.1 2.3-.6 3.1-1.5z"/></svg>')


def head(meta):
    title = meta["title"]
    desc = meta["description"]
    url = SITE + meta["path"]
    ct = meta["ct"]
    extra = []
    if meta.get("type") == "home" and GSC:
        extra.append(f'<meta name="google-site-verification" content="{GSC}">')
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{'<link rel="canonical" href="' + url + '">' if not meta.get("noindex") else ''}
{robots}
<meta name="apple-itunes-app" content="app-id={APP_ID}, affiliate-data=pt={PT}&amp;ct={ct}">
<meta name="theme-color" content="#FF6B35">
<meta property="og:type" content="{'article' if meta.get('type') == 'guide' else 'website'}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="LockPilot">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon.svg">
<link rel="stylesheet" href="/assets/site.css">
{chr(10).join(extra)}
{jsonld(meta)}
</head>"""


def jsonld(meta):
    blocks = []
    url = SITE + meta["path"]
    if meta.get("type") == "home":
        blocks.append({
            "@context": "https://schema.org", "@type": "SoftwareApplication",
            "name": APP_NAME, "operatingSystem": "iOS", "applicationCategory": "UtilitiesApplication",
            "description": meta["description"], "url": url,
            "downloadUrl": f"https://apps.apple.com/app/id{APP_ID}",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "author": {"@type": "Person", "name": "Vu Dinh Long"},
        })
    if meta.get("type") in ("guide", "index"):
        crumbs = [("Home", SITE + "/"), ("Guides", SITE + "/guides/")]
        if meta.get("type") == "guide":
            crumbs.append((meta["crumb"], url))
        blocks.append({
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                                for i, (n, u) in enumerate(crumbs)],
        })
    if meta.get("type") == "guide":
        blocks.append({
            "@context": "https://schema.org", "@type": "Article",
            "headline": meta["h1"], "description": meta["description"],
            "datePublished": meta["published"], "dateModified": meta["modified"],
            "author": {"@type": "Person", "name": "Vu Dinh Long"},
            "publisher": {"@type": "Organization", "name": "LockPilot",
                          "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon.svg"}},
            "mainEntityOfPage": url,
        })
    return "\n".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + "</script>"
                     for b in blocks)


def header(current):
    def a(href, label, key, cls=""):
        cur = ' aria-current="page"' if key == current else ""
        c = f' class="{cls}"' if cls else ""
        return f'<a href="{href}"{cur}{c}>{label}</a>'
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
  <a class="brand" href="/">{LOCK_SVG}<span>LockPilot</span></a>
  <nav class="site-nav" aria-label="Main">
    {a('/guides/', 'Guides', 'guides')}
    {a('/support.html', 'Support', 'support', 'hide-sm')}
    <a class="btn btn-primary btn-sm" href="{{{{STORE}}}}">{APPLE_SVG}Get the app</a>
  </nav>
</div></header>
<main id="main">"""


def footer():
    year = datetime.date.today().year
    return f"""</main>
<footer class="site-footer"><div class="wrap">
  <div><strong>LockPilot</strong> · App lock for iPhone<br>© {year} Vu Dinh Long · <a href="mailto:{CONTACT}">{CONTACT}</a></div>
  <nav aria-label="Footer">
    <a href="/guides/">Guides</a><a href="/support.html">Support</a><a href="/privacy.html">Privacy Policy</a>
  </nav>
</div></footer>
</body>
</html>
"""


def build(src):
    text = src.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--META(.*?)META-->", text, re.S)
    meta = json.loads(m.group(1))
    body = text[m.end():]
    page = head(meta) + "\n" + header(meta.get("nav", "")) + "\n" + body.strip() + "\n" + footer()
    for tool in ("T1", "T2"):
        page = page.replace("{{" + tool + "}}", (ROOT / f"_tools/partials/{tool.lower()}.html").read_text(encoding="utf-8"))
    page = page.replace("{{STORE}}", store_url(meta["ct"]).replace("&", "&amp;"))
    page = page.replace("{{CT}}", meta["ct"])
    page = re.sub(r"\n\s*\n+", "\n", page)
    out = ROOT / meta["path"].lstrip("/")
    if meta["path"].endswith("/"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return meta


def main():
    metas = [build(p) for p in sorted((ROOT / "_src").rglob("*.html"))]
    # sitemap: generated pages (except noindex) + the existing support and privacy pages
    urls = [(SITE + m["path"], m.get("modified", m.get("lastmod"))) for m in metas if not m.get("noindex")]
    urls += [(SITE + "/support.html", None), (SITE + "/privacy.html", None)]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        lines.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"built {len(metas)} pages + sitemap.xml")


if __name__ == "__main__":
    main()
