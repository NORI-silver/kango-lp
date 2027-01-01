"""求人の一覧・求人ページ・掲載案内を作る。求人は tools/jobs.json に1件ずつ書く（書き方は README）。
応募は事業所が直接受ける。このサイトは応募者の情報を受け取らない。"""
import json,os,re,html,datetime,shutil,struct
HERE=os.path.dirname(os.path.abspath(__file__));e=lambda s:html.escape(str(s))
# 掲載の受付先（フォームのURL）。空のあいだは、受付の準備中と表示する
UKETSUKE='https://docs.google.com/forms/d/e/1FAIpQLSdbrZqWnYrMaivqZ5QtJz9TObJrJ1oMrzrBdgiDygsPDbg8zQ/viewform'
EMP={'常勤':'FULL_TIME','パート':'PART_TIME'}
ONC={'なし':'オンコールなし','選べる':'オンコールは選べる','応相談':'オンコール応相談（免除未確認）','要確認':'オンコール要確認','あり':'オンコールあり'}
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
TOWN=json.load(open(HERE+'/town.json',encoding='utf-8'));MAP=json.load(open(HERE+'/tokyo-map.json',encoding='utf-8'))
def town(j):
    """街のイメージ写真（事業所の写真ではない）。town.json に決めていない求人は、idから同じ1枚を選ぶ"""
    k=list(TOWN['src']);return f'/img/town/{TOWN["by"].get(j["id"],k[sum(map(ord,j["id"]))%len(k)])}.jpg'
def pay0(j):
    """短い賃金。くわしい条件は求人ページに全文を出す"""
    p=re.sub('^正看護師：','',j['pay']);t=re.split('（|。|と、|、(?=[^0-9])|＋',p)[0]
    return t+('ほか' if re.match('時給[^（。]*と、',p) else '')
def pay1(j):
    """カード用。固定残業を含むときは、そのことも書く"""
    return f'<b>{e(pay0(j))}</b>'+(' 固定残業込み' if re.search('(固定残業|みなし残業)[^な]*含む',j['pay']) else '')
def pic(j):
    if j.get('photos'):return f'<div class="im">{img(j["photos"][0],True)}'
    return f'<div class="im"><img src="{town(j)}" width="840" height="800" alt="" loading="lazy"><span class="ima">イメージ</span>'
def card(j):
    d={'i':j['id'],'p':j['pref'],'c':j['city'],'e':j['emp'],'o':j['oncall'],'t':'|'.join(tags(j)),'d':j['posted'],'u':j['until']}
    bd='<span class="new on">オンコールなし</span>' if j['oncall']=='なし' else '<span class="new" hidden>新着</span>'
    return f'<article class="job" {" ".join(f'data-{k}="{e(v)}"' for k,v in d.items())}>{pic(j)}{bd}<button type="button" class="ht" aria-pressed="false" aria-label="お気に入り：{e(j["title"])}">{HT}</button></div><h4><a href="/jobs/{j["id"]}/">{e(j["title"])}</a></h4><p class="wh"><span>{e(j["city"])} · {j["emp"]}</span>{"" if j["oncall"]=="なし" else "<span>"+ONC[j["oncall"]]+"</span>"}</p><p class="pay">{pay1(j)}</p></article>'
