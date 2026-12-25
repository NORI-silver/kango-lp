"""求人の一覧・求人ページ・掲載案内を作る。求人は tools/jobs.json に1件ずつ書く（書き方は README）。
応募は事業所が直接受ける。このサイトは応募者の情報を受け取らない。"""
import json,os,re,html,datetime,shutil,struct
HERE=os.path.dirname(os.path.abspath(__file__));e=lambda s:html.escape(str(s))
# 掲載の受付先（フォームのURL）。空のあいだは、受付の準備中と表示する
UKETSUKE='https://docs.google.com/forms/d/e/1FAIpQLSdbrZqWnYrMaivqZ5QtJz9TObJrJ1oMrzrBdgiDygsPDbg8zQ/viewform'
EMP={'常勤':'FULL_TIME','パート':'PART_TIME'}
ONC={'なし':'オンコールなし','選べる':'オンコールは選べる','あり':'オンコールあり'}
PREF='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
# (キー, 見出し)。職業安定法の指針で欠かせない6項目と、面接でよく聞かれる条件
MUST=[('employer','募集する会社・法人'),('employer_address','会社・法人の住所'),('contact','応募・問い合わせ先'),('duties','仕事の内容'),('workplace','働く場所'),('pay','賃金')]
COND=[('hours','勤務時間'),('holidays','休日'),('term','契約期間'),('trial','試用期間'),('insurance','加入する保険'),('smoking','受動喫煙の対策')]
REAL=[('oncall_count','オンコールの回数'),('oncall_pay','オンコールの手当'),('next_day','出動した翌日の勤務'),('accompany','1人で訪問するまでの同行'),('visits','1日の訪問件数'),('move','移動の方法'),('age60','60代の職員')]
# 事業所の詳しい情報（答えのあるものだけ出す）
ABOUT=[('opened','開設'),('staff','職員の人数'),('patients','利用者の傾向'),('area','訪問する地域'),('open_hours','営業時間'),('access','最寄り駅・通勤'),('record','記録の方法'),('welfare','手当・福利厚生'),('study','研修・学び')]
def jpg(path):
    """写真の幅と高さ。撮影場所などの情報（Exif）が残っていたら止める。整えるには tools/photo.py を使う"""
    b=open(path,'rb').read();i=2
    if b[:2]!=b'\xff\xd8':raise SystemExit(f'{path}：JPEGではない')
    if len(b)>400_000:raise SystemExit(f'{path}：400KBを超えている')
    while i<len(b):
        m=b[i+1];n=struct.unpack('>H',b[i+2:i+4])[0]
        if m==0xe1:raise SystemExit(f'{path}：撮影情報が残っている')
        if m in(0xc0,0xc1,0xc2):h,w=struct.unpack('>HH',b[i+5:i+9]);return w,h
        i+=2+n
    raise SystemExit(f'{path}：読めない')
def load(path=None,today=None):
    """求人を読み、足りない項目があれば止める。期限を過ぎた求人は出さない"""
    today=today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    js=json.load(open(path or HERE+'/jobs.json',encoding='utf-8'));seen=set();out=[]
    for j in js:
        n=j.get('id','(idなし)')
        lack=[k for k in['id','title','station','pref','city','emp','oncall','pay_min','pay_unit','posted','until','photos','intro','confirmed']+[k for k,_ in MUST+COND] if not j.get(k)]
        if lack:raise SystemExit(f'求人 {n}：足りない項目 {lack}')
        if not re.fullmatch('[a-z0-9-]+',n) or n in seen:raise SystemExit(f'求人 {n}：idが不正か重複')
        if j['pref'] not in PREF or j['emp'] not in EMP or j['oncall'] not in ONC or j['pay_unit'] not in('時給','月給'):raise SystemExit(f'求人 {n}：pref・emp・oncall・pay_unit の値が不正')
        t,m=j.get('apply_tel',''),j.get('apply_mail','')
        if not(t or m) or(t and not re.fullmatch(r'0[\d-]{8,12}',t)) or(m and not re.fullmatch(r'[\w.+-]+@[\w-]+(\.[\w-]+)+',m)):raise SystemExit(f'求人 {n}：応募先は apply_tel（電話番号）か apply_mail（メールアドレス）')
        for x in j['photos']:
            if not re.fullmatch(f'{n}/[a-z0-9-]+\\.jpg',x.get('file','')) or not x.get('alt') or not x.get('ok'):raise SystemExit(f'求人 {n}：写真は file（{n}/1.jpg の形）・alt（説明）・ok（事業所が掲載を認めた日）が必要')
            datetime.date.fromisoformat(x['ok']);x['wh']=jpg(os.path.join(os.path.dirname(path or HERE+'/jobs.json'),x.get('dir','../photos'),x['file']))
        for k in('posted','until','confirmed'):datetime.date.fromisoformat(j[k])
        seen.add(n)
        if j['until']>=today:out.append(j)
    return sorted(out,key=lambda j:j['posted'],reverse=True)
