#!/usr/bin/env python3
"""books.json から index.html と en/index.html を生成する。
使い方: python3 build.py            (status が 'ok' の国だけ表示)
        python3 build.py --preview  (全国を表示。確認用。公開しない)"""
import json,sys,html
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
def card(b,lang):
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
    if any_:
        if lang=='en':
            t=t.replace('</header>','<p class="mini">The same Japanese-language edition is available in every store.</p></header>',1)
        else:
            t=t.replace('</header>','<p class="mini">お住まいの国のAmazonでも購入できます。</p></header>',1)
    return t
BASE='https://museumpaperbacks.com/'
def fix_alt(t,canon):
    import re
    t=re.sub(r'<link rel="canonical"[^>]*>(<link rel="alternate"[^>]*>)*','',t)
    return t
BOOKCSS='''.bk{max-width:560px;margin:0 auto;padding:40px 0 8px;text-align:center}
.bk .home{font:500 11px/1 Montserrat,sans-serif;letter-spacing:.32em;color:var(--fg);text-decoration:none;text-indent:.32em;display:inline-block;padding:8px}
.bk img.cover{display:block;width:min(64%,260px);height:auto;aspect-ratio:128/182;margin:36px auto 0;box-shadow:0 1px 2px rgba(0,0,0,.08),0 14px 30px -14px var(--sh)}
.bk h1{font:400 clamp(22px,6vw,30px)/1.4 "Noto Serif JP",serif;letter-spacing:.2em;text-indent:.2em;margin-top:30px}
.bk .ro{font:400 11px/1 Montserrat,sans-serif;letter-spacing:.3em;text-indent:.3em;color:var(--mute);margin-top:10px}
.bk .auth{font-size:13px;letter-spacing:.14em;color:var(--mute);margin-top:12px}
.bk .tag{font-size:14px;line-height:2;letter-spacing:.08em;margin:30px auto 0;max-width:24em}
.bk .cont{margin:22px auto 0;font-size:12px;line-height:2;letter-spacing:.08em;color:var(--mute)}
.bk .cont b{font:500 10px/1 Montserrat,sans-serif;letter-spacing:.28em;display:block;margin-bottom:8px}
.bk .cn{font-size:11px;line-height:1.9;letter-spacing:.04em;margin:12px auto 0;max-width:26em;text-align:left}
.bk h2{font:500 11px/1 Montserrat,sans-serif;letter-spacing:.28em;color:var(--mute);padding-bottom:14px;border-bottom:1px solid var(--line);margin:56px 0 4px;text-align:left}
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
def book_page(b):
    t=open('tpl_ja.html',encoding='utf-8').read()
    head,_=t.split('<div class="wrap">',1)
    head=fix_alt(head,None).replace('<title>MUSEUM PAPERBACKS</title>',f'<title>{html.escape(b["ja"])}｜{html.escape(b["au_ja"])}｜MUSEUM PAPERBACKS</title><meta name="description" content="{html.escape(b["ja"])}（{html.escape(b["au_ja"])}）。MUSEUM PAPERBACKS。お住まいの国のAmazonで購入できます。">')
    head=head.replace('</style>',BOOKCSS+'</style><link rel="canonical" href="'+BASE+b['slug']+'/">',1)
    e=html.escape
    L=store_links(b,'ja')
    buy='<li class="main"><a href="https://www.amazon.co.jp/dp/%s" target="_blank" rel="noopener" data-store="jp" data-book="%s"><span>Amazon.co.jp（日本）</span><span>OPEN →</span></a></li>'%(b['asin'],b['slug'])
    buy+=''.join(f'<li><a href="{u}" target="_blank" rel="noopener" data-store="{sid}" data-book="{b["slug"]}"><span>{e(n)}</span><span>OPEN →</span></a></li>' for sid,n,u in L)
    tag=f'<p class="tag">{e(b["tagline"])}</p>' if b.get('tagline') else ''
    cont=('<div class="cont"><b>CONTENTS</b>'+'<br>'.join(e(c) for c in b['contents'])+(('<p class="cn">※'+e(b['contents_note'])+'</p>') if b.get('contents_note') else '')+'</div>') if b.get('contents') else ''
    oth=''.join(f'<li><a href="../{o["slug"]}/"><img src="../{o["cover"]}" alt="{e(o["ja"])} 表紙" width="720" height="1024" loading="lazy"><span class="jp">{e(o["ja"])}</span><span class="au">{e(o["au_ja"])}</span></a></li>' for o in D['books'] if o['slug']!=b['slug'])
    body=f'''<div class="wrap"><main class="bk">
<a class="home" href="../">MUSEUM PAPERBACKS</a>
<img class="cover" src="../{b['cover']}" alt="{e(b['ja'])} 表紙" width="720" height="1024">
<h1>{e(b['ja'])}</h1><p class="ro">{e(b['ro'])}</p><p class="auth">{e(b['au_ja'])}</p>
{tag}{cont}
<h2>BUY</h2>
<ul class="buy">{buy}</ul>
<p class="note">お住まいの国のAmazonで購入できます。どの国でも、同じ日本語版（縦書き・B6変形）です。送料や到着日数は、国や注文によって異なります。</p>
<h2>MORE FROM MUSEUM PAPERBACKS</h2>
<ul class="others">{oth}</ul>
</main>
<footer><p>MUSEUM PAPERBACKS<br>© BASICO</p><p>本文は青空文庫の作品を底本としています。</p></footer></div></body></html>'''
    return head+body
import os
for b in D['books']:
    os.makedirs(b['slug'],exist_ok=True)
    open(f"{b['slug']}/index.html",'w',encoding='utf-8').write(book_page(b))
open('index.html','w',encoding='utf-8').write(page('ja'))
open('en/index.html','w',encoding='utf-8').write(page('en'))
print('book pages',len(D['books']));print('built', 'preview' if PREVIEW else 'live')
