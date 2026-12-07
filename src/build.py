#!/usr/bin/env python3
"""Build the site «Россия и Святая Гора Афон»: src/{ru,el,en}.html -> out/{index,el,en}.html"""
import re, html, json, pathlib
ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "out"
CSS = (ROOT / "base.css").read_text(encoding="utf-8")
JS = (ROOT / "base.js").read_text(encoding="utf-8")
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Prata&family=Ruslan+Display&family=PT+Serif:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">'
FONTS_EL = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Display:wght@400&family=Noto+Serif:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">'
LANGS = {
 "ru": dict(file="index.html", name="Русский",
  title="Россия и Святая Гора Афон: тысяча лет духовных связей",
  h1="Россия <span>и Святая Гора</span>", sub="Тысяча лет духовных связей: русские обители и иноки, государи и паломники, милостыня и дары, общие святыни и молитва",
  mark="✠ Исторически-информационный сайт · документы и источники", loc="Тысяча лет: от акта 1016 года до наших дней",
  desc="История связей России и Афона с XI века до наших дней: русские монастыри на Святой Горе, царская семья, паломничество, сбор милостыни, обмен святынями, совместные богослужения, документы и источники.",
  toc="Разделы", menu="Содержание", top="Наверх", prev="Назад", next="Далее", search="Поиск по сайту…", searchl="Поиск по сайту", none="Ничего не найдено",
  coa="Герб Российской Федерации", coac="Россия", flag="Флаг Святой Горы Афон: чёрный двуглавый орёл на жёлтом поле", flagc="Святая Гора",
  src="Источники", seal="Россия и Афонъ", foot="Неофициальный исторически-информационный сайт о связях России и Святой Горы Афон. Все факты сопровождаются ссылками на источники."),
 "el": dict(file="el.html", name="Ελληνικά",
  title="Η Ρωσία και το Άγιον Όρος: χίλια χρόνια πνευματικών δεσμών",
  h1="Η Ρωσία <span>και το Άγιον Όρος</span>", sub="Χίλια χρόνια πνευματικών δεσμών: ρωσικές μονές και μοναχοί, ηγεμόνες και προσκυνητές, ελέη και δώρα, κοινά ιερά κειμήλια και κοινή προσευχή",
  mark="✠ Ιστορικός και ενημερωτικός ιστότοπος · έγγραφα και πηγές", loc="Χίλια χρόνια: από το έγγραφο του 1016 έως σήμερα",
  desc="Η ιστορία των δεσμών της Ρωσίας με τον Άθωνα από τον 11ο αιώνα έως σήμερα: ρωσικές μονές στο Άγιον Όρος, η αυτοκρατορική οικογένεια, προσκυνήματα, ελέη, ανταλλαγή κειμηλίων, κοινές ακολουθίες, έγγραφα και πηγές.",
  toc="Ενότητες", menu="Περιεχόμενα", top="Αρχή", prev="Πίσω", next="Επόμενο", search="Αναζήτηση…", searchl="Αναζήτηση στον ιστότοπο", none="Δεν βρέθηκε τίποτα",
  coa="Εθνόσημο της Ρωσικής Ομοσπονδίας", coac="Ρωσία", flag="Σημαία του Αγίου Όρους: μαύρος δικέφαλος αετός σε κίτρινο πεδίο", flagc="Άγιον Όρος",
  src="Πηγές", seal="Ρωσία και Άθως", foot="Ανεπίσημος ιστορικός και ενημερωτικός ιστότοπος για τους δεσμούς της Ρωσίας με το Άγιον Όρος. Όλα τα στοιχεία συνοδεύονται από παραπομπές σε πηγές."),
 "en": dict(file="en.html", name="English",
  title="Russia and the Holy Mountain of Athos: a thousand years of spiritual ties",
  h1="Russia <span>and the Holy Mountain</span>", sub="A thousand years of spiritual ties: Russian monasteries and monks, rulers and pilgrims, alms and gifts, shared relics and shared prayer",
  mark="✠ A historical reference site · documents and sources", loc="A thousand years: from the deed of 1016 to the present",
  desc="The history of the ties between Russia and Mount Athos from the 11th century to the present: Russian monasteries on the Holy Mountain, the imperial family, pilgrimage, alms, the exchange of relics, joint services, documents and sources.",
  toc="Sections", menu="Contents", top="Top", prev="Back", next="Next", search="Search the site…", searchl="Search the site", none="Nothing found",
  coa="Coat of arms of the Russian Federation", coac="Russia", flag="Flag of the Holy Mountain of Athos: a black double-headed eagle on a yellow field", flagc="Holy Mountain",
  src="Sources", seal="Russia and Athos", foot="An unofficial historical reference site on the ties between Russia and the Holy Mountain of Athos. Every fact is linked to its sources."),
}
MAPT = {
 "el": {"Свято-Пантелеймонов монастырь":"Μονή Αγίου Παντελεήμονος","Старый Руссик":"Παλαιό Ρωσικό","Ксилургу":"Ξυλουργού","Андреевский скит (Серай)":"Σκήτη Αγ. Ανδρέα (Σεράι)","Ильинский скит":"Σκήτη Προφ. Ηλία",
  "Хиландар":"Χιλανδαρίου","Ватопед":"Βατοπαιδίου","Зограф":"Ζωγράφου","Пантократор":"Παντοκράτορος","Дафни":"Δάφνη","Карея":"Καρυές","Великая Лавра":"Μεγίστη Λαύρα","Уранополис":"Ουρανούπολη",
  "гора Афон, 2033 м":"Όρος Άθως, 2033 μ","Сингитский залив":"Σιγγιτικός κόλπος","Эгейское море":"Αιγαίο Πέλαγος","Москва":"Μόσχα","Санкт-Петербург":"Αγία Πετρούπολη","Константинополь":"Κωνσταντινούπολη",
  "Салоники":"Θεσσαλονίκη","Афон":"Άθως","Новый Афон":"Νέος Άθως","Чёрное море":"Μαύρη Θάλασσα","Эгейское":"Αιγαίο","XIX в.":"19ος αι.",
  "Карта Святой Горы Афон с русскими обителями":"Χάρτης του Αγίου Όρους με τις ρωσικές μονές","Карта путей из России на Афон":"Χάρτης των δρόμων από τη Ρωσία προς τον Άθωνα"},
 "en": {"Свято-Пантелеймонов монастырь":"St Panteleimon Monastery","Старый Руссик":"Old Rossikon","Ксилургу":"Xylourgou","Андреевский скит (Серай)":"St Andrew’s Skete (Serai)","Ильинский скит":"Prophet Elijah Skete",
  "Хиландар":"Hilandar","Ватопед":"Vatopedi","Зограф":"Zographou","Пантократор":"Pantokrator","Дафни":"Dafni","Карея":"Karyes","Великая Лавра":"Great Lavra","Уранополис":"Ouranoupoli",
  "гора Афон, 2033 м":"Mount Athos, 2033 m","Сингитский залив":"Singitic Gulf","Эгейское море":"Aegean Sea","Москва":"Moscow","Санкт-Петербург":"St Petersburg","Константинополь":"Constantinople",
  "Салоники":"Thessaloniki","Афон":"Athos","Новый Афон":"New Athos","Чёрное море":"Black Sea","Эгейское":"Aegean","XIX в.":"19th c.",
  "Карта Святой Горы Афон с русскими обителями":"Map of the Holy Mountain with the Russian monasteries","Карта путей из России на Афон":"Map of the routes from Russia to Athos"},
}
def svg(name, lang):
    s = (ROOT / "maps" / f"{name}.svg").read_text(encoding="utf-8")
    for a, b in MAPT.get(lang, {}).items():
        s = s.replace(f">{a}<", f">{b}<").replace(f'aria-label="{a}"', f'aria-label="{b}"')
    return s