CSS='''.jf{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 20px;margin:6px 0 16px}main>.jobs,main>.jf{max-width:none}@media(max-width:700px){.jf{grid-template-columns:minmax(0,1fr)}}
.jf label{font-size:15px;font-weight:700}.jf select{display:block;width:100%;font:inherit;font-weight:400;font-size:17px;min-height:52px;padding:0 14px;margin-top:4px;border:2px solid var(--ink);border-radius:12px;background:#fff;color:var(--ink)}.jf .c6{grid-column:1/-1;display:flex;align-items:center;gap:12px;min-height:44px;font-weight:400;font-size:17px;cursor:pointer}.jf input{width:24px;height:24px;margin:0;accent-color:var(--ac)}
.job{border-top:2px solid var(--ink);padding:20px 0 26px;color:inherit;text-decoration:none}.job[hidden]{display:none}.job h3{font-size:22px;margin:0 0 2px}.job:hover h3{color:var(--ac)}.job p{margin:0 0 8px}.job .pay{font-weight:700;font-size:19px}.job .f{font-size:16px;color:var(--sub);margin:0}.mi{background:#ffd95a;color:var(--ink);padding:12px 16px;font-weight:700}
main>.ph{max-width:none}.ph{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;margin:26px 0 30px}.ph figure{margin:0;grid-column:span 2}.ph figure:first-child{grid-column:1/-1}.ph img{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;border-radius:14px}.ph figure:first-child img{aspect-ratio:16/8}.ph figcaption{font-size:15px;line-height:1.6;color:var(--sub);margin-top:6px}@media(max-width:700px){.ph figure{grid-column:span 3}.ph figure:first-child img{aspect-ratio:3/2}}
.job{display:grid;grid-template-columns:240px minmax(0,1fr);gap:4px 26px;align-items:start}.job img{width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;border-radius:12px;display:block}@media(max-width:700px){.job{grid-template-columns:minmax(0,1fr);gap:14px}}
.day{list-style:none;padding:0}.day li{display:grid;grid-template-columns:4.2em minmax(0,1fr);gap:12px;padding:12px 0;margin:0;border-top:1px solid var(--ln)}.ap{border:2px solid var(--ink);border-radius:16px;padding:20px 22px 6px;margin:26px 0}.ap p{margin-bottom:12px}.ap .go{margin:0 10px 12px 0;overflow-wrap:anywhere}main>.fm{max-width:none}.fm iframe{display:block;width:100%;height:1100px;border:2px solid var(--ln);border-radius:16px}
.t td{overflow-wrap:anywhere}.jd th{width:36%}.jd tr:first-child th{font-size:16px;color:var(--ink);font-weight:700;padding-block:14px}'''
def tbl(rows):return '<div class="t jd"><table>'+''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a,b in rows)+'</table></div>'
def ymd(s):d=datetime.date.fromisoformat(s);return f'{d.year}年{d.month}月{d.day}日'
MIHON='<p class="mi">これは見本です。実在する求人ではありません。</p>'
def img(x,lazy=False):return f'<img src="/photos/{x["file"]}" width="{x["wh"][0]}" height="{x["wh"][1]}" alt="{e(x["alt"])}"{" loading=lazy" if lazy else ""}>'
def card(j):
    f=[j['emp'],ONC[j['oncall']]]+(['60代の職員がいる'] if j.get('has60') else [])
    return f'<a class="job" href="/jobs/{j["id"]}/" data-p="{j["pref"]}" data-e="{j["emp"]}" data-o="{j["oncall"]}" data-s="{1 if j.get("has60") else 0}" data-u="{j["until"]}">{img(j["photos"][0],True)}<div><h3>{e(j["title"])}</h3><p>{e(j["station"])}（{j["pref"]}{e(j["city"])}）</p><p class="pay">{e(j["pay"])}</p><p class="f">{"・".join(f)}</p></div></a>'
