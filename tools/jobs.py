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
# しぼり込みに使う特徴（jobs.json の tags に書く。事業所の答えで確かめたものだけ）。(値, 一覧の見出し)
TAGS=[('短い時間で働ける','1日4時間から働ける'),('ブランクのある人も応募できる','ブランクのある人も応募できる'),('車で訪問','車で訪問する職場'),('自転車で訪問','自転車で訪問する職場'),('精神科の訪問が多い','精神科の訪問が多い'),('小児の訪問がある','小児の訪問がある')]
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
def load_web(path=None,today=None):
    """事業所の公式の採用ページに出ている事実だけをまとめた求人（tools/jobs-web.json）。なければ空。写真・文章は写さない"""
    path=path or os.environ.get('KANGO_WEB') or HERE+'/jobs-web.json'
    if not os.path.exists(path):return[]
    today=today or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat();out=[]
    for j in json.load(open(path,encoding='utf-8')):
        n=j.get('id','(idなし)');lack=[k for k in['id','title','station','pref','city','workplace','emp','oncall','pay','src','posted','confirmed','until'] if not j.get(k)]
        if lack or j.get('photos') or not re.fullmatch('[a-z0-9-]+',n) or j['pref'] not in PREF or j['emp'] not in EMP or j['oncall'] not in ONC or not j['src'].startswith('https://') or set(j.get('tags',[]))-{k for k,_ in TAGS}:raise SystemExit(f'公開情報の求人 {n}：項目が足りないか、値が不正 {lack}')
        if (datetime.date.fromisoformat(j['until'])-datetime.date.fromisoformat(j['confirmed'])).days>31:raise SystemExit(f'公開情報の求人 {n}：期限は確かめた日から31日まで')
        if j['until']>=today:out.append(j)
    return out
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
        if set(j.get('tags',[]))-{k for k,_ in TAGS}:raise SystemExit(f'求人 {n}：tags にない値がある')
        t,m=j.get('apply_tel',''),j.get('apply_mail','')
        if not(t or m) or(t and not re.fullmatch(r'0[\d-]{8,12}',t)) or(m and not re.fullmatch(r'[\w.+-]+@[\w-]+(\.[\w-]+)+',m)):raise SystemExit(f'求人 {n}：応募先は apply_tel（電話番号）か apply_mail（メールアドレス）')
        for x in j.get('photos',[]):
            if not re.fullmatch(f'{n}/[a-z0-9-]+\\.jpg',x.get('file','')) or not x.get('alt') or not x.get('ok'):raise SystemExit(f'求人 {n}：写真は file（{n}/1.jpg の形）・alt（説明）・ok（事業所が掲載を認めた日）が必要')
            datetime.date.fromisoformat(x['ok']);x['wh']=jpg(os.path.join(os.path.dirname(path or HERE+'/jobs.json'),x.get('dir','../photos'),x['file']))
        for k in('posted','until','confirmed'):datetime.date.fromisoformat(j[k])
        seen.add(n)
        if j['until']>=today:out.append(j)
    return sorted(out,key=lambda j:j['posted'],reverse=True)
def tbl(rows):return '<div class="t jd"><table>'+''.join(f'<tr><th>{a}</th><td>{b}</td></tr>' for a,b in rows)+'</table></div>'
def ymd(s):d=datetime.date.fromisoformat(s);return f'{d.year}年{d.month}月{d.day}日'
MIHON='<p class="mi wide">これは見本です。実在する求人ではありません。</p>'
def img(x,lazy=False):return f'<img src="/photos/{x["file"]}" width="{x["wh"][0]}" height="{x["wh"][1]}" alt="{e(x["alt"])}"{" loading=lazy" if lazy else ""}>'
HT='<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 28C7 21 3 16.500 3 11a7 7 0 0 1 13-3.600A7 7 0 0 1 29 11c0 5.500-4 10-13 17z"/></svg>'
def tags(j):return(['60'] if j.get('has60') else [])+j.get('tags',[])
def pic(j):
    if j.get('src'):return f'<div class="im tx t{sum(map(ord,j["city"]))%4}"><b>{e(j["city"])}</b><span>{e(j["station"])}</span>'
    return f'<div class="im">{img(j["photos"][0],True)}'
