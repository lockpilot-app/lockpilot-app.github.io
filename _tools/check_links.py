#!/usr/bin/env python3
"""Pre-publish checks for the LockPilot site. Run before every publish:

    python3 _tools/check_links.py            # internal checks only
    python3 _tools/check_links.py --external # also request external links

Checks: broken internal links and #anchors, sitemap entries, title < 60 chars,
meta description 140-155 chars (guides), one <h1>, canonical, JSON-LD parses,
Smart App Banner and App Store links carry this page's ct code, images have
width/height, and no TODO placeholders are left. Exit code 1 if anything fails.
"""
import sys, re, json, pathlib, html, urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://lockpilot-app.github.io"
SKIP = {"privacy.html", "support.html"}  # kept unchanged on purpose
SKIP_PREFIX = ("google",)  # Search Console verification files


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.ids = set(); s.h1 = 0; s.meta = {}; s.canon = None
        s.ld = []; s._ld = False; s.imgs = []; s._title = False; s.title = ""
    def handle_starttag(s, t, a):
        a = dict(a)
        if "id" in a: s.ids.add(a["id"])
        if t == "a" and "href" in a: s.links.append(a["href"])
        if t in ("link", "script") and (a.get("href") or a.get("src")) and a.get("rel") != "canonical":
            s.links.append(a.get("href") or a.get("src"))
        if t == "link" and a.get("rel") == "canonical": s.canon = a.get("href")
        if t == "meta": s.meta[a.get("name") or a.get("property")] = a.get("content", "")
        if t == "h1": s.h1 += 1
        if t == "script" and a.get("type") == "application/ld+json": s._ld = True; s.ld.append("")
        if t == "img": s.imgs.append(a)
        if t == "title": s._title = True
    def handle_endtag(s, t):
        if t == "script": s._ld = False
        if t == "title": s._title = False
    def handle_data(s, d):
        if s._ld: s.ld[-1] += d
        if s._title: s.title += d


def url_to_file(u):
    p = u.split("#")[0].split("?")[0]
    f = ROOT / p.lstrip("/")
    return f / "index.html" if (p.endswith("/") or f.is_dir()) else f


def main():
    ext = "--external" in sys.argv
    errs, warns, externals = [], [], set()
    pages = {}
    for f in sorted(ROOT.rglob("*.html")):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(("_", ".") + SKIP_PREFIX) or rel in SKIP: continue
        p = P(); p.feed(f.read_text(encoding="utf-8")); pages[f] = p
    for f, p in pages.items():
        rel = f.relative_to(ROOT).as_posix()
        src = f.read_text(encoding="utf-8")
        E = lambda m: errs.append(f"{rel}: {m}")
        if "TODO" in src: E(f"{src.count('TODO')} TODO placeholder(s) left (App ID, pt, Search Console or screenshots)")
        if p.h1 != 1: E(f"{p.h1} <h1> tags (want 1)")
        if len(p.title) >= 60: E(f"title is {len(p.title)} chars (want < 60): {p.title}")
        noindex = "noindex" in (p.meta.get("robots") or "")
        if not noindex and not p.canon: E("no canonical")
        d = p.meta.get("description", "")
        if rel.startswith("guides/") and rel != "guides/index.html" and not 140 <= len(d) <= 155:
            E(f"meta description is {len(d)} chars (want 140-155)")
        for j in p.ld:
            try: json.loads(j)
            except Exception as e: E(f"JSON-LD does not parse: {e}")
        banner = p.meta.get("apple-itunes-app", "")
        m = re.search(r"ct=([\w-]+)", banner)
        ct = m.group(1) if m else None
        if not ct: E("Smart App Banner missing or without ct")
        for img in p.imgs:
            if not (img.get("width") and img.get("height")): E(f"image without width/height: {img.get('src')}")
        for u in p.links:
            u = html.unescape(u)
            if u.startswith(("mailto:", "tel:", "javascript:")): continue
            if "apps.apple.com" in u:
                if ct and f"ct={ct}" not in u: E(f"App Store link has wrong ct (want {ct}): {u}")
                continue
            if u.startswith("http"):
                if u.startswith(SITE): u = u[len(SITE):] or "/"
                else: externals.add(u); continue
            if u.startswith("#"):
                if u[1:] and u[1:] not in p.ids: E(f"missing anchor {u}")
                continue
            target = url_to_file(u if u.startswith("/") else "/" + (f.parent / u).relative_to(ROOT).as_posix())
            if not target.exists(): E(f"broken link {u}"); continue
            if "#" in u and target in pages:
                a = u.split("#", 1)[1]
                if a and a not in pages[target].ids: E(f"missing anchor {u}")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for loc in re.findall(r"<loc>(.*?)</loc>", sm):
        if not url_to_file(loc[len(SITE):] or "/").exists(): errs.append(f"sitemap.xml: missing page {loc}")
    for keep in ("app-ads.txt", "privacy.html", "support.html", "robots.txt", "404.html"):
        if not (ROOT / keep).exists(): errs.append(f"missing {keep}")
    if ext:
        for u in sorted(externals):
            try:
                r = urllib.request.Request(u, method="GET", headers={"User-Agent": "Mozilla/5.0 link-check"})
                code = urllib.request.urlopen(r, timeout=15).status
                if code >= 400: errs.append(f"external {code}: {u}")
            except Exception as e:
                warns.append(f"external not reachable ({e.__class__.__name__}): {u}")
    else:
        warns.append(f"{len(externals)} external links not checked (use --external)")
    for w in warns: print("WARN ", w)
    for e in errs: print("FAIL ", e)
    print(f"{len(pages)} pages checked, {len(errs)} problem(s)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
