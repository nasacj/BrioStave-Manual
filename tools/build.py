#!/usr/bin/env python3
"""Build the manual: src/<lang>/*.html fragments -> docs/ (English, the default) and docs/zh/ (Chinese).

    python3 tools/build.py

A page is an HTML fragment whose first line is a comment with its title and one-line
summary:  <!-- title | summary -->
NAV below is the one list of pages. A page that exists in one language and not the
other is listed as "being written" in the language that lacks it, and the language
switch on such a page goes to the other language's home.

A picture of the app is written  <!-- shot: NAME | what it shows -->  and taken twice:
docs/img/<lang>/iphone/NAME.png and docs/img/<lang>/ipad/NAME.png. The page holds both,
and the iPhone / iPad switch in the header shows one; the words are the same for both.
A picture taken on one device only is shown for both, and listed by this script.
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "src"), os.path.join(ROOT, "docs")

APP = "BrioStave"

# (page, Chinese label, English label). The manual is Chinese until the app has an English interface.
NAV = [
    (("开始", "Start"), [("index", "首页", "Home")]),
    (("导入和浏览", "Import and browse"), [
        ("import", "导入乐谱", "Import a score"),
        ("browse", "浏览和播放", "Browse and play"),
        ("edit", "更正乐谱", "Correct a score"),
        ("fingering", "标指法", "Fingering")]),
    (("曲库", "Library"), [("library", "曲库", "Library")]),
    (("练琴", "Practise"), [("practise", "练琴", "Practise")]),
    (("录音", "Record"), [("record", "录音", "Record")]),
    (("笔记", "Notes"), [("notes", "笔记", "Notes")]),
    (("分享", "Share"), [("share", "分享", "Share")]),
    (("关于", "About"), [
        ("limits", "常见问题", "Questions"),
        ("privacy", "隐私政策", "Privacy policy"),
        ("credits", "致谢与授权", "Credits")]),
]


# The app's own icon, 128 px, from its asset catalogue.
LOGO = '<img src="{base}assets/icon.png" alt="" width="32" height="32">'


def flat(items):
    """A page and the pages under it, in reading order; each as (page, zh, en, depth)."""
    for item in items:
        yield item[0], item[1], item[2], 0
        for child in (item[3] if len(item) > 3 else []):
            yield child[0], child[1], child[2], 1

TEXT = {
    "zh": dict(lang="zh-Hans", site="使用手册", suffix=APP + " 使用手册", soon="编写中", prev="上一篇", next="下一篇",
               other="English", menu="目录", theme="切换深色或浅色", devices="截图用哪种设备", copy="复制", copied="已复制",
               footer=APP + " 使用手册 ·"
               " 内容随 App 更新。发现错误或有看不懂的地方，欢迎告诉作者。"),
    "en": dict(lang="en", site="Manual", suffix=APP + " Manual", soon="soon", prev="Previous", next="Next",
               other="中文", menu="Contents", theme="Light or dark", devices="Pictures from which device", copy="Copy", copied="Copied",
               footer=APP + " Manual ·"
               " updated with the app. If something is wrong or unclear, tell the author."),
}

TEMPLATE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {suffix}</title>
<meta name="description" content="{summary}">
<link rel="icon" type="image/png" href="{base}assets/icon.png">
<link rel="apple-touch-icon" href="{base}assets/icon.png">
<link rel="stylesheet" href="{base}assets/style.css?v={version}">
<script>window.MANUAL = {{copy: "{copy}", copied: "{copied}"}};</script>
<script src="{base}assets/site.js?v={version}"></script>
</head>
<body data-soon="{soon}">
<header class="top">
  <button class="iconbtn" id="menu" aria-label="{menu}">☰</button>
  <a class="brand" href="index.html">{logo}<span>{app} <small>{site}</small></span></a>
  <span class="spacer"></span>
{devices}  <a class="iconbtn langlink" href="{other_href}">{other}</a>
  <button class="iconbtn" id="theme" aria-label="{theme}">◐</button>
</header>
<div class="layout">
<nav class="side">
{nav}
</nav>
<main>
{body}
{pager}
<footer>{footer}</footer>
</main>
</div>
</body>
</html>
"""


def read(lang, name):
    path = os.path.join(SRC, lang, name + ".html")
    if not os.path.exists(path):
        return None
    text = open(path, encoding="utf-8").read()
    m = re.match(r"\s*<!--\s*(.*?)\s*\|\s*(.*?)\s*-->\s*", text, re.S)
    if not m:
        sys.exit(f"{lang}/{name}.html: the first line must be <!-- title | summary -->")
    return m.group(1), m.group(2), text[m.end():]


DEVICES = (("iphone", "iPhone"), ("ipad", "iPad"))
SHOT = re.compile(r"<!--\s*shot:\s*([\w-]+)\s*(?:\|\s*(.*?)\s*)?-->")


def size(path):
    """Width and height of a PNG, so that the page keeps its place while pictures load."""
    import struct
    with open(path, "rb") as f:
        return struct.unpack(">II", f.read(24)[16:24])