I=lambda p:f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
IC={'pin':I('<path d="M12 21s7-6.200 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>'),'moon':I('<path d="M20 14.500A8.500 8.500 0 0 1 9.500 4 8.500 8.500 0 1 0 20 14.500z"/>'),'sun':I('<circle cx="12" cy="12" r="4"/><path d="M12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400"/>'),'bike':I('<circle cx="5.500" cy="16.500" r="3.800"/><circle cx="18.500" cy="16.500" r="3.800"/><path d="M5.500 16.500 9 9h6l3.500 7.500M9 9l3.500 7.500L15 9M8 6.500h2.500M15 9l-.700-3H17"/>'),'car':I('<path d="M4 16v-4l2-5.500h12l2 5.500v4zM4 12h16M6 16v2.500M18 16v2.500"/><path d="M7.500 14h.1M16.500 14h.1"/>'),'two':I('<circle cx="8.500" cy="8" r="3"/><circle cx="16.500" cy="9" r="2.500"/><path d="M3 19c0-3.500 2.500-5.500 5.500-5.500S14 15.500 14 19M15.500 14c3 0 5.500 1.500 5.500 5"/>'),'time':I('<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>'),'share':I('<path d="M12 15V3.500M7.500 8 12 3.500 16.500 8M5 13v7h14v-7"/>'),'back':I('<path d="M20 12H4M11 5l-7 7 7 7"/>')}
# 特徴のボタンの短い名前と絵（2色）
_c=lambda p:f'<svg viewBox="0 0 32 32" aria-hidden="true">{p}</svg>'
CHIP={'fav':('お気に入り',_c('<path d="M16 28C7 21 3 16.500 3 11a7 7 0 0 1 13-3.600A7 7 0 0 1 29 11c0 5.500-4 10-13 17z" fill="#d9434e"/>')),
'自転車で訪問':('自転車',_c('<circle cx="7.500" cy="21" r="5.500" fill="#fff" stroke="#33464c" stroke-width="2.200"/><circle cx="24.500" cy="21" r="5.500" fill="#fff" stroke="#33464c" stroke-width="2.200"/><path d="M7.500 21 12 11h8l4.500 10M12 11l5 10 3-10M20 11l-1-4h3.500" fill="none" stroke="#2b8a86" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/><path d="M9.500 9h5" stroke="#33464c" stroke-width="2.800" stroke-linecap="round"/>')),
'車で訪問':('車',_c('<path d="M4 21v-6l3.500-7.500h17L28 15v6z" fill="#e9a13b"/><path d="M8 14l2-4.500h5V14zM17 14V9.500h5l2 4.500z" fill="#dff0f5"/><rect x="3" y="19" width="26" height="3.500" rx="1.500" fill="#c67f1f"/><circle cx="9.500" cy="23" r="3.200" fill="#33464c"/><circle cx="22.500" cy="23" r="3.200" fill="#33464c"/>')),
'短い時間で働ける':('短い時間',_c('<circle cx="16" cy="16" r="12" fill="#fff" stroke="#33464c" stroke-width="2.200"/><path d="M16 16V6.500A9.500 9.500 0 0 1 25.500 16z" fill="#ef8b6b"/><path d="M16 9v7h5" fill="none" stroke="#33464c" stroke-width="2.200" stroke-linecap="round"/>')),
'ブランクのある人も応募できる':('ブランクOK',_c('<path d="M16 28V14" stroke="#7b5a3a" stroke-width="2.500" stroke-linecap="round"/><path d="M16 16C8 16 5 11 5 5c7 0 11 4 11 11z" fill="#6fb06a"/><path d="M16 19c0-6 4-9 10.500-9 0 6-3.500 9-10.500 9z" fill="#8cc887"/>')),
'精神科の訪問が多い':('精神科',_c('<path d="M4 7.500A3.500 3.500 0 0 1 7.500 4h17A3.500 3.500 0 0 1 28 7.500v11a3.500 3.500 0 0 1-3.500 3.500H15l-7 6v-6h-.500A3.500 3.500 0 0 1 4 18.500z" fill="#7fa9d6"/><path d="M16 18c-4-3-6-5-6-7.200a3 3 0 0 1 6-1 3 3 0 0 1 6 1C22 13 20 15 16 18z" fill="#fff"/>')),
'小児の訪問がある':('小児',_c('<circle cx="16" cy="16" r="11.500" fill="#f8d9b8"/><path d="M16 4.500c3 0 3.500 3.500.500 4" fill="none" stroke="#7b5a3a" stroke-width="2.200" stroke-linecap="round"/><circle cx="12" cy="16" r="1.600" fill="#33464c"/><circle cx="20" cy="16" r="1.600" fill="#33464c"/><path d="M12.500 20c2 2.300 5 2.300 7 0" fill="none" stroke="#d9635b" stroke-width="2.200" stroke-linecap="round"/>')),
'60':('60代の職員',_c('<circle cx="16" cy="16" r="12" fill="#cfe3df"/><text x="16" y="21" text-anchor="middle" font-size="13" font-weight="700" fill="#20565b" font-family="sans-serif">60</text>'))}
def areas(js):
    """地域からさがす。形は国土数値情報（行政区域）を加工したもの"""
    n={}
    for j in js:
        if j['pref']=='東京都' and j['city'] in MAP:n[j['city']]=n.get(j['city'],0)+1
    if len(n)<3:return''
    def t(c):
        a,b,x,y=MAP[c]['b'];return f'<button type="button" class="pl" value="東京都|{c}"><i><svg viewBox="{a} {b} {x-a} {y-b}" aria-hidden="true"><path d="{MAP[c]["d"]}"/></svg></i><b>{c}</b><span>{n[c]}件</span></button>'
    return f'<section class="rw ar1"><div class="hd"><h3>地域からさがす</h3><div class="ar"><button type="button" aria-label="前へ">‹</button><button type="button" aria-label="次へ">›</button></div></div><div class="ln ar2">'+''.join(map(t,sorted(n,key=lambda c:(-n[c],c[-1]!='区',c))))+'</div></section>'
