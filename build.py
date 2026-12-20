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
        data={"@context":"https://schema.org","@type":"Organization","name":"MUSEUM PAPERBACKS","alternateName":"ミュージアムペーパーバックス","url":SITE,"sameAs":["https://www.instagram.com/basico.press/"]}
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
def page(lang):
    t=open(f'tpl_{lang}.html',encoding='utf-8').read()
    books='\n'.join(card(b,lang) for b in D['books'])
    any_=any(store_links(b,lang) for b in D['books'])
    t=t.replace('<!--BOOKS-->',books)
    t=t.replace('</style>','footer .op{margin-top:22px;line-height:2}footer .op a{color:inherit;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}</style>',1)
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
print('book pages',len(D['books']));print('built', 'preview' if PREVIEW else 'live')