def listing(js):
    """求人があれば検索つきの一覧、なければ、ないことをそのまま書く"""
    if not js:return '<h2 id="jobs">掲載中の求人</h2><p>いま掲載している求人はありません。事業所からの掲載を受け付け、届いたものから載せます。お急ぎの方のために、<a href="/guide/oncall-nashi/#find">ほかの探し方</a>もまとめています。</p>'
    ps=[p for p in PREF if any(j['pref']==p for j in js)]
    op=lambda xs:'<option value="">すべて</option>'+''.join(f'<option value="{a}">{b}</option>' for a,b in xs)
    return f'''<h2 id="jobs">求人をさがす</h2><div class="jf"><label>都道府県<select id="fp">{op((p,p) for p in ps)}</select></label><label>働き方<select id="fe">{op((k,k) for k in EMP)}</select></label><label>オンコール<select id="fo">{op((k,v[5:] if k!="選べる" else "選べる") for k,v in ONC.items())}</select></label><label class="c6"><input type="checkbox" id="fs">60代の職員がいる職場だけ</label></div><p id="cnt" aria-live="polite"></p><div class="jobs">{"".join(map(card,js))}</div>'''+'''<script>(()=>{const $=i=>document.getElementById(i),t=new Date(Date.now()+324e5).toISOString().slice(0,10),a=[...document.querySelectorAll('.job')],r=()=>{let n=0;for(const x of a){const d=x.dataset,k=d.u>=t&&(!$('fp').value||d.p===$('fp').value)&&(!$('fe').value||d.e===$('fe').value)&&(!$('fo').value||d.o===$('fo').value)&&(!$('fs').checked||d.s==='1');x.hidden=!k;n+=k}$('cnt').textContent=n?n+'件の求人があります。':'条件に合う求人はありません。条件をゆるめてみてください。'};for(const i of['fp','fe','fo','fs'])$(i).addEventListener('change',r);r()})()</script>'''
def page(j,sample=False):
    t,m=j.get('apply_tel'),j.get('apply_mail')
    go=(f'<a class="go" href="tel:{t}">{t} に電話する</a>' if t else '')+(f'<a class="go" href="mailto:{e(m)}">{e(m)}</a>' if m else '')
    ap=lambda i:f'<div class="ap" id="{i}"><p><b>応募・問い合わせは、事業所へ直接</b></p>{go}<p class="n">{e(j["contact"])}。「訪問看護の求人サイトを見た」と伝えてください。このサイトは、応募する人の情報を受け取りません。</p></div>'
    ph='<div class="ph">'+''.join(f'<figure>{img(x)}<figcaption>{e(x["alt"])}</figcaption></figure>' for x in j['photos'])+'</div>'
    body=(MIHON if sample else '')+f'<h1>{e(j["title"])}</h1><p>{e(j["station"])}（{j["pref"]}{e(j["city"])}）</p><p id="end" class="mi" hidden>この求人の掲載は終わりました。</p>{ph}<div class="k"><ul><li><b>{e(j["pay"])}</b></li><li>{j["emp"]}・{ONC[j["oncall"]]}</li><li>{e(j["hours"])}</li></ul></div>{ap("ap")}'
    body+='<h2>どんな事業所か</h2>'+''.join(f'<p>{e(x)}</p>' for x in j['intro'].split('\n') if x)
    if j.get('day'):body+='<h2>1日の流れ</h2><ol class="day">'+''.join(f'<li><b>{e(h)}</b><span>{e(x)}</span></li>' for h,x in j['day'])+'</ol>'
    body+='<h2>働き方の実際</h2>'+tbl((l,e(j.get(k) or '回答なし。面接で確かめてください')) for k,l in REAL)
    body+='<h2>募集の内容</h2>'+tbl([(l,e(j[k])) for k,l in MUST+COND])
    ab=[(l,e(j[k])) for k,l in ABOUT if j.get(k)]
    if ab:body+='<h2>事業所の情報</h2>'+tbl(ab)
    body+=ap('ap2')
    body+=f'<p class="n">掲載日：{ymd(j["posted"])}。事業所に内容を確かめた日：{ymd(j["confirmed"])}。掲載の期限：{ymd(j["until"])}。条件が変わっていることもあるので、応募のときに必ず確かめてください。</p><a href="/check/">面接で聞く質問リストを作る</a>'
    body+=f'<script>if(new Date(Date.now()+324e5).toISOString().slice(0,10)>"{j["until"]}"){{document.getElementById("end").hidden=false;for(const i of["ap","ap2"])document.getElementById(i).hidden=true}}</script>'
    ld=None if sample else {'image':['https://kango.shiokonbu.com/photos/'+x['file'] for x in j['photos']],'@context':'https://schema.org','@type':'JobPosting','title':j['title'],'description':''.join(f'<p>{l}：{e(j[k])}</p>' for k,l in MUST+COND),'datePosted':j['posted'],'validThrough':j['until']+'T23:59:59+09:00','employmentType':EMP[j['emp']],'directApply':False,'hiringOrganization':{'@type':'Organization','name':j['employer']},'jobLocation':{'@type':'Place','address':{'@type':'PostalAddress','addressCountry':'JP','addressRegion':j['pref'],'addressLocality':j['city'],'streetAddress':j['workplace']}},'baseSalary':{'@type':'MonetaryAmount','currency':'JPY','value':{'@type':'QuantitativeValue','minValue':j['pay_min'],**({'maxValue':j['pay_max']} if j.get('pay_max') else {}),'unitText':{'時給':'HOUR','月給':'MONTH'}[j['pay_unit']]}}}
    return(f'/jobs/{j["id"]}/',f'{j["title"]}｜{j["station"]}（{j["pref"]}{j["city"]}）の訪問看護の求人',f'{j["station"]}（{j["pref"]}{j["city"]}）の訪問看護の求人。{j["emp"]}、{ONC[j["oncall"]]}、{j["pay"]}。',body,ld)
