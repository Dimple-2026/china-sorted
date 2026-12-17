#!/usr/bin/env python3
"""China Sorted static site generator.
Reads content/*.json, renders static HTML into dist/. No third-party dependencies.
Interactive tool logic lives in static/js/app.js and reads embedded JSON.
"""
import json, os, shutil, html
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
TOOLS = os.path.join(CONTENT, "tools")
GUIDES = os.path.join(CONTENT, "guides")
DAILY = os.path.join(CONTENT, "daily")
STATIC = os.path.join(ROOT, "static")
DIST = os.path.join(ROOT, "dist")

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def e(s):
    return html.escape(str(s), quote=True)

def load_dir(path):
    """Load every JSON in a content subdirectory; tolerate a missing directory."""
    if not os.path.isdir(path):
        return []
    return [load_json(os.path.join(path, fn)) for fn in sorted(os.listdir(path)) if fn.endswith(".json")]

site = load_json(os.path.join(CONTENT, "site.json"))
tools = load_dir(TOOLS)
guides = load_dir(GUIDES)
guides.sort(key=lambda g: g.get("date", ""), reverse=True)
daily = load_dir(DAILY)
daily.sort(key=lambda d: d.get("date", ""), reverse=True)
BASE = site["url"].rstrip("/")

def header():
    nav = "".join(f'<a href="{e(n["href"])}">{e(n["label"])}</a>' for n in site["nav"])
    return f'''<header class="site-header"><div class="wrap">
  <a class="brand" href="/">
    <span class="brand-en">{e(site["name_en"])}</span>
    <span class="brand-zh">{e(site["name_zh"])}</span>
  </a>
  <nav class="site-nav">{nav}</nav>
</div></header>'''

def footer():
    links = "".join(f'<a href="{e(n["href"])}">{e(n["label"])}</a>' for n in site["nav"])
    return f'''<footer class="site-footer"><div class="wrap">
  <div>
    <div class="brand-en">{e(site["name_en"])}</div>
    <div class="brand-zh-sm">{e(site["name_zh"])}</div>
  </div>
  <div class="footer-links">{links}</div>
  <div class="footer-note">{e(site["description"])}<br>Policy data verified {e(max(t.get("updated","") for t in tools))}. Always confirm with official sources before travel.<br>&copy; {datetime.now().year} {e(site["author"])}.</div>
</div></footer>'''

def page(title, description, body, ld=None, canonical=None, og_image=""):
    ld_tag = ""
    if ld:
        ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    og = f'<meta property="og:image" content="{e(og_image)}">' if og_image else ""
    canon = canonical or BASE + "/"
    return f'''<!DOCTYPE html>
<html lang="{e(site["lang"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} — {e(site["name_en"])}</title>
<meta name="description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)} — {e(site["name_en"])}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canon)}">
{og}
<link rel="canonical" href="{e(canon)}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🧭</text></svg>">
<link rel="stylesheet" href="/static/css/style.css">
{ld_tag}
</head>
<body>
{header()}
{body}
{footer()}
<script src="/static/js/app.js"></script>
</body>
</html>'''

def tool_card(t):
    return f'''<a class="tool-card" href="/tools/{e(t["id"])}/">
  <div class="tool-icon">{e(t["icon"])}</div>
  <div class="tool-title">{e(t["title"])}</div>
  <div class="tool-title-zh">{e(t["title_zh"])}</div>
  <p>{e(t["summary"])}</p>
  <div class="tool-cta">Open tool →</div>
</a>'''

def guide_card(g):
    return f'''<a class="guide-card" href="/guides/{e(g["slug"])}/">
  <div class="guide-eyebrow">GUIDE · {e(g["read_time"])} MIN READ</div>
  <h3>{e(g["title"])}</h3>
  <div class="guide-zh">{e(g["title_zh"])}</div>
  <p>{e(g["excerpt"])}</p>
</a>'''

# ---------- daily tip ----------
def daily_feature():
    """One 'Today's Sorted' block for the home page, driven by the newest daily JSON."""
    if not daily:
        return ""
    d = daily[0]
    tip_zh = f'<p class="daily-tip-zh">{e(d["tip_zh"])}</p>' if d.get("tip_zh") else ""
    return f'''<section class="section daily-section"><div class="wrap">
  <div class="section-head"><h2>Today's Sorted</h2><span class="zh">今日一句</span><a href="/daily/">All daily tips →</a></div>
  <div class="daily-feature">
    <div class="daily-meta">{e(d["date"])} · {e(d["scene"])} · {e(d["scene_zh"])}</div>
    <div class="daily-zh">{e(d["zh"])}</div>
    <div class="daily-pinyin">{e(d["pinyin"])}</div>
    <div class="daily-en">{e(d["en"])}</div>
    <p class="daily-tip">{e(d["tip"])}</p>
    {tip_zh}
  </div>
</div></section>'''

