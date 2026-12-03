#!/usr/bin/env python3
"""Build the site «Россия и Святая Гора Афон»: src/ru.html -> out/index.html"""
import re, html, json, pathlib
ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "out"
CSS = (ROOT / "base.css").read_text(encoding="utf-8")
JS = (ROOT / "base.js").read_text(encoding="utf-8")
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Prata&family=Ruslan+Display&family=PT+Serif:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">'
L = dict(title="Россия и Святая Гора Афон: тысяча лет духовных связей",
  h1="Россия и Святая Гора Афон", sub="Тысяча лет духовных связей: русские обители и иноки, государи и паломники, милостыня и дары, общие святыни и молитва",
  loc="Исторически-информационный сайт · документы и источники",
  desc="История связей России и Афона с XI века до наших дней: русские монастыри на Святой Горе, царская семья, паломничество, сбор милостыни, обмен святынями, совместные богослужения, документы и источники.",
  toc="Разделы", menu="Содержание", top="Наверх", prev="Назад", next="Далее", alt="Русский Свято-Пантелеимонов монастырь на Афоне")

SEARCH_JS = r"""
(function(){const box=document.querySelector('.search input'),out=document.querySelector('.hits');if(!box)return;
 const pages=[...document.querySelectorAll('main [data-pg]')].map(p=>({id:p.dataset.pg,t:(p.querySelector('h2,h3')||{}).textContent||'',x:p.textContent.replace(/\s+/g,' ')}));
 box.addEventListener('input',()=>{const q=box.value.trim().toLowerCase();out.innerHTML='';if(q.length<3)return;
  let n=0;for(const p of pages){const i=p.x.toLowerCase().indexOf(q);if(i<0)continue;
   const s=p.x.slice(Math.max(0,i-50),i+q.length+70);
   const li=document.createElement('li');li.innerHTML=`<a href="#${p.id}"><b></b><small></small></a>`;li.querySelector('b').textContent=p.t;li.querySelector('small').textContent='…'+s+'…';out.appendChild(li);if(++n>=12)break}
  if(!n)out.innerHTML='<li>Ничего не найдено</li>'});
 out.addEventListener('click',e=>{if(e.target.closest('a')){box.value='';out.innerHTML=''}});
})();
"""

def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

SLAV = ['а҃','в҃','г҃','д҃','є҃','ѕ҃','з҃','и҃','ѳ҃','і҃','а҃і','в҃і','г҃і','д҃і','є҃і','ѕ҃і','з҃і','и҃і']

def sidebar(body):
    out, cur, n = [], None, 0
    for m in re.finditer(r'<section id="(s\d+)">\s*<h2>(.*?)</h2>|<h3 id="([^"]+)">(.*?)</h3>', body, re.S):
        if m.group(1):
            if cur is not None: out.append("</ol></li>" if cur else "</li>")
            out.append(f'<li><a href="#{m.group(1)}" data-n="{SLAV[n]}">{html.escape(strip(m.group(2)))}</a>'); cur = False; n += 1
        else:
            if cur is False: out.append("<ol>"); cur = True
            out.append(f'<li><a href="#{m.group(3)}">{html.escape(strip(m.group(4)))}</a></li>')
    out.append("</ol></li>" if cur else "</li>")
    srch = '<div class="search"><input type="search" placeholder="Поиск по сайту…" aria-label="Поиск по сайту"><ul class="hits"></ul></div>'
    return f'<nav class="side" aria-label="{L["toc"]}"><details><summary>{L["menu"]}</summary>{srch}<ol>{"".join(out)}</ol></details></nav>'

def paginate(body):
    def one(m):
        sid, inner = m.group(1), m.group(2)
        if '<h3 id="' not in inner:
            return f'<section id="{sid}" data-pg="{sid}">{inner}</section>'
        parts = re.split(r'(?=<h3 id=")', inner)
        h2 = re.search(r'<h2>(.*?)</h2>', inner, re.S).group(1)
        crumb = f'<p class="crumb"><a href="#{sid}">{h2}</a></p>'
        out = [f'<div class="pg-intro" data-pg="{sid}">{parts[0]}</div>']
        for part in parts[1:]:
            hid = re.match(r'<h3 id="([^"]+)"', part).group(1)
            out.append(f'<div class="pg-sub" data-pg="{hid}">{crumb}{part}</div>')
        return f'<section id="{sid}">{"".join(out)}</section>'
    return re.sub(r'<section id="(s\d+)">(.*?)</section>', one, body, flags=re.S)

def page():
    body = (SRC / "ru.html").read_text(encoding="utf-8")
    for m in ("athos", "route"): body = body.replace(f"<!--MAP:{m}-->", '<div class="sc">' + (ROOT / "maps" / f"{m}.svg").read_text(encoding="utf-8") + "</div>")
    hero_map = (ROOT / "maps" / "hero.svg").read_text(encoding="utf-8")
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{L["title"]}</title>
<meta name="description" content="{html.escape(L["desc"])}">
<meta property="og:title" content="{html.escape(L["title"])}"><meta property="og:description" content="{html.escape(L["desc"])}">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">
{FONTS}
<style>{CSS}</style>
</head>
<body>
<header class="hero"><div class="hero-in">
<div class="txt"><div class="arms"><figure><img src="coa-russia.svg" width="91" height="100" alt="Герб Российской Федерации"><figcaption>Россия</figcaption></figure><figure><img src="flag-athos.svg" width="150" height="100" alt="Флаг Святой Горы Афон: чёрный двуглавый орёл на жёлтом поле" class="flag"><figcaption>Святая Гора</figcaption></figure></div><p class="mark">✠ Исторически-информационный сайт · документы и источники</p>
<h1>Россия <span>и Святая Гора</span></h1>
<p class="sub">{L["sub"]}</p><p class="loc">Тысяча лет: от акта 1016 года до наших дней</p></div>
{hero_map}
</div></header>
<div class="layout">
{sidebar(body)}
<main data-prev="{L["prev"]}" data-next="{L["next"]}">
{paginate(body)}
</main>
</div>
<footer><div class="seal">Россия и Афонъ</div><p>Неофициальный исторически-информационный сайт о связях России и Святой Горы Афон. Все факты сопровождаются ссылками на источники.</p><p><a href="#" class="totop">{L["top"]} ↑</a></p></footer>
<script>{JS}{SEARCH_JS}</script>
</body>
</html>
"""
OUT.mkdir(exist_ok=True)
(OUT / "index.html").write_text(page(), encoding="utf-8")
import shutil
for f in ("favicon.svg", "apple-touch-icon.png", "coa-russia.svg", "emblem-athos.svg", "flag-athos.svg"): shutil.copy(ROOT / f, OUT / f)
print("built index.html")