def shots(body, lang, base, missing):
    """Put the pictures in the places marked for them."""
    def one(m):
        name, says = m[1], html.escape(m[2] or "")
        have = {d: os.path.join(OUT, "img", lang, d, name + ".png") for d, _ in DEVICES}
        have = {d: p for d, p in have.items() if os.path.exists(p)}
        missing.extend(f"{name} ({label})" for d, label in DEVICES if d not in have)
        if not have:
            return m[0]
        images = []
        for d, path in have.items():
            w, h = size(path)
            only = f" only-{d}" if len(have) > 1 else ""
            images.append(f'<img class="shot on-{d}{only}" src="{base}img/{lang}/{d}/{name}.png" width="{w}" height="{h}" loading="lazy" alt="{says}">')
        caption = f"<figcaption>{says}</figcaption>" if says else ""
        return f'<figure class="app">{"".join(images)}{caption}</figure>'
    return SHOT.sub(one, body)


# The language served at the site's root; the other lives in its own folder.
ROOT = "en"


def version():
    """A short digest of the stylesheet and script, put on their addresses so that a
    browser holding yesterday's copy fetches the new one: without it a changed page
    arrived with the old stylesheet and the sidebar tree showed flat."""
    import hashlib
    h = hashlib.sha1()
    for name in ("style.css", "site.js"):
        h.update(open(os.path.join(OUT, "assets", name), "rb").read())
    return h.hexdigest()[:8]


def build(lang):
    t = TEXT[lang]
    other = "en" if lang == "zh" else "zh"
    column = 1 if lang == "zh" else 2
    names = [item[0] for _, items in NAV for item in flat(items)]
    pages = {name: read(lang, name) for name in names}
    others = {name: read(other, name) is not None for name in names}
    order = [name for name in names if pages[name]]
    out_dir = OUT if lang == ROOT else os.path.join(OUT, lang)
    os.makedirs(out_dir, exist_ok=True)
    base = "" if lang == ROOT else "../"
    missing = []
    # The switch is on every page of a language that has pictures of the app, so it stays in place from page to page.
    devices = ""
    if any(p and SHOT.search(p[2]) for p in pages.values()):
        devices = (f'  <div class="devices" role="group" aria-label="{t["devices"]}">'
                   + "".join(f'<button type="button" data-device="{d}">{label}</button>' for d, label in DEVICES) + "</div>\n")
    for name in order:
        title, summary, body = pages[name]
        nav = []
        for heading, items in NAV:
            nav.append(f"<h4>{html.escape(heading[column - 1])}</h4>")
            for item in flat(items):
                label = html.escape(item[column])
                classes = (["sub"] if item[3] else []) + (["soon"] if pages[item[0]] is None else [])
                if pages[item[0]] is None:
                    nav.append(f'<a class="{" ".join(classes)}">{label}</a>')
                else:
                    classes += ["on"] if item[0] == name else []
                    cls = f' class="{" ".join(classes)}"' if classes else ""
                    nav.append(f'<a{cls} href="{item[0]}.html">{label}</a>')
        i = order.index(name)
        pager = ['<div class="pager">']
        if i > 0:
            pager.append(f'<a href="{order[i-1]}.html"><small>{t["prev"]}</small>{html.escape(pages[order[i-1]][0])}</a>')
        if i + 1 < len(order):
            pager.append(f'<a class="next" href="{order[i+1]}.html"><small>{t["next"]}</small>{html.escape(pages[order[i+1]][0])}</a>')
        pager.append("</div>")
        target = name if others[name] else "index"
        other_href = (f"{other}/{target}.html" if lang == ROOT else f"../{target}.html")
        # Fragments name images and assets as on the root-language page.
        # A screenshot showing the app's own words is kept once per language, in
        # img/<lang>/; one with none (a map, a waterfall) is shared, in img/.
        body = re.sub(r'(src|poster)="img/([^"]+)"',
                      lambda m: f'{m[1]}="{base}img/{lang}/{m[2]}"'
                      if os.path.exists(os.path.join(OUT, "img", lang, m[2])) else f'{m[1]}="{base}img/{m[2]}"',
                      body)
        body = shots(body, lang, base, missing)
        body = body.replace('href="data/', f'href="{base}data/')
        page = TEMPLATE.format(app=APP, version=version(), title=html.escape(title), summary=html.escape(summary), logo=LOGO.format(base=base), base=base,
                               nav="\n".join(nav), body=body, pager="\n".join(pager), other_href=other_href, devices=devices,
                               **{k: t[k] for k in ("lang", "site", "suffix", "soon", "other", "menu", "theme",
                                                    "copy", "copied", "footer")})
        with open(os.path.join(out_dir, name + ".html"), "w", encoding="utf-8") as f:
            f.write(page)
    return len(order), sum(1 for p in pages.values() if p is None), missing


def main():
    for lang in ("zh", "en"):
        done, missing, pictures = build(lang)
        print(f"{lang}: built {done} pages; {missing} still to write; {len(pictures)} pictures still to take")
        for name in pictures:
            print("   ", name)


if __name__ == "__main__":
    main()