def listing(js):
    """求人があれば検索つきの一覧、なければ、ないことをそのまま書く。動きは tools/find.js"""
    if not js:return '<h2 id="jobs" class="wide">掲載中の求人</h2><div class="none wide"><p>いま掲載している求人はありません。事業所からの掲載を受け付け、届いたものから載せます。</p><a class="sub" href="/guide/oncall-nashi/#find">お急ぎの方へ、ほかの探し方</a></div>'
    n=lambda f:sum(map(f,js))
    pl=[]
    for p in PREF:
        cs=sorted({j['city'] for j in js if j['pref']==p})
        if cs:pl.append((p,p,p,n(lambda j:j['pref']==p),''))
        if len(cs)>1:pl+=[(f'{p}|{c}',c,p+c,n(lambda j:(j['pref'],j['city'])==(p,c)),' class="ct2"') for c in cs]
    hint={'なし':'夜と休日の当番がない','選べる':'当番に入るかどうかを選べる','応相談':'当番の有無は相談。免除は未確認','要確認':'当番の有無・免除は要確認','あり':'当番がある。回数と手当も載せています'}
    def field(k,lb,xs):
        ops=''.join(f'<label{c}><input type="radio" name="{k}" value="{e(v)}" data-n="{e(nm)}"><span>{e(t)}</span><small>{h}</small></label>' for v,t,nm,h,c in xs)
        return f'<div class="fi" data-k="{k}"><button type="button" class="op" aria-expanded="false" aria-controls="pop-{k}"><b>{lb}</b><span></span></button><div class="pop" id="pop-{k}" role="radiogroup" aria-label="{lb}" hidden>{ops}</div></div>'
    F=field('p','地域',[('','すべての地域','すべての地域',f'{len(js)}件','')]+[(v,t,m,f'{c}件',k) for v,t,m,c,k in pl])
    F+=field('e','働き方',[('','常勤もパートも','常勤もパートも','','')]+[(k,k,k,f'{n(lambda j:j["emp"]==k)}件','') for k in EMP])
    F+=field('o','オンコール',[('','こだわらない','こだわらない','','')]+[(k,v.replace('オンコール','').replace('は','') if k=='選べる' else k,v,hint[k],'') for k,v in ONC.items()])
    use={t for j in js for t in tags(j)}
    ch=''.join(f'<button type="button" value="{k}" data-r="{r}" aria-pressed="false">{CHIP[k][1]}{CHIP[k][0]}</button>' for k,t,r in[('60','60代の職員がいる','60代の職員がいる職場')]+[(a,a,b) for a,b in TAGS] if k in use)
    SE='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/></svg>'
    return f'''<section id="jobs" class="find bleed"><h2 class="vh">求人をさがす</h2><form class="sb" role="search"><button type="button" class="mo">{SE}<b>求人をさがす</b><span></span></button><div class="ba"><div class="sh"><b>求人をさがす</b><button type="button" class="x" aria-label="閉じる">×</button></div>{F}<div class="ft"><button type="button" class="clr">条件を消す</button><button class="se" aria-label="検索">{SE}<i></i></button></div></div></form>
<div class="ch" role="group" aria-label="特徴でしぼり込む"><button type="button" value="fav" aria-pressed="false" hidden>{CHIP['fav'][1]}お気に入り</button>{ch}</div>
<div class="res" hidden><p id="cnt" aria-live="polite"></p><button type="button" class="clr">条件をすべて消す</button><p class="fn n" hidden>お気に入りは、この端末の中だけに保存しています。</p></div><div class="rows">{areas(js)}</div><div class="jobs">{"".join(map(card,js))}</div></section>'''+'<script>'+open(HERE+'/find.js',encoding='utf-8').read()+'</script>'
WEBNOTE='公式の採用ページに出ている内容を、このサイトがまとめたものです。事業所から依頼を受けた掲載ではありません。'
def gr(xs):return '<dl class="gr">'+''.join(f'<div><dt>{l}</dt><dd>{v}</dd></div>' for l,v in xs)+'</dl>'
def tmap(j,cls,box):
    return f'<svg class="{cls}" viewBox="{box}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{e(j["city"])}の場所">'+''.join(f'<path d="{v["d"]}"/>' for c,v in MAP.items() if c!=j['city'])+f'<path class="me" d="{MAP[j["city"]]["d"]}"/></svg>'