def card(j):
    d={'i':j['id'],'p':j['pref'],'c':j['city'],'e':j['emp'],'o':j['oncall'],'t':'|'.join(tags(j)),'d':j['posted'],'u':j['until']}
    return f'<article class="job" {" ".join(f'data-{k}="{e(v)}"' for k,v in d.items())}>{pic(j)}<span class="new" hidden>新着</span><button type="button" class="ht" aria-pressed="false" aria-label="お気に入り：{e(j["title"])}">{HT}</button></div><h4><a href="/jobs/{j["id"]}/">{e(j["title"])}</a></h4><p>{j["pref"]}{e(j["city"])}・{j["emp"]}</p><p>{ONC[j["oncall"]]}</p><p class="pay">{e(j["pay"])}</p></article>'
def listing(js):
    """求人があれば検索つきの一覧、なければ、ないことをそのまま書く。動きは tools/find.js"""
    if not js:return '<h2 id="jobs" class="wide">掲載中の求人</h2><div class="none wide"><p>いま掲載している求人はありません。事業所からの掲載を受け付け、届いたものから載せます。</p><a class="sub" href="/guide/oncall-nashi/#find">お急ぎの方へ、ほかの探し方</a></div>'
    n=lambda f:sum(map(f,js))
    pl=[]
    for p in PREF:
        cs=sorted({j['city'] for j in js if j['pref']==p})
        if cs:pl.append((p,p,p,n(lambda j:j['pref']==p),''))
        if len(cs)>1:pl+=[(f'{p}|{c}',c,p+c,n(lambda j:(j['pref'],j['city'])==(p,c)),' class="ct2"') for c in cs]
    hint={'なし':'夜と休日の当番がない','選べる':'当番に入るかどうかを選べる','あり':'当番がある。回数と手当も載せています'}
    def field(k,lb,xs):
        ops=''.join(f'<label{c}><input type="radio" name="{k}" value="{e(v)}" data-n="{e(nm)}"><span>{e(t)}</span><small>{h}</small></label>' for v,t,nm,h,c in xs)
        return f'<div class="fi" data-k="{k}"><button type="button" class="op" aria-expanded="false" aria-controls="pop-{k}"><b>{lb}</b><span></span></button><div class="pop" id="pop-{k}" role="radiogroup" aria-label="{lb}" hidden>{ops}</div></div>'
    F=field('p','地域',[('','すべての地域','すべての地域',f'{len(js)}件','')]+[(v,t,m,f'{c}件',k) for v,t,m,c,k in pl])
    F+=field('e','働き方',[('','常勤もパートも','常勤もパートも','','')]+[(k,k,k,f'{n(lambda j:j["emp"]==k)}件','') for k in EMP])
    F+=field('o','オンコール',[('','こだわらない','こだわらない','','')]+[(k,v.replace('オンコール','').replace('は','') if k=='選べる' else k,v,hint[k],'') for k,v in ONC.items()])
    use={t for j in js for t in tags(j)}
    ch=''.join(f'<button type="button" value="{k}" data-r="{r}" aria-pressed="false">{t}</button>' for k,t,r in[('60','60代の職員がいる','60代の職員がいる職場')]+[(a,a,b) for a,b in TAGS] if k in use)
    SE='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/></svg>'
    return f'''<section id="jobs" class="find bleed"><h2 class="vh">求人をさがす</h2><form class="sb" role="search"><button type="button" class="mo">{SE}<b>求人をさがす</b><span></span></button><div class="ba"><div class="sh"><b>求人をさがす</b><button type="button" class="x" aria-label="閉じる">×</button></div>{F}<div class="ft"><button type="button" class="clr">条件を消す</button><button class="se" aria-label="検索">{SE}<i></i></button></div></div></form>
<div class="ch" role="group" aria-label="特徴でしぼり込む"><button type="button" value="fav" aria-pressed="false" hidden>♥ お気に入り</button>{ch}</div>
<div class="res" hidden><p id="cnt" aria-live="polite"></p><button type="button" class="clr">条件をすべて消す</button><p class="fn n" hidden>お気に入りは、この端末の中だけに保存しています。</p></div><div class="rows"></div><div class="jobs">{"".join(map(card,js))}</div></section>'''+'<script>'+open(HERE+'/find.js',encoding='utf-8').read()+'</script>'
WEBNOTE='公式の採用ページに出ている内容を、このサイトがまとめたものです。事業所から依頼を受けた掲載ではありません。'
def page_web(j,sample=False):
    t=j.get('apply_tel');go=f'<a class="go" href="{e(j["src"])}" rel="noopener">公式の採用ページを見る</a>'
    ap=f'<aside class="ap" id="ap"><dl><div><dt>賃金</dt><dd class="pay">{e(j["pay"])}</dd></div><div><dt>働き方</dt><dd>{j["emp"]}・{ONC[j["oncall"]]}</dd></div></dl>{go}<a class="go ln2" href="/toi/#{j["id"]}">まとめて問い合わせる</a>'+(f'<p>電話：<a href="tel:{t}">{t}</a></p>' if t else '')+'<p class="n">応募は、事業所へ直接お願いします。このサイトは、応募する人の情報を受け取りません。</p></aside>'
    body=f'<div class="jh wide"><h1>{e(j["title"])}</h1><p>{e(j["station"])}（{j["pref"]}{e(j["city"])}）</p></div><p id="end" class="mi" hidden>この求人の掲載は終わりました。</p><p class="mi wide">{WEBNOTE}</p><div class="two wide"><div>'
    body+='<h2>働き方の実際</h2>'+tbl((l,e(j.get(k) or '採用ページに記載なし。応募の前に確かめてください')) for k,l in REAL)
    body+='<h2>募集の内容</h2>'+tbl([(l,e(j[k])) for k,l in MUST+COND if j.get(k)])
    ab=[(l,e(j[k])) for k,l in ABOUT if j.get(k)]
    if ab:body+='<h2>事業所の情報</h2>'+tbl(ab)
    if j.get("apply_mail_src") and j.get("apply_mail_confirmed"):body+=f'<p class="n">応募用メールの出典：<a href="{e(j["apply_mail_src"])}" rel="noopener">公式の採用案内</a>（確認日：{ymd(j["apply_mail_confirmed"])}）。</p>'
    body+=f'<p class="n">採用ページを確かめた日：{ymd(j["confirmed"])}。掲載の期限：{ymd(j["until"])}。載せていない条件や、変わっている条件があるかもしれません。応募の前に、必ず公式の採用ページと事業所で確かめてください。</p><p class="n">事業所の方へ：内容の訂正や掲載の取りやめは、<a href="/contact/">お問い合わせフォーム</a>からお知らせください。すぐに直すか、取り下げます。写真や職場の紹介を加えることも、無料でできます。</p><a class="sub" href="/check/">面接で聞く質問リストを作る</a></div>{ap}</div><div class="bar" id="bar">{go.replace("公式の採用ページ","公式ページ")}<a class="go ln2" href="/toi/#{j["id"]}">まとめて問い合わせる</a></div>'
    body+=f'<script>if(new Date(Date.now()+324e5).toISOString().slice(0,10)>"{j["until"]}"){{document.getElementById("end").hidden=false;for(const i of["ap","bar"])document.getElementById(i).hidden=true}}</script>'
    return(f'/jobs/{j["id"]}/',f'{j["title"]}｜{j["station"]}（{j["pref"]}{j["city"]}）の訪問看護の求人',f'{j["station"]}（{j["pref"]}{j["city"]}）の訪問看護の求人。{j["emp"]}、{ONC[j["oncall"]]}、{j["pay"]}。公式の採用ページの内容をまとめました。',body)