SEARCH_JS = r"""
(function(){const box=document.querySelector('.search input'),out=document.querySelector('.hits');if(!box)return;
 const pages=[...document.querySelectorAll('main [data-pg]')].map(p=>({id:p.dataset.pg,t:(p.querySelector('h2,h3')||{}).textContent||'',x:p.textContent.replace(/\s+/g,' ')}));
 box.addEventListener('input',()=>{const q=box.value.trim().toLowerCase();out.innerHTML='';if(q.length<3)return;
  let n=0;for(const p of pages){const i=p.x.toLowerCase().indexOf(q);if(i<0)continue;
   const s=p.x.slice(Math.max(0,i-50),i+q.length+70);
   const li=document.createElement('li');li.innerHTML=`<a href="#${p.id}"><b></b><small></small></a>`;li.querySelector('b').textContent=p.t;li.querySelector('small').textContent='…'+s+'…';out.appendChild(li);if(++n>=12)break}
  if(!n)out.innerHTML='<li>'+(box.dataset.none||'')+'</li>'});
 out.addEventListener('click',e=>{if(e.target.closest('a')){box.value='';out.innerHTML=''}});
})();
"""

def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

SLAV = ['а҃','в҃','г҃','д҃','є҃','ѕ҃','з҃','и҃','ѳ҃','і҃','а҃і','в҃і','г҃і','д҃і','є҃і','ѕ҃і','з҃і','и҃і']