def daily_item(d):
    return f'''<article class="daily-item">
  <div class="daily-date">{e(d["date"])} · {e(d["scene"])} · {e(d["scene_zh"])}</div>
  <div class="daily-item-zh">{e(d["zh"])}</div>
  <div class="daily-item-pinyin">{e(d["pinyin"])}</div>
  <div class="daily-item-en">{e(d["en"])}</div>
  <p>{e(d["tip"])}</p>
</article>'''

# ---------- home ----------
def build_home():
    tool_cards = "".join(tool_card(t) for t in tools)
    guide_cards = "".join(guide_card(g) for g in guides[:4])
    ld = {
        "@context": "https://schema.org", "@type": "WebSite",
        "name": site["name_en"], "alternateName": site["name_zh"],
        "description": site["description"], "url": BASE, "inLanguage": "en"
    }
    body = f'''<main>
<section class="hero"><div class="wrap">
  <div class="hero-eyebrow">A practical toolkit for China</div>
  <h1>China, <em>sorted</em>.</h1>
  <div class="hero-zh">中国通关 · 出发前都搞定</div>
  <p class="hero-sub">{e(site["tagline_en"])} Visa rules, payments, budgets and the exact Chinese words to use — in tools you can actually use, not articles you have to dig through.</p>
  <a class="hero-btn" href="#tools">Explore the tools ↓</a>
</div></section>

{daily_feature()}

<section class="section" id="tools"><div class="wrap">
  <div class="section-head"><h2>The Tools</h2><span class="zh">实用工具</span></div>
  <div class="tool-grid">{tool_cards}</div>
</div></section>

<section class="section" style="background:var(--paper-deep)"><div class="wrap">
  <div class="section-head"><h2>Read Before You Go</h2><span class="zh">出行前必读</span><a href="/guides/">All guides →</a></div>
  <div class="guide-grid">{guide_cards}</div>
</div></section>

<section class="disclaimer"><div class="narrow">
  <p><strong>Plain talk, current facts.</strong> Policies and fees change. Every tool shows when its data was last verified and links to the official source. When in doubt, confirm with the airline or the National Immigration Administration before you fly.</p>
</div></section>
</main>'''
    return page("Everything you need before you land in China", site["description"], body, ld)

# ---------- tools index ----------
def build_tools_index():
    cards = "".join(tool_card(t) for t in tools)
    body = f'''<main><div class="wrap">
  <div class="page-head"><h1>Tools</h1><div class="zh">实用工具</div><p>Five small tools that solve the five biggest first-timer headaches: entry, payment, budget, language and food.</p></div>
  <div class="tool-grid">{cards}</div>
</div></main>'''
    return page("China travel tools", "Visa checker, payment setup, budget calculator, phrase card and dietary card for China travel.", body, canonical=BASE + "/tools/")

