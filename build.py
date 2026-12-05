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
open('index.html','w',encoding='utf-8').write(page('ja'))
open('en/index.html','w',encoding='utf-8').write(page('en'))
print('built', 'preview' if PREVIEW else 'live')
