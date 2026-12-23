#!/usr/bin/env python3
"""books.json から index.html と en/index.html を生成する。
使い方: python3 build.py            (status が 'ok' の国だけ表示)
        python3 build.py --preview  (全国を表示。確認用。公開しない)"""
import json,sys,html
import survey
PREVIEW='--preview' in sys.argv
D=json.load(open('books.json',encoding='utf-8'))
ST={s['id']:s for s in D['stores']}
def store_links(b,lang):
    out=[]
    for sid,st in b['stores'].items():
        if sid not in ST: continue
        v=st if isinstance(st,dict) else {'status':st}
        if v.get('status')!='ok' and not (PREVIEW and v.get('status')=='unchecked'): continue
        url=v.get('url') or f"https://www.{ST[sid]['host']}/dp/{b['asin']}"
        out.append((sid,ST[sid][lang],url))
    return out

SITE='https://museumpaperbacks.com/'
OGIMG=SITE+'og.jpg'
def seo(title,desc,url,lang,ld=False,robots=''):
    e=lambda x:html.escape(x,quote=True)
    out=f'<title>{e(title)}</title><meta name="description" content="{e(desc)}">'
    if robots: out+=f'<meta name="robots" content="{robots}">'
    out+=(f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
          f'<meta property="og:type" content="website"><meta property="og:url" content="{url}">'
          f'<meta property="og:image" content="{OGIMG}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
          f'<meta property="og:site_name" content="MUSEUM PAPERBACKS"><meta property="og:locale" content="{"ja_JP" if lang=="ja" else "en_US"}">'
          f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{OGIMG}">')
    if ld:
        data={"@context":"https://schema.org","@type":"Organization","name":"MUSEUM PAPERBACKS","alternateName":"ミュージアムペーパーバックス","url":SITE,"sameAs":["https://www.instagram.com/basico.press/"],"parentOrganization":{"@type":"Organization","name":"BASICO","founder":{"@type":"Person","name":"小林大悟","alternateName":"Daigo Kobayashi","jobTitle":"代表"}}}
        out+='<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False)+'</script>'
    return out
TOP={'ja':('MUSEUM PAPERBACKS｜近代日本文学の小さな美術館','本棚を、小さな美術館に。著作権の切れた近代日本文学を、図録のような佇まいのペーパーバックにする独立レーベル。作品一覧とAmazonの購入先。',SITE),
     'en':('MUSEUM PAPERBACKS — Japanese literature in the original','Independent Japanese label publishing public-domain modern Japanese literature in the original text, as paperbacks. Find editions on Amazon in many countries.',SITE+'en/')}
def book_desc(b):
    d=f"{b['au_ja']}『{b['ja']}』のペーパーバック版。著作権の切れた原文を、巻頭解説つきで収録。"
    d+=("収録作品：" + "、".join(b['contents']) + "。") if b.get('contents') else "縦書き、B6変形。"
    return d
def card_soon(b,lang):
    e=html.escape
    if lang=='ja':
        alt=f"{b['ja']} 表紙";img=b['cover']
        titles=f'<span class="jp">{b["ja"]}</span><span class="au">{b["au_ja"]}</span><span class="cta">COMING SOON</span>'
    else:
        alt=f"{b['ro'].title()} cover";img='../'+b['cover']
        titles=f'<span class="jp">{b["ro"]}</span><span class="au">{b["au_en"]}<br>{b["title_en"]} · {b["ja"]}</span><span class="cta">COMING SOON</span>'
    return f'<li class="book cs"><div>\n<img src="{img}" alt="{e(alt)}" width="720" height="1024" loading="lazy">\n{titles}</div></li>'
def card(b,lang):
    if b.get('status')=='coming_soon': return card_soon(b,lang)
    asin=b['asin'];jp=f"https://www.amazon.co.jp/dp/{asin}"
    ro=b['ro'];e=html.escape
    if lang=='ja':
        aria=f"{b['ja']}（{b['au_ja']}）をAmazonで見る";alt=f"{b['ja']} 表紙";img=b['cover']
        titles=f'<span class="jp">{b["ja"]}</span><span class="au">{b["au_ja"]}</span><span class="cta">Amazonで見る<i aria-hidden="true">→</i></span>'
        sum_='他の国のAmazon';cls=''
    else:
        aria=f"{ro.title()} by {b['au_en']} (in Japanese) on Amazon Japan";alt=f"{ro.title()} cover";img='../'+b['cover']
        titles=f'<span class="jp">{ro}</span><span class="au">{b["au_en"]}<br>{b["title_en"]} · {b["ja"]}</span><span class="cta">View on Amazon Japan<i aria-hidden="true">→</i></span>'
        sum_='Other Amazon stores'
    s=f'<li class="book"><a href="{jp}" target="_blank" rel="noopener" aria-label="{e(aria)}">\n<img src="{img}" alt="{e(alt)}" width="720" height="1024" loading="lazy">\n{titles}</a>'
    L=store_links(b,lang)
    if L:
        items=''.join(f'<li><a href="{u}" target="_blank" rel="noopener" data-store="{sid}" data-book="{b["slug"]}">{e(n)}</a></li>' for sid,n,u in L)
        s+=f'\n<details class="stores" name="stores"><summary>{sum_}</summary><ul>{items}</ul></details>'
    return s+'</li>'

MENUCSS=('.menu{position:absolute;top:10px;left:8px;z-index:20}.menu summary{list-style:none;cursor:pointer;width:44px;height:44px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:5px}'
 '.menu summary::-webkit-details-marker{display:none}.menu summary i{display:block;width:20px;height:1px;background:var(--fg);transition:transform .25s,opacity .2s}'
 '.menu[open] summary i:nth-child(1){transform:translateY(6px) rotate(45deg)}.menu[open] summary i:nth-child(2){opacity:0}.menu[open] summary i:nth-child(3){transform:translateY(-6px) rotate(-45deg)}'
 '.menu summary:focus-visible{outline:2px solid var(--fg);outline-offset:2px}'
 '.menu .mp{position:absolute;top:46px;left:0;min-width:190px;background:var(--bg);border:1px solid var(--line);padding:2px 18px;box-shadow:0 10px 24px -14px var(--sh)}'
 '.menu .mp a{display:block;padding:15px 0;font:500 11px/1 Montserrat,"Noto Serif JP",sans-serif;letter-spacing:.22em;color:var(--fg);text-decoration:none}'
 '.menu .mp a:hover,.menu .mp a:focus-visible{text-decoration:underline;text-underline-offset:4px}.menu .mp a[aria-current]{border-bottom:1px solid var(--fg)}')
MENUJS="<script>(function(){var m=document.querySelector('details.menu');if(!m)return;document.addEventListener('click',function(e){if(m.open&&!m.contains(e.target))m.open=false});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.open){m.open=false;m.querySelector('summary').focus()}})})();</script>"
def menu(lang,cur):
    lab='メニュー' if lang=='ja' else 'Menu'
    home,ab=('./','about/') if cur=='home' else ('../','./')
    if cur=='home': home,ab='./','about/'
    hl='Home'
    ca=' aria-current="page"'
    return (f'<details class="menu"><summary aria-label="{lab}"><i></i><i></i><i></i></summary><nav class="mp" aria-label="{lab}">'
            f'<a href="{home}"{ca if cur=="home" else ""}>{hl}</a><a href="{ab}"{ca if cur=="about" else ""}>About</a></nav></details>')

ABOUT={
'ja':dict(
 title='MUSEUM PAPERBACKS について｜近代日本文学の小さな美術館',
 desc='MUSEUM PAPERBACKSは、富山県を拠点とするBASICO（代表：小林大悟）が運営する、近代日本文学のレーベル。コンセプト、本のつくり、運営について。',
 h1='MUSEUM PAPERBACKS について',tag='本棚を、小さな美術館に。',
 intro=['絵画や彫刻には、美術館という場所があります。けれど文学には、作品を集めて並べる場所がありません。それなら、読者それぞれの自宅こそが、文学の美術館なのではないか。そうであるなら、そこに収められる本は、美術館の所蔵品のように、洗練された姿であるべきではないか。MUSEUM PAPERBACKS は、そんな思いから始まった、日本近代文学のレーベルです。'],
 secs=[
 ('はじまり',['10代のころから、近代文学に親しんできました。もう一度読み直したくなり、古本を何冊か買いましたが、判型もデザインもばらばらで、本棚がちぐはぐになるのが気になりました。『こころ』を青空文庫で読み返しているうちに、やはり紙で読みたいと思い、「それなら、自分で納得のいく紙の本をつくろう」と考えたのが、このレーベルの出発点です。']),
 ('本のつくり',['いちばん大切にしたのは、文字の読みやすさです。文学にふれてこなかった方でも、すらすらと読み進められるよう、文字の大きさや行の間隔、余白を整えました。表紙は、部屋に置いても生活感が出ず、ヨーロッパや北欧のインテリアにもなじむ装丁を目指しました。','B6変形（128×182mm）の縦書きです。本文はクリーム色の紙に、新仮名づかいで組み、漢字は基本的に新字体としています（一部は旧字です）。ふりがなは、底本に準じています。表紙はマット仕上げで、カバーも帯もありません。','各巻の巻頭には、約2ページの解説を収めています。MUSEUM PAPERBACKS による書き下ろしです。底本は、各巻の奥付に記載しています。']),
 ('読んでほしい人',['近代文学がもともと好きな方にも、まだ手に取ったことのない方にも。昔の作品には、いまにも通じる悩みや感覚があります。情報があふれ、本質が見えにくい時代だからこそ、近代文学を読むことで、物事の真ん中にあるものに、目を向けやすくなると考えています。各巻の巻頭解説は、「この作品を、いま読むために」という見出しで始まります。','国が違っても、人間の本質は変わらないと思っています。日本の読者にも、海外の読者にも、感じてほしいことは同じです。']),
 ('運営',['MUSEUM PAPERBACKS は、富山県を拠点とする BASICO（代表：小林大悟）が運営しています。本は Amazon（日本、米国、英国、ドイツ、オーストラリア、ポーランドなど）で販売しており、このサイトでは販売していません。'])],
 close='好きな一冊から、あなたの小さな美術館を。',back='作品一覧へ戻る',
 url=SITE+'about/',other=SITE+'en/about/',otherhref='../en/about/',home='../'),
'en':dict(
 title='About MUSEUM PAPERBACKS — Modern Japanese literature in the original',
 desc='MUSEUM PAPERBACKS is an imprint of modern Japanese literature run by BASICO (Representative: Daigo Kobayashi) in Toyama, Japan. About the concept, the books and who we are.',
 h1='About MUSEUM PAPERBACKS',tag='Make your bookshelf a small museum.',
 intro=["Paintings and sculptures have museums. Literature has no such place to gather its works. But perhaps each reader’s home is the museum of literature. If so, the books kept there should be as refined as pieces in a museum collection. MUSEUM PAPERBACKS began with that thought, as an imprint of modern Japanese literature."],
 secs=[
 ('How it began',["I have loved modern Japanese literature since my teens. When I wanted to reread some of it, I bought a few secondhand books, but their sizes and designs didn’t match, and my shelf looked uneven. While rereading Kokoro on Aozora Bunko, I realized I wanted to read it on paper. So I decided to make a paper book I could be satisfied with. That is where this imprint started."]),
 ('About the books',['Readability was our first priority, so that even readers new to literature can read comfortably. The covers are designed to blend into a room without looking cluttered, including European and Scandinavian interiors.',['Format: B6 variant (128 × 182 mm), set vertically','Text: cream paper; modern kana usage; mostly modern kanji forms, with some older forms; furigana follows the source text','Cover: matte finish, with no dust jacket or obi band','Each volume opens with a commentary of about two pages, written for MUSEUM PAPERBACKS','The source text is listed in the colophon of each volume','The books are in Japanese. They are the originals, not translations.']]),
 ('For whom',['For readers who already love modern literature, and for those who have not yet picked it up. These works carry worries and feelings that still ring true today. In an age of too much information, reading them may help us see what lies at the center of things. Each volume’s commentary opens under a heading in the form “Reading [Title] Now.” We believe human nature does not change from country to country, so we hope readers in Japan and elsewhere will feel the same things.']),
 ('Who we are',['MUSEUM PAPERBACKS is run by BASICO (Representative: Daigo Kobayashi), based in Toyama Prefecture, Japan. Our books are sold on Amazon (Japan, the US, the UK, Germany, Australia, Poland and others). We do not sell on this site.'])],
 close='One book at a time, a small museum of your own.',back='Back to the books',
 url=SITE+'en/about/',other=SITE+'about/',otherhref='../../about/',home='../'),
}
ABOUTCSS=('.ab{max-width:34em;margin:0 auto;padding:0 0 8px}.ab .logo{display:inline-block;color:var(--fg);text-decoration:none;padding:8px}'
 '.ab h1{font:400 clamp(20px,5.6vw,28px)/1.5 "Noto Serif JP",serif;letter-spacing:.18em;text-indent:.18em;text-align:center}'
 '.ab h1 span{display:inline-block}@media(min-width:720px){.ab h1{margin-left:-8em;margin-right:-8em}}.ab .tg{font-size:clamp(15px,4vw,17px);line-height:2;letter-spacing:.14em;text-align:center;margin-top:22px}'
 '.ab h2{font:500 12px/1.4 Montserrat,"Noto Serif JP",sans-serif;letter-spacing:.24em;color:var(--mute);padding-bottom:14px;border-bottom:1px solid var(--line);margin:56px 0 22px}'
 '.ab p{font-size:14px;line-height:2.15;letter-spacing:.05em}.ab p+p{margin-top:1.1em}.ab .in{margin-top:34px}'
 '.ab ul{display:block;list-style:disc;padding:0 0 0 1.3em;margin:0 0 1.1em}.ab ul li{font-size:14px;line-height:1.9;letter-spacing:.03em;margin:7px 0}'
 '.ab .cl{font-size:clamp(18px,4.8vw,24px);line-height:1.9;letter-spacing:.16em;text-align:center;margin:84px 0 0}'
 '.ab .bk2{text-align:center;margin-top:48px}.ab .bk2 a{display:inline-flex;align-items:center;min-height:48px;font:500 11px/1 Montserrat,"Noto Serif JP",sans-serif;letter-spacing:.2em;color:var(--fg);text-decoration:none;border-bottom:1px solid var(--fg)}'
 '.ab header{padding:48px 0 0}.ab h1 span{display:inline-block}@media(min-width:1000px){.ab h1{white-space:nowrap;margin-left:-160px;margin-right:-160px}}')
def h1html(t):
    import re
    m=re.match(r'^(MUSEUM PAPERBACKS)(\s.+)$',t) or re.match(r'^(About)(\s.+)$',t)
    if not m: return html.escape(t)
    if t.startswith('About'): return '<span>About</span> <span>MUSEUM PAPERBACKS</span>'
    return '<span>MUSEUM PAPERBACKS</span> <span>%s</span>'%html.escape(m.group(2).strip())
def about_page(lang):
    A=ABOUT[lang];e=html.escape
    t=open(f'tpl_{lang}.html',encoding='utf-8').read()
    head=t.split('</style>',1)[0]
    head=head.replace('<title>MUSEUM PAPERBACKS</title><!--SEO-->',seo(A['title'],A['desc'],A['url'],lang))
    other='en' if lang=='ja' else 'ja'
    head+=('footer .op{margin-top:22px;line-height:2}footer .op a{color:inherit;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}'+MENUCSS+ABOUTCSS+'</style>')
    head+=(f'<link rel="canonical" href="{A["url"]}"><link rel="alternate" hreflang="{lang}" href="{A["url"]}"><link rel="alternate" hreflang="{other}" href="{A["other"]}"></head>')
    nav=('<nav class="lang" aria-label="Language"><a href="./" lang="ja" hreflang="ja" aria-current="page">JA</a><span>|</span><a href="%s" lang="en" hreflang="en">EN</a></nav>'%A['otherhref']) if lang=='ja' else \
        ('<nav class="lang" aria-label="Language"><a href="%s" lang="ja" hreflang="ja">JA</a><span>|</span><a href="./" lang="en" hreflang="en" aria-current="page">EN</a></nav>'%A['otherhref'])
    body='<main class="ab"><header><a class="logo" href="%s">MUSEUM PAPERBACKS</a><h1 style="margin-top:34px">%s</h1><p class="tg">%s</p></header>'%(A['home'],''.join(f'<span>{e(x)}</span>' for x in A['h1'].split(' について')) if False else (f'<span>MUSEUM PAPERBACKS</span> <span>について</span>' if lang=='ja' else e(A['h1'])),e(A['tag']))
    body+=''.join(f'<p class="in">{e(p)}</p>' if i==0 else f'<p>{e(p)}</p>' for i,p in enumerate(A['intro']))
    for h,items in A['secs']:
        body+=f'<section><h2>{e(h)}</h2>'
        for it in items:
            body+=('<ul>'+''.join(f'<li>{e(x)}</li>' for x in it)+'</ul>') if isinstance(it,list) else f'<p>{e(it)}</p>'
        body+='</section>'
    body+=f'<p class="cl">{e(A["close"])}</p><p class="bk2"><a href="{A["home"]}">{e(A["back"])}</a></p></main>'
    foot=open(f'tpl_{lang}.html',encoding='utf-8').read().split('<footer>',1)[1].split('</footer>',1)[0]
    out=head+'<body><div class="wrap">'+menu(lang,'about')+nav+body+'<footer>'+foot+'</footer></div>'+MENUJS+'</body></html>'
    return inject(out)

def page(lang):
    t=open(f'tpl_{lang}.html',encoding='utf-8').read()
    books='\n'.join(card(b,lang) for b in D['books'])
    any_=any(store_links(b,lang) for b in D['books'])
    t=t.replace('<!--BOOKS-->',books)
    t=t.replace('</style>','footer .op{margin-top:22px;line-height:2}footer .op a,footer .fl a{color:inherit;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}footer .fl{margin-top:18px;letter-spacing:.12em}'+MENUCSS+'</style>',1)
    t=t.replace('<div class="wrap"><nav class="lang"','<div class="wrap">'+menu(lang,'home')+'<nav class="lang"',1)
    t=t.replace('</body>',MENUJS+'</body>',1)
    fl='MUSEUM PAPERBACKS について' if lang=='ja' else 'About'
    t=t.replace('</footer>',f'<p class="fl"><a href="about/">{fl}</a></p></footer>',1)
    tt,dd,uu=TOP[lang]
    t=t.replace('<title>MUSEUM PAPERBACKS</title><!--SEO-->',seo(tt,dd,uu,lang,ld=(lang=='ja')),1)
    if any_:
        if lang=='en':
            t=t.replace('</header>','<p class="mini">The same Japanese-language edition is available in every store.</p></header>',1)
        else:
            t=t.replace('</header>','<p class="mini">お住まいの国のAmazonでも購入できます。</p></header>',1)
    return inject(t)
BASE='https://museumpaperbacks.com/'
def fix_alt(t,canon):
    import re
    t=re.sub(r'<link rel="canonical"[^>]*>(<link rel="alternate"[^>]*>)*','',t)
    return t
BOOKCSS=survey.CSS+'''.bk .thanks{font-size:15px;letter-spacing:.14em;line-height:2;margin-top:40px}
.bk .sub2{font-size:12px;line-height:1.9;letter-spacing:.06em;color:var(--mute);margin-top:14px}
.qs{list-style:decimal;padding:0 0 0 1.6em;margin:18px auto 0;max-width:22em;text-align:left;font-size:13px;line-height:2.1;letter-spacing:.06em;display:block}
.btn{display:inline-flex;align-items:center;min-height:48px;margin-top:22px;padding:0 4px 4px;font:500 11px/1 Montserrat,"Noto Serif JP",sans-serif;letter-spacing:.24em;color:var(--fg);text-decoration:none;border-bottom:1px solid var(--fg)}
.btn i{font-style:normal;margin-left:.8em}
.buyd{margin-top:56px;text-align:left;border-top:1px solid var(--line)}
.buyd summary{cursor:pointer;list-style:none;min-height:52px;display:flex;align-items:center;font-size:13px;letter-spacing:.08em}
.buyd summary::-webkit-details-marker{display:none}
.buyd summary::after{content:"\\25BE";margin-left:auto;color:var(--mute)}
.buyd[open] summary::after{transform:rotate(180deg)}
.buyd .sm{font-size:11px;color:var(--mute);margin-left:.6em}
.bk .buyd .buy{margin-top:0}
.bk h2+.sub2{margin-top:16px}
.bk{max-width:560px;margin:0 auto;padding:40px 0 8px;text-align:center}
.bk .home{font:500 11px/1 Montserrat,sans-serif;letter-spacing:.32em;color:var(--fg);text-decoration:none;text-indent:.32em;display:inline-block;padding:8px}
.bk img.cover{display:block;width:min(64%,260px);height:auto;aspect-ratio:128/182;margin:36px auto 0;box-shadow:0 1px 2px rgba(0,0,0,.08),0 14px 30px -14px var(--sh)}
.bk h1{font:400 clamp(22px,6vw,30px)/1.4 "Noto Serif JP",serif;letter-spacing:.2em;text-indent:.2em;margin-top:30px}
.bk .ro{font:400 11px/1 Montserrat,sans-serif;letter-spacing:.3em;text-indent:.3em;color:var(--mute);margin-top:10px}
.bk .auth{font-size:13px;letter-spacing:.14em;color:var(--mute);margin-top:12px}
.bk .tag{font-size:14px;line-height:2;letter-spacing:.08em;margin:30px auto 0;max-width:24em}
.bk .cont{margin:22px auto 0;font-size:12px;line-height:2;letter-spacing:.08em;color:var(--mute)}
.bk .cont b{font:500 10px/1 Montserrat,sans-serif;letter-spacing:.28em;display:block;margin-bottom:8px}
.bk .cn{font-size:11px;line-height:1.9;letter-spacing:.04em;margin:12px auto 0;max-width:26em;text-align:left}
.bk h2{font:500 11px/1 Montserrat,"Noto Serif JP",sans-serif;letter-spacing:.28em;color:var(--mute);padding-bottom:14px;border-bottom:1px solid var(--line);margin:56px 0 4px;text-align:left}
.buy{display:block;padding:0;margin:0;list-style:none;text-align:left;grid-template-columns:none}
.buy li a{display:flex;justify-content:space-between;align-items:center;min-height:52px;padding:12px 2px;border-bottom:1px solid var(--line);font-size:13px;letter-spacing:.06em;color:var(--fg)}
.buy li a span:last-child{font:500 10px/1 Montserrat,sans-serif;letter-spacing:.2em;color:var(--mute)}
.buy li a:hover span:last-child{color:var(--fg)}
.buy li.main a{font-weight:500}
.bk .note{font-size:11px;line-height:1.9;letter-spacing:.06em;color:var(--mute);margin-top:14px;text-align:left}
.others{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding:0;margin-top:22px}
.others li a{text-align:center}
.others img{box-shadow:0 1px 2px rgba(0,0,0,.08),0 6px 14px -8px var(--sh)}
.others .jp{font-size:12px;letter-spacing:.12em;margin-top:10px}
.others .au{font-size:10px;letter-spacing:.08em;margin-top:2px}
@media(max-width:420px){.others{grid-template-columns:repeat(2,1fr);gap:22px 14px}}
'''
def analytics():
    tok=D.get('site',{}).get('cf_beacon_token','')
    return ("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"%s\"}'></script><!-- End Cloudflare Web Analytics -->"%tok) if tok else ''
def inject(h):
    return h.replace('</head>',analytics()+'</head>',1) if analytics() else h
def book_page(b):
    t=open('tpl_ja.html',encoding='utf-8').read()
    head,_=t.split('<div class="wrap">',1)
    burl=f"{SITE}{b['slug']}/"
    head=fix_alt(head,None).replace('<title>MUSEUM PAPERBACKS</title><!--SEO-->',seo(f"『{b['ja']}』{b['au_ja']}｜MUSEUM PAPERBACKS",book_desc(b),burl,'ja',robots='noindex')+f'<link rel="canonical" href="{burl}">')
    head=head.replace('</style>',BOOKCSS+'</style>',1)
    e=html.escape;S=D.get('site',{})
    L=store_links(b,'ja')
    buy='' if b.get('status')=='coming_soon' else '<li class="main"><a href="https://www.amazon.co.jp/dp/%s" target="_blank" rel="noopener" data-store="jp" data-book="%s"><span>Amazon.co.jp（日本）</span><span>OPEN →</span></a></li>'%(b['asin'],b['slug'])
    buy+=''.join(f'<li><a href="{u}" target="_blank" rel="noopener" data-store="{sid}" data-book="{b["slug"]}"><span>{e(n)}</span><span>OPEN →</span></a></li>' for sid,n,u in L)
    tag=f'<p class="tag">{e(b["tagline"])}</p>' if b.get('tagline') else ''
    oth=''.join(f'<li><a href="../{o["slug"]}/"><img src="../{o["cover"]}" alt="{e(o["ja"])} 表紙" width="720" height="1024" loading="lazy"><span class="jp">{e(o["ja"])}</span><span class="au">{e(o["au_ja"])}</span></a></li>' for o in D['books'] if o['slug']!=b['slug'] and o.get('status')!='coming_soon')
    btn=(f'<a class="btn" href="{e(S["survey_url"])}" target="_blank" rel="noopener" data-act="survey" data-book="{b["slug"]}">回答する<i aria-hidden="true">→</i></a>') if S.get('survey_url') else ''
    ig=(f'<a class="btn" href="{e(S["instagram_url"])}" target="_blank" rel="noopener" data-act="instagram" data-book="{b["slug"]}">Instagramを見る<i aria-hidden="true">→</i></a>') if S.get('instagram_url') else ''
    ep=S.get('form_endpoint','')
    if ep:
        ct=(f'回答の削除をご希望の場合は、<a href="{e(S["instagram_url"])}" target="_blank" rel="noopener">Instagram</a>のメッセージで、回答の内容をお知らせください。') if S.get('instagram_url') else '回答の削除をご希望の場合は、運営者へ、回答の内容をお知らせください。'
        survey_block=survey.survey_html(b['ja'],ep,ct)
    else:
        survey_block='<ol class="qs"><li>この本を、どこで知りましたか。</li><li>この版を、選んだ理由は。</li><li>お住まいの国・地域は。</li><li>次に読んでみたい作品は。</li><li>ひとことあれば。</li></ol>'
    buyblock='' if b.get('status')=='coming_soon' else f'''<details class="buyd"><summary>各国のAmazonで購入する<span class="sm">（贈り物・他の国の方へ）</span></summary>
<ul class="buy">{buy}</ul>
<p class="note">どの国でも、同じ日本語版（縦書き・B6変形）です。送料や到着日数は、国や注文によって異なります。</p></details>'''
    body=f'''<div class="wrap"><main class="bk">
<a class="home" href="{S.get('home','https://museumpaperbacks.com/')}">MUSEUM PAPERBACKS</a>
<img class="cover" src="../{b['cover']}" alt="{e(b['ja'])} 表紙" width="720" height="1024">
<h1>{e(b['ja'])}</h1><p class="ro">{e(b['ro'])}</p><p class="auth">{e(b['au_ja'])}</p>
<p class="thanks">お買い上げ、ありがとうございます。</p>
<section class="ask"><h2 class="askhead">ひとこと、うかがえますか</h2>
<p class="sub2 askhead">お名前、メールアドレスなどの個人情報は、書かないでください（約1分、すべて任意です）。</p>
{survey_block}</section>
<h2>次の作品</h2>
<p class="sub2">次の作品が出たら、お知らせします。</p>
{ig}
<h2>MORE FROM MUSEUM PAPERBACKS</h2>
<ul class="others">{oth}</ul>
{buyblock}
</main>
<footer><p>MUSEUM PAPERBACKS<br>© BASICO</p><p>本文は青空文庫の作品を底本としています。</p></footer></div>{'<script defer src="../form.js"></script>' if ep else ''}</body></html>'''
    return inject(head+'</head>'+body if '</head>' not in head else head+body)
import os
for b in D['books']:
    os.makedirs(b['slug'],exist_ok=True)
    open(f"{b['slug']}/index.html",'w',encoding='utf-8').write(book_page(b))
open('index.html','w',encoding='utf-8').write(page('ja'))
open('en/index.html','w',encoding='utf-8').write(page('en'))
os.makedirs('about',exist_ok=True);os.makedirs('en/about',exist_ok=True)
open('about/index.html','w',encoding='utf-8').write(about_page('ja'))
open('en/about/index.html','w',encoding='utf-8').write(about_page('en'))
print('book pages',len(D['books']));print('built', 'preview' if PREVIEW else 'live')