# ---------- individual tool ----------
def tool_body(t):
    tid = t["id"]
    data_json = json.dumps(t, ensure_ascii=False).replace("</", "<\\/")
    # visa tool
    if tid == "visa-free":
        inner = '''<div class="tool-panel">
  <div class="form-row">
    <label>Your nationality</label>
    <select id="visa-country"></select>
  </div>
  <div class="form-row two">
    <div><label>Entry date into China</label><input type="date" id="visa-entry"></div>
    <div><label>Planned exit date</label><input type="date" id="visa-exit"></div>
  </div>
  <button class="btn" id="visa-check">Check my eligibility</button>
  <div id="visa-result" class="result" aria-live="polite"></div>
  <div class="policy-facts" id="visa-facts"></div>
</div>'''
    elif tid == "payment-setup":
        inner = '''<div class="tool-panel">
  <p class="tool-intro">Tick off each step as you go. Your progress saves in this browser.</p>
  <div class="check-cols" id="pay-checks"></div>
  <div class="result" id="pay-result" aria-live="polite"></div>
  <div class="info-box" id="pay-fees"></div>
</div>'''
    elif tid == "budget":
        inner = '''<div class="tool-panel">
  <div class="form-row two">
    <div><label>City type</label><select id="budget-tier"></select></div>
    <div><label>Travel style</label><select id="budget-style"></select></div>
  </div>
  <div class="form-row two">
    <div><label>Number of days</label><input type="number" id="budget-days" value="7" min="1" max="60"></div>
    <div><label>Travellers</label><input type="number" id="budget-people" value="1" min="1" max="10"></div>
  </div>
  <button class="btn" id="budget-check">Estimate my budget</button>
  <div id="budget-result" class="result" aria-live="polite"></div>
  <p class="tool-note" id="budget-note"></p>
</div>'''
    elif tid == "phrasebook":
        inner = '''<div class="tool-panel">
  <p class="tool-intro">Tap a phrase to hear it spoken aloud. Show the Chinese text to staff if pronunciation doesn't land.</p>
  <div class="phrase-tabs" id="phrase-tabs"></div>
  <div id="phrase-list"></div>
  <p class="tool-note">🔊 Uses your device's Chinese voice. If nothing plays, check your device volume or try Chrome / Safari.</p>
</div>'''
    elif tid == "dietary-card":
        inner = '''<div class="tool-panel">
  <p class="tool-intro">Select what applies to you, then show or print the card at the restaurant.</p>
  <div class="diet-options" id="diet-options"></div>
  <div class="diet-card" id="diet-card"></div>
  <button class="btn" id="diet-print">Print card</button>
</div>'''
    else:
        inner = ""
    return f'''<main><div class="wrap">
  <div class="page-head"><div class="tool-big-icon">{e(t["icon"])}</div><h1>{e(t["title"])}</h1><div class="zh">{e(t["title_zh"])}</div><p>{e(t["summary_zh"])}</p></div>
  {inner}
  <div class="source-line">Data last verified {e(t["updated"])} · <a href="{e(t.get("source_url", "#"))}" target="_blank" rel="noopener">{e(t.get("source", "Official source"))}</a></div>
</div></main>
<script id="tool-data" type="application/json">{data_json}</script>'''

def build_tool(t):
    ld = {
        "@context": "https://schema.org", "@type": "WebApplication",
        "name": t["title"], "description": t["summary"],
        "applicationCategory": "TravelApplication",
        "operatingSystem": "Web browser", "inLanguage": "en",
        "url": BASE + "/tools/" + t["id"] + "/"
    }
    return page(t["title"], t["summary"], tool_body(t), ld, BASE + "/tools/" + t["id"] + "/")

# ---------- guides index ----------
def build_guides_index():
    cards = "".join(guide_card(g) for g in guides)
    body = f'''<main><div class="wrap">
  <div class="page-head"><h1>Guides</h1><div class="zh">出行指南</div><p>Clear, current answers to the questions every first-time visitor to China has.</p></div>
  <div class="guide-grid">{cards}</div>
</div></main>'''
    return page("China travel guides", "Practical, up-to-date guides for first-time visitors to China.", body, canonical=BASE + "/guides/")

# ---------- individual guide ----------
def build_guide(g):
    paras = "".join(f"<p>{e(p)}</p>" for p in g["body"])
    faq_items = "".join(
        f'<details class="faq-item"><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>'
        for f in g["faq"]
    )
    ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["q"],
             "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in g["faq"]
        ],
        "dateModified": g.get("updated", g["date"])
    }
    article_ld = {
        "@context": "https://schema.org", "@type": "Article",
        "headline": g["title"], "description": g["excerpt"],
        "datePublished": g["date"], "dateModified": g.get("updated", g["date"]),
        "author": {"@type": "Organization", "name": site["author"]},
        "publisher": {"@type": "Organization", "name": site["name_en"]},
        "mainEntityOfPage": BASE + "/guides/" + g["slug"] + "/", "inLanguage": "en"
    }
    combined = {"@context": "https://schema.org", "@graph": [article_ld, ld]}
    body = f'''<main><article>
  <div class="article-header"><div class="narrow">
    <div class="eyebrow">GUIDE · {e(g["read_time"])} MIN READ · UPDATED {e(g.get("updated", g["date"]))}</div>
    <h1>{e(g["title"])}</h1>
    <div class="guide-zh-lg">{e(g["title_zh"])}</div>
  </div></div>
  <div class="article-body"><div class="narrow">
    <p class="lead">{e(g["excerpt"])}</p>
    {paras}
    <h2>Quick answers</h2>
    <div class="faq">{faq_items}</div>
    <div class="guide-cta"><div>Ready to sort it out?</div><a class="hero-btn" href="/tools/">Use the tools →</a></div>
  </div></div>
</article></main>'''
    return page(g["title"], g["excerpt"], body, combined, BASE + "/guides/" + g["slug"] + "/")