def near(j,js):
    from toi import PLACE as P
    q=P.get(j['city']);k=lambda x:(x['emp']!=j['emp'])*4+((P[x['city']][0]-q[0])*111)**2+((P[x['city']][1]-q[1])*90)**2 if q and x['city'] in P else 1e9
    return sorted((x for x in js if x['id']!=j['id'] and x['pref']==j['pref']),key=k)[:10]
def page(j,sample=False,js=()):
    """求人ページ。左に写真と数字、右に要点と問い合わせ。スマホは写真を横に送り、下に問い合わせのボタンが浮かぶ"""
    w=bool(j.get('src'));t,m=j.get('apply_tel'),j.get('apply_mail');on=j['oncall'];c=j['city'];im=c in MAP and j['pref']=='東京都'
    short=lambda s,n=24:s if len(s)<=n else re.split('。|（',s)[0]
    oc=j.get('oncall_count')
    if im:
        x0,y0,x1,y1=MAP[c]['b'];r=max(x1-x0,y1-y0)*.95+55;cx,cy=(x0+x1)/2,(y0+y1)/2;bx=f'{cx-r:.0f} {cy-r*.8:.0f} {2*r:.0f} {2*r:.0f}';R=max(170,r);wd=f'{cx-R*1.3:.0f} {cy-R*.65:.0f} {R*2.6:.0f} {R*1.3:.0f}'
    if j.get('photos'):ph=''.join(f'<figure>{img(x)}</figure>' for x in j['photos'][:4]);n=len(j['photos'][:4])
    else:
        fs=[f'<figure><img src="{town(j)}" width="840" height="800" alt="" fetchpriority="high"><span class="ima">街のイメージ。事業所の写真ではありません</span></figure>']
        if im:fs.append(f'<div class="fc a">{tmap(j,"mp",bx)}<small>働く地域</small><b>{e(c)}</b></div>')
        fs.append(f'<div class="fc b{ {"なし":" day","選べる":" sel"}.get(on,"")}">{IC["sun" if on=="なし" else "moon"].replace("<svg ","<svg class=sy fill=none stroke=currentColor stroke-width=1.300 stroke-linecap=round stroke-linejoin=round ")}<small>夜の当番（オンコール）</small><b>{e({"なし":"なし","選べる":"入るかどうかを選べる","応相談":"応相談（免除未確認）","要確認":"要確認"}.get(on) or (short(oc,18) if oc and re.search("[0-9]",oc) else "あり"))}</b></div>')
        fs.append(f'<div class="fc c">{IC["time"].replace("<svg ","<svg class=sy fill=none stroke=currentColor stroke-width=1.300 stroke-linecap=round stroke-linejoin=round ")}<small>賃金</small><b>{e(pay0(j))}</b></div>')
        ph=''.join(fs[:4] if len(fs)>3 else fs);n=len(fs)
    ht=f'<button type="button" class="ht" aria-pressed="false" aria-label="お気に入り">{HT}</button>';sr=f'<button type="button" class="sr" aria-label="このページを共有する">{IC["share"]}</button>'
    mv=j.get('move');fa=[(e(re.sub('訪問看護|リハビリ|ステーション|[ 　]|[A-Za-z]','',j['station'])[:1] or '訪'),j['station'],j.get('employer') or ''),(IC['pin'],j['pref']+c,j.get('access') or j['workplace']),(IC['sun' if on=='なし' else 'moon'],ONC[on],oc if oc and oc!='なし' else '' if on=='なし' else '回数は採用ページに記載なし' if w else '')]
    if mv:fa.append((IC['car' if '車' in mv.replace('自転車','') else 'bike'],'訪問の移動',mv))
    if j.get('accompany'):fa.append((IC['two'],'1人で訪問するまで',j['accompany']))
    cta=f'<div class="cta"><p><b>{e(pay0(j))}</b>{j["emp"]}</p><a class="go" href="/toi/#{j["id"]}">問い合わせる</a></div>'
    tg=tags(j);tg=['60代の職員がいる' if x=='60' else x for x in tg]
    b=(MIHON if sample else '')+f'<div class="dh"><a class="bk0" href="/#jobs" aria-label="一覧へ戻る">{IC["back"]}</a><span class="t0">{e(c)}</span><div>{sr}{ht}</div></div><p id="end" class="mi live0" hidden>この求人の掲載は終わりました。</p><div class="dt wide"><div class="ga"><div class="gl" tabindex="0" aria-label="写真と、求人の要点">{ph}</div><div class="dots" aria-hidden="true">{"<i class=on></i>"+"<i></i>"*(n-1)}</div></div>'
    b+=f'<div class="sd"><h1>{e(j["title"])}</h1><p class="su">{e(j["station"])}<br>{j["pref"]}{e(c)}</p><p class="me2">{j["emp"]} · {ONC[on]}</p><div class="ib">{sr}{ht}</div>'+(f'<p class="tg">{"".join(f"<span>{e(x)}</span>" for x in tg)}</p>' if tg else '<p class="tg"></p>')+'<ul class="fa">'+''.join(f'<li><i>{i}</i><div><b>{e(h)}</b>{f"<span>{e(x)}</span>" if x else ""}</div></li>' for i,h,x in fa)+f'</ul><div class="live">{cta}</div></div><div class="mo2">'
    if w:b+=f'<section><p class="mi">{WEBNOTE}</p></section>'
    if j.get('intro'):b+='<section><h2>どんな事業所か</h2>'+''.join(f'<p>{e(x)}</p>' for x in j['intro'].split('\n') if x)+'</section>'
    if j.get('day'):b+='<section><h2>1日の流れ</h2><ol class="day">'+''.join(f'<li><b>{e(h)}</b><span>{e(x)}</span></li>' for h,x in j['day'])+'</ol></section>'
    no=[l for k,l in REAL if not j.get(k)]
    b+='<section><h2>働き方の実際</h2>'+gr([(l,e(j[k])) for k,l in REAL if j.get(k)])+(f'<p class="no"><b>{"採用ページに書かれていないこと" if w else "回答のなかったこと"}</b>{"、".join(no)}。応募の前に確かめてください。</p>' if no else '')+'</section>'
    b+='<section><h2>募集の内容</h2>'+gr([(l,e(j[k])) for k,l in [*MUST,*COND] if j.get(k)])+'</section>'
    ab=[(l,e(j[k])) for k,l in ABOUT if j.get(k)]
    if ab:b+='<section><h2>事業所の情報</h2>'+gr(ab)+'</section>'
    if im:b+=f'<section><h2>働く地域</h2><div class="ma">{tmap(j,"",wd)}</div><p style="margin:14px 0 0"><b>{j["pref"]}{e(c)}</b><br>{e(j["workplace"])}</p></section>'
    li=(f'<a class="go" href="{e(j["src"])}" rel="noopener">公式の採用ページを見る<span>›</span></a>' if w else '')+(f'<a href="tel:{t}">電話する<span>{t}</span></a>' if t else '')+(f'<a href="mailto:{e(m)}">メールを送る<span>{e(m)}</span></a>' if m else '')
    b+=f'<section class="live"><h2>応募・問い合わせ</h2><div class="ct3">{li}</div><p class="n">応募は、事業所へ直接お願いします。このサイトは、応募する人の情報を受け取りません。</p><a class="sub" href="/check/">面接で聞く質問リストを作る</a></section><section>'
    if m and j.get('apply_mail_src') and j.get('apply_mail_confirmed'):b+=f'<p class="n">応募用メールの出典：<a href="{e(j["apply_mail_src"])}" rel="noopener">公式の採用案内</a>（確認日：{ymd(j["apply_mail_confirmed"])}）。</p>'
    b+=(f'<p class="n">採用ページを確かめた日：{ymd(j["confirmed"])}。掲載の期限：{ymd(j["until"])}。載せていない条件や、変わっている条件があるかもしれません。応募の前に、必ず公式の採用ページと事業所で確かめてください。</p><p class="n">事業所の方へ：内容の訂正や掲載の取りやめは、<a href="/contact/">お問い合わせフォーム</a>からお知らせください。すぐに直すか、取り下げます。写真や職場の紹介を加えることも、無料でできます。</p>' if w else f'<p class="n">掲載日：{ymd(j["posted"])}。事業所に内容を確かめた日：{ymd(j["confirmed"])}。掲載の期限：{ymd(j["until"])}。条件が変わっていることもあるので、応募のときに必ず確かめてください。</p>')+(f'<p class="n" style="margin:0">地図：<a href="https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-v3_0.html">「国土数値情報（行政区域データ）」（国土交通省）</a>を加工して作成。</p>' if im else '')+'</section></div></div>'
    nr=near(j,js)
    if nr:b+='<section class="sm bleed"><h2>近くの求人</h2><div class="ln">'+''.join(re.sub('<button type="button" class="ht".*?</button>','',card(x)) for x in nr)+'</div></section>'
    b+=f'<div class="bar pi live">{cta}</div><p class="toast" role="status" hidden>リンクをコピーしました</p>'
    b+=f'<script>document.body.dataset.job="{j["id"]}";document.body.classList.add("job-p");if(new Date(Date.now()+324e5).toISOString().slice(0,10)>"{j["until"]}"){{document.getElementById("end").hidden=false;for(const x of document.querySelectorAll(".live"))x.hidden=true}}</script>'
    T=f'{j["title"]}｜{j["station"]}（{j["pref"]}{c}）の訪問看護の求人';Ds=f'{j["station"]}（{j["pref"]}{c}）の訪問看護の求人。{j["emp"]}、{ONC[on]}、{j["pay"]}。'
    if w:return(f'/jobs/{j["id"]}/',T,Ds+'公式の採用ページの内容をまとめました。',b)
    ld=None if sample else {'image':['https://kango.shiokonbu.com/photos/'+x['file'] for x in j['photos']],'@context':'https://schema.org','@type':'JobPosting','title':j['title'],'description':''.join(f'<p>{l}：{e(j[k])}</p>' for k,l in MUST+COND),'datePosted':j['posted'],'validThrough':j['until']+'T23:59:59+09:00','employmentType':EMP[j['emp']],'directApply':False,'hiringOrganization':{'@type':'Organization','name':j['employer']},'jobLocation':{'@type':'Place','address':{'@type':'PostalAddress','addressCountry':'JP','addressRegion':j['pref'],'addressLocality':j['city'],'streetAddress':j['workplace']}},'baseSalary':{'@type':'MonetaryAmount','currency':'JPY','value':{'@type':'QuantitativeValue','minValue':j['pay_min'],**({'maxValue':j['pay_max']} if j.get('pay_max') else {}),'unitText':{'時給':'HOUR','月給':'MONTH'}[j['pay_unit']]}}}
    return(f'/jobs/{j["id"]}/',T,Ds,b,ld)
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