def photos(js,out,base=None):
    for j in js:
        for x in j['photos']:
            d=f'{out}/photos/{x["file"]}';os.makedirs(os.path.dirname(d),exist_ok=True);shutil.copyfile(os.path.join(base or HERE,x.get('dir','../photos'),x['file']),d)
def keisai():
    uk='<a class="go" href="#form">掲載を申し込む</a>' if UKETSUKE else '<p class="mi">申し込みの受付は準備中です。</p>'
    fm=f'<h2 id="form">掲載の申し込み</h2><p>この画面で書いて送れます。ご担当者の名前とメールアドレスは、内容の確認と掲載の連絡だけに使い、サイトには載せません。フォームはGoogleのしくみを使っています。</p><div class="fm"><iframe src="{e(UKETSUKE)}?embedded=true" title="掲載の申し込みフォーム" loading="lazy"></iframe></div>' if UKETSUKE else ''
    li=lambda xs:'<ul>'+''.join(f'<li>{l}</li>' for _,l in xs)+'</ul>'
    return('/keisai/','訪問看護の求人を無料で掲載｜事業所の方へ','訪問看護ステーションの求人を無料で掲載できます。必要な項目、掲載までの流れ、載せられない求人をまとめました。',
    '<h1>訪問看護の求人を、無料で掲載できます</h1><p>掲載料も、採用が決まったときの費用もかかりません。応募は、事業所へ直接届きます。</p>'+uk+
    '<h2>掲載までの流れ</h2><ol><li>申し込みフォームに、下の項目を書いて送る</li><li>こちらで、事業所が実在することと、内容に足りないところがないかを確かめる</li><li>サイトに載せる。掲載の期限は最長3か月で、続けるときは内容を確かめ直す</li></ol>'
    '<h2>必ず書いていただくこと</h2>'+li(MUST+COND)+
    '<h2>答えるほど、選ばれやすくなること</h2><p>看護師が面接で聞きたいことです。答えがない項目は「回答なし」と表示します。</p>'+li(REAL)+
    '<h2>写真と、事業所の紹介</h2><p>求人ページには、写真（1枚から6枚）と、事業所の紹介、1日の流れを載せます。写真は、申し込みのあとにお送りするメールへ返信する形で受け取ります。</p><ul><li>事務所の中、訪問に使う車や自転車、職員の様子など</li><li>職員が写るときは、本人の了解を得たもの</li><li>利用者さんやご家族、自宅、名前や記録が写っていないもの</li></ul>'
    '<h2>載せられない求人</h2><ul><li>募集する会社の名前、住所、連絡先のどれかがないもの</li><li>実際の条件と違うもの、募集が終わったもの</li><li>年齢や性別を、法律で認められた理由なく限るもの</li><li>紹介会社や派遣会社が出すもの（いまは事業所からの直接の募集だけを載せています）</li></ul>'
    '<h2>変更と終了</h2><p>条件が変わったとき、採用が決まったときは、すぐにお知らせください。確かめられない求人は、期限の前でも掲載をやめます。</p>'+fm,None)