# ---------- daily archive ----------
def build_daily_index():
    items = "".join(daily_item(d) for d in daily)
    body = f'''<main><div class="wrap">
  <div class="page-head"><h1>Daily Tips</h1><div class="zh">今日一句</div><p>One small, useful thing about China every day — a Chinese line you can actually show someone, plus the context that makes it work.</p></div>
  <div class="daily-list">{items}</div>
</div></main>'''
    return page("Daily China tips", "A new practical Chinese phrase and everyday tip for visitors to China, every day.", body, canonical=BASE + "/daily/")

# ---------- about ----------
def build_about():
    intro = "China Sorted is a small, practical toolkit for people visiting China for the first time."
    body = f'''<main><div class="narrow">
  <div class="page-head" style="padding-left:0;padding-right:0"><h1>About</h1><div class="zh">关于我们</div></div>
  <div class="about-prose">
    <p>{e(intro)} Getting into China and getting around it shouldn't require reading fifty scattered blog posts. We built the tools we wished existed when planning a first trip.</p>
    <h2>Facts over fluff</h2>
    <p>Visa rules, payment fees and daily costs change. Every tool shows when its data was last verified and links to the official source. We'd rather be accurate and boring than vague and exciting.</p>
    <h2>Built for real situations</h2>
    <p>No generic travel advice. Just: can I enter, can I pay, what will it cost, and what do I say to the person in front of me.</p>
    <h2>Part of the In Frame family</h2>
    <p>China Sorted is the practical companion to Frame China — our editorial window into everyday life in China. Sort the logistics here, then head to Frame China to see what you're going to.</p>
  </div>
</div></main>'''
    return page("About", intro, body, canonical=BASE + "/about/")

# ---------- sitemap / robots ----------
def build_sitemap():
    last = max([g["date"] for g in guides] + [t.get("updated", "") for t in tools] + [d["date"] for d in daily])
    urls = [(BASE + "/", last, "1.0")]
    for t in tools:
        urls.append((BASE + "/tools/" + t["id"] + "/", t.get("updated", last), "0.8"))
    for g in guides:
        urls.append((BASE + "/guides/" + g["slug"] + "/", g.get("updated", g["date"]), "0.7"))
    for n in site["nav"]:
        urls.append((BASE + n["href"], last, "0.5"))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, d, pri in urls:
        lines.append(f"  <url><loc>{e(loc)}</loc><lastmod>{d}</lastmod><priority>{pri}</priority></url>")
    lines.append("</urlset>")
    return "\n".join(lines)

def build_robots():
    return f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n"

# ---------- write ----------
def write(path, content):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def copy_static(src, dst):
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        s, d = os.path.join(src, name), os.path.join(dst, name)
        if os.path.isdir(s):
            copy_static(s, d)
        else:
            shutil.copy2(s, d)

def main():
    os.makedirs(DIST, exist_ok=True)
    if os.path.exists(STATIC):
        copy_static(STATIC, os.path.join(DIST, "static"))
    # Owner-verification files (e.g. googleXXXX.html) dropped into
    # content/verification/ are copied to the site root on every build.
    verify_dir = os.path.join(CONTENT, "verification")
    if os.path.isdir(verify_dir):
        for name in sorted(os.listdir(verify_dir)):
            src = os.path.join(verify_dir, name)
            if os.path.isfile(src) and not name.startswith("."):
                shutil.copy2(src, os.path.join(DIST, name))
    write("index.html", build_home())
    write("tools/index.html", build_tools_index())
    write("guides/index.html", build_guides_index())
    write("daily/index.html", build_daily_index())
    write("about/index.html", build_about())
    for t in tools:
        write(f'tools/{t["id"]}/index.html', build_tool(t))
    for g in guides:
        write(f'guides/{g["slug"]}/index.html', build_guide(g))
    write("sitemap.xml", build_sitemap())
    write("robots.txt", build_robots())
    print(f"Built {len(tools)} tools + {len(guides)} guides + {len(daily)} daily tips -> {DIST}")

if __name__ == "__main__":
    main()
