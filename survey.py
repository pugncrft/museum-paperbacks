"""作品別ページのアンケートフォーム(HTML と CSS)。選択肢は _apps-script/Code.gs と同じ文字列にすること。"""
import html
Q1=['Instagram','Threads','Amazonで題名を検索して','知人の紹介','書店・図書館','日本語学習のコミュニティ（読書会、Redditなど）','補習授業校・日本人会','その他']
Q2=['装丁・デザイン','巻頭解説','縦書きの日本語で読める','価格','すぐ届く','有名な作品だから','その他']
Q6=['問題なし','気になる点あり']
Q3=['日本','ドイツ','イギリス','アメリカ','オーストラリア','ポーランド','その他']
e=html.escape
def _opts(name,vals,kind,other_name=None,on='その他',tag='input',ph=''):
    s='<div class="opts">'
    for v in vals:
        s+=f'<label><input type="{kind}" name="{name}" value="{e(v)}"><span>{e(v)}</span></label>'
    s+='</div>'
    if other_name:
        if tag=='textarea':
            s+=f'<textarea class="oth" name="{other_name}" rows="3" maxlength="500" hidden data-on="{e(on)}" aria-label="気になる点の内容" placeholder="{e(ph)}"></textarea>'
        else:
            s+=f'<input class="oth" type="text" name="{other_name}" maxlength="100" hidden data-on="{e(on)}" aria-label="その他の内容" autocomplete="off">'
    return s
def survey_html(title,endpoint,contact_html):
    f=f'''<form class="sv" data-endpoint="{e(endpoint)}" data-book="{e(title)}" novalidate>
<fieldset><legend>1. この本を、どこで知りましたか。<span class="hint">（1つ）</span></legend>{_opts('q1',Q1,'radio','q1o')}</fieldset>
<fieldset><legend>2. この版を選んだ理由は、何ですか。<span class="hint">（いくつでも）</span></legend>{_opts('q2',Q2,'checkbox','q2o')}</fieldset>
<fieldset><legend>3. お住まいの国・地域<span class="hint">（1つ）</span></legend>{_opts('q3',Q3,'radio')}</fieldset>
<fieldset><legend><label for="q4">4. 次に読んでみたい作品があれば、教えてください。</label></legend><input id="q4" class="txt" type="text" name="q4" maxlength="100" autocomplete="off" aria-describedby="q4h"><p id="q4h" class="hint2">作者名でも、題名でも、かまいません。</p></fieldset>
<fieldset><legend><label for="q5">5. ひとこと、あれば。</label></legend><textarea id="q5" class="txt" name="q5" rows="5" maxlength="1000"></textarea></fieldset>
<fieldset><legend>6. 本の状態（印刷・製本）に、気になる点はありましたか。<span class="hint">（1つ）</span></legend>{_opts('q6',Q6,'radio','q6o','気になる点あり','textarea','どのような点か、教えてください。')}</fieldset>
<p class="hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></p>
<p class="msg" role="alert" hidden></p>
<button type="submit" class="btn send">送信する<i aria-hidden="true">→</i></button>
<p class="priv">いただいた回答は、これからの本づくりの参考にするためだけに使い、Googleスプレッドシートに保存します。お名前、メールアドレス、IPアドレス、ブラウザの情報は、このサイトでは保存しません。自由記述の内容は、そのまま保存されます。{contact_html}</p>
</form>
<div class="done" tabindex="-1" role="status" hidden><p>ご回答、ありがとうございました。</p><p><span class="ph">いただいた声は、</span><span class="ph">これからの本づくりの参考にします。</span></p></div>'''
    return f
CSS='''[hidden]{display:none!important}
.sv{text-align:left;margin-top:26px}
.sv fieldset{border:0;padding:0;margin:0 0 30px;min-width:0}
.sv legend{padding:0;font-size:13px;line-height:1.9;letter-spacing:.06em;margin-bottom:8px}
.sv legend label{display:inline}
.sv .hint{font-size:11px;color:var(--mute);margin-left:.5em}
.sv .hint2{font-size:11px;color:var(--mute);margin-top:6px;letter-spacing:.04em}
.sv .opts{display:flex;flex-wrap:wrap;gap:0 18px}
.sv .opts label{display:flex;align-items:center;gap:10px;min-height:44px;font-size:13px;letter-spacing:.05em;cursor:pointer}
.sv input[type=radio],.sv input[type=checkbox]{width:18px;height:18px;margin:0;accent-color:var(--fg);flex:none}
.sv .txt,.sv .oth{width:100%;font:400 14px/1.7 "Noto Serif JP",serif;letter-spacing:.04em;color:var(--fg);background:transparent;border:0;border-bottom:1px solid var(--mute);border-radius:0;padding:10px 2px;min-height:44px}
.sv textarea.txt{border:1px solid var(--mute);padding:10px;resize:vertical}
.sv .oth{margin-top:4px}
.sv .txt:focus-visible,.sv .oth:focus-visible,.sv input:focus-visible,.sv .send:focus-visible{outline:2px solid var(--fg);outline-offset:2px}
.sv .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.sv .msg{font-size:12px;line-height:1.9;letter-spacing:.05em;margin:0 0 12px;padding:10px 0;border-top:1px solid var(--fg);border-bottom:1px solid var(--fg)}
.sv .send{background:none;cursor:pointer;margin-top:4px;border-top:0;border-left:0;border-right:0}
.sv .send[disabled]{opacity:.45;cursor:default}
.sv .priv{font-size:11px;line-height:1.95;letter-spacing:.04em;color:var(--mute);margin-top:22px}
.sv .priv a{color:var(--fg)}
.done{margin-top:30px;font-size:14px;line-height:2.1;letter-spacing:.1em;padding:26px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.done:focus{outline:none}
.done p{text-wrap:balance}
.done .ph{display:inline-block}
'''