def page(j,sample=False):
    if j.get('src'):return page_web(j,sample)
    t,m=j.get('apply_tel'),j.get('apply_mail')
    go=(f'<a class="go" href="tel:{t}">{t} に電話する</a>' if t else '')+(f'<a class="go" href="mailto:{e(m)}">{e(m)}</a>' if m else '')
    ap=f'<aside class="ap" id="ap"><dl><div><dt>賃金</dt><dd class="pay">{e(j["pay"])}</dd></div><div><dt>働き方</dt><dd>{j["emp"]}・{ONC[j["oncall"]]}</dd></div><div><dt>勤務時間</dt><dd>{e(j["hours"])}</dd></div></dl>{go}<a class="go ln2" href="/toi/#{j["id"]}">まとめて問い合わせる</a><p class="n">応募・問い合わせは、事業所へ直接届きます。{e(j["contact"])}。「訪問看護の求人サイトを見た」と伝えてください。このサイトは、応募する人の情報を受け取りません。</p></aside>'
    ph='<div class="ph bleed">'+''.join(f'<figure>{img(x)}<figcaption>{e(x["alt"])}</figcaption></figure>' for x in j['photos'])+'</div>'
    body=(MIHON if sample else '')+f'<div class="jh wide"><h1>{e(j["title"])}</h1><p>{e(j["station"])}（{j["pref"]}{e(j["city"])}）</p></div><p id="end" class="mi" hidden>この求人の掲載は終わりました。</p>{ph}<div class="two wide"><div>'
    body+='<h2>どんな事業所か</h2>'+''.join(f'<p>{e(x)}</p>' for x in j['intro'].split('\n') if x)
    if j.get('day'):body+='<h2>1日の流れ</h2><ol class="day">'+''.join(f'<li><b>{e(h)}</b><span>{e(x)}</span></li>' for h,x in j['day'])+'</ol>'
    body+='<h2>働き方の実際</h2>'+tbl((l,e(j.get(k) or '回答なし。面接で確かめてください')) for k,l in REAL)
    body+='<h2>募集の内容</h2>'+tbl([(l,e(j[k])) for k,l in MUST+COND])
    ab=[(l,e(j[k])) for k,l in ABOUT if j.get(k)]
    if ab:body+='<h2>事業所の情報</h2>'+tbl(ab)
    body+=f'<p class="n">掲載日：{ymd(j["posted"])}。事業所に内容を確かめた日：{ymd(j["confirmed"])}。掲載の期限：{ymd(j["until"])}。条件が変わっていることもあるので、応募のときに必ず確かめてください。</p><a class="sub" href="/check/">面接で聞く質問リストを作る</a></div>{ap}</div><div class="bar" id="bar">{go.split("</a>")[0]}</a><a class="go ln2" href="/toi/#{j["id"]}">まとめて問い合わせる</a></div>'
    body+=f'<script>if(new Date(Date.now()+324e5).toISOString().slice(0,10)>"{j["until"]}"){{document.getElementById("end").hidden=false;for(const i of["ap","bar"])document.getElementById(i).hidden=true}}</script>'
    ld=None if sample else {'image':['https://kango.shiokonbu.com/photos/'+x['file'] for x in j['photos']],'@context':'https://schema.org','@type':'JobPosting','title':j['title'],'description':''.join(f'<p>{l}：{e(j[k])}</p>' for k,l in MUST+COND),'datePosted':j['posted'],'validThrough':j['until']+'T23:59:59+09:00','employmentType':EMP[j['emp']],'directApply':False,'hiringOrganization':{'@type':'Organization','name':j['employer']},'jobLocation':{'@type':'Place','address':{'@type':'PostalAddress','addressCountry':'JP','addressRegion':j['pref'],'addressLocality':j['city'],'streetAddress':j['workplace']}},'baseSalary':{'@type':'MonetaryAmount','currency':'JPY','value':{'@type':'QuantitativeValue','minValue':j['pay_min'],**({'maxValue':j['pay_max']} if j.get('pay_max') else {}),'unitText':{'時給':'HOUR','月給':'MONTH'}[j['pay_unit']]}}}
    return(f'/jobs/{j["id"]}/',f'{j["title"]}｜{j["station"]}（{j["pref"]}{j["city"]}）の訪問看護の求人',f'{j["station"]}（{j["pref"]}{j["city"]}）の訪問看護の求人。{j["emp"]}、{ONC[j["oncall"]]}、{j["pay"]}。',body,ld)