def sidebar(body, L):
    out, cur, n = [], None, 0
    for m in re.finditer(r'<section id="(s\d+)">\s*<h2>(.*?)</h2>|<h3 id="([^"]+)">(.*?)</h3>', body, re.S):
        if m.group(1):
            if cur is not None: out.append("</ol></li>" if cur else "</li>")
            out.append(f'<li><a href="#{m.group(1)}" data-n="{SLAV[n]}">{html.escape(strip(m.group(2)))}</a>'); cur = False; n += 1
        else:
            if cur is False: out.append("<ol>"); cur = True
            out.append(f'<li><a href="#{m.group(3)}">{html.escape(strip(m.group(4)))}</a></li>')
    out.append("</ol></li>" if cur else "</li>")
    srch = f'<div class="search"><input type="search" placeholder="{L["search"]}" aria-label="{L["searchl"]}" data-none="{L["none"]}"><ul class="hits"></ul></div>'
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

RU_SRC = re.findall(r'<div class="src"><h4>Источники</h4>.*?</ol></div>', (SRC / "ru.html").read_text(encoding="utf-8"), re.S)
RU_LIST = re.findall(r'<ul class="list">.*?</ul>', re.search(r'<section id="s16">.*?</section>', (SRC / "ru.html").read_text(encoding="utf-8"), re.S).group(0), re.S)

def page(lang):
    L = LANGS[lang]
    body = (SRC / f"{lang}.html").read_text(encoding="utf-8")
    if lang != "ru":
        parts = body.split("<!--SRC-->"); assert len(parts) == len(RU_SRC) + 1, (lang, len(parts))
        body = parts[0] + "".join(RU_SRC[k].replace("<h4>Источники</h4>", f"<h4>{L['src']}</h4>") + parts[k + 1] for k in range(len(RU_SRC)))
        parts = body.split("<!--LIST-->"); assert len(parts) == len(RU_LIST) + 1
        body = parts[0] + "".join(RU_LIST[k] + parts[k + 1] for k in range(len(RU_LIST)))
    for m in ("athos", "route"): body = body.replace(f"<!--MAP:{m}-->", '<div class="sc">' + svg(m, lang) + "</div>")
    hero_map = svg("hero", lang)
    css, fonts = CSS, FONTS
    if lang == "el":
        fonts = FONTS_EL
        css = css.replace('"Ruslan Display",Prata,serif', '"Noto Serif Display",serif').replace("Prata,serif", '"Noto Serif Display",serif').replace('"PT Serif"', '"Noto Serif"')
    langs = "".join(f'<a href="{v["file"]}" hreflang="{k}" lang="{k}"{' aria-current="page"' if k == lang else ""}>{v["name"]}</a>' for k, v in LANGS.items())
    alts = "".join(f'<link rel="alternate" hreflang="{k}" href="{v["file"]}">' for k, v in LANGS.items())
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{L["title"]}</title>
<meta name="description" content="{html.escape(L["desc"])}">
<meta property="og:title" content="{html.escape(L["title"])}"><meta property="og:description" content="{html.escape(L["desc"])}">
{alts}
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">
{fonts}
<style>{css}</style>
</head>
<body>
<header class="hero"><nav class="langs" aria-label="Language">{langs}</nav><div class="hero-in">
<div class="txt"><div class="arms"><figure><img src="coa-russia.svg" width="91" height="100" alt="{L["coa"]}"><figcaption>{L["coac"]}</figcaption></figure><figure><img src="flag-athos.svg" width="150" height="100" alt="{L["flag"]}" class="flag"><figcaption>{L["flagc"]}</figcaption></figure></div><p class="mark">{L["mark"]}</p>
<h1>{L["h1"]}</h1>
<p class="sub">{L["sub"]}</p><p class="loc">{L["loc"]}</p></div>
{hero_map}
</div></header>
<div class="layout">
{sidebar(body, L)}
<main data-prev="{L["prev"]}" data-next="{L["next"]}">
{paginate(body)}
</main>
</div>
<footer><div class="seal">{L["seal"]}</div><p>{L["foot"]}</p><p><a href="#" class="totop">{L["top"]} ↑</a></p></footer>
<script>{JS}{SEARCH_JS}</script>
</body>
</html>
"""
OUT.mkdir(exist_ok=True)
for k, v in LANGS.items(): (OUT / v["file"]).write_text(page(k), encoding="utf-8")
import shutil
for f in ("favicon.svg", "apple-touch-icon.png", "coa-russia.svg", "flag-athos.svg"): shutil.copy(ROOT / f, OUT / f)
print("built", ", ".join(v["file"] for v in LANGS.values()))