KNOW='<section class="know wide"><div><h2>求人ページで分かること</h2><p class="lead">求人票には書かれにくいことを、どの求人も同じ項目で並べています。分からない項目は、分からないとそのまま書きます。</p></div><ul>'+''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a,b in[('オンコールの回数','月に何回か。電話と出動はどのくらいか'),('オンコールの手当','待機、電話、出動のそれぞれの金額'),('出動した翌日の勤務','休めるのか、遅く出られるのか'),('1人で訪問するまでの同行','何週間いっしょに回るのか'),('1日の訪問件数','移動と記録の時間も含めて'),('移動の方法','車か、自転車か'),('60代の職員','長く働いている人がいるか')])+'</ul></section>'
def photos(js,out,base=None):
    for j in js:
        for x in j.get('photos',[]):
            d=f'{out}/photos/{x["file"]}';os.makedirs(os.path.dirname(d),exist_ok=True);shutil.copyfile(os.path.join(base or HERE,x.get('dir','../photos'),x['file']),d)
def keisai():
    uk='<a class="go" href="#form">掲載を申し込む</a>' if UKETSUKE else '<p class="mi">申し込みの受付は準備中です。</p>'
    fm=f'<h2 id="form">掲載の申し込み</h2><p>この画面で書いて送れます。ご担当者の名前とメールアドレスは、内容の確認と掲載の連絡だけに使い、サイトには載せません。フォームはGoogleのしくみを使っています。</p><div class="fm wide"><iframe src="{e(UKETSUKE)}?embedded=true" title="掲載の申し込みフォーム" loading="lazy"></iframe></div>' if UKETSUKE else ''
    li=lambda xs:'<ul class="col">'+''.join(f'<li>{l}</li>' for _,l in xs)+'</ul>'
    return('/keisai/','訪問看護の求人を無料で掲載｜事業所の方へ','訪問看護ステーションの求人を無料で掲載できます。必要な項目、掲載までの流れ、載せられない求人をまとめました。',
    '<h1>訪問看護の求人を、無料で掲載できます</h1><p>掲載料も、採用が決まったときの費用もかかりません。応募は、事業所へ直接届きます。</p>'+uk+
    '<h2>掲載までの流れ</h2><ol><li>申し込みフォームに、下の項目を書いて送る</li><li>こちらで、事業所が実在することと、内容に足りないところがないかを確かめる</li><li>サイトに載せる。掲載の期限は最長3か月で、続けるときは内容を確かめ直す</li></ol>'
    '<h2>必ず書いていただくこと</h2>'+li(MUST+COND)+
    '<h2>答えるほど、選ばれやすくなること</h2><p>看護師が面接で聞きたいことです。答えがない項目は「回答なし」と表示します。</p>'+li(REAL)+
    '<h2>写真と、事業所の紹介</h2><p>求人ページには、写真（1枚から6枚）と、事業所の紹介、1日の流れを載せます。写真は、申し込みのあとに、こちらからお送りするメールへ返信する形で受け取ります。</p><ul><li>事務所の中、訪問に使う車や自転車、職員の様子など</li><li>職員が写るときは、本人の了解を得たもの</li><li>利用者さんやご家族、自宅、名前や記録が写っていないもの</li></ul>'
    '<h2>載せられない求人</h2><ul><li>募集する会社の名前、住所、連絡先のどれかがないもの</li><li>実際の条件と違うもの、募集が終わったもの</li><li>年齢や性別を、法律で認められた理由なく限るもの</li><li>紹介会社や派遣会社が出すもの（いまは事業所からの直接の募集だけを載せています）</li></ul>'
    '<h2>変更と終了</h2><p>条件が変わったとき、採用が決まったときは、すぐに<a href="/contact/">お問い合わせフォーム</a>からお知らせください。確かめられない求人は、期限の前でも掲載をやめます。</p>'+fm,None)
