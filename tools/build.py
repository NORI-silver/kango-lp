"""サイトを組み立てる。使い方: python3 tools/build.py /tmp/site-out → 確かめてからリポジトリ直下へ上書きコピー（CNAME・.nojekyll・tools は消さない）"""
import json,html,os,shutil,re,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/site-out"
# ページごとの更新日。直したページと、足したページだけ書き足す（書かないページは 2026-12-24）
DATES={p:'2026-12-25' for p in('/','/about/','/keisai/')}
from theme import *
import jobs as J
# --sample：見本の求人で組み立てる（確認用。公開用のフォルダへコピーしない）
SAMPLE='--sample' in sys.argv
CSS='''*{box-sizing:border-box}html{color-scheme:only light;background:#fff}body{margin:0;color:#1d2326;background:#fff;font:400 17px/1.9 "Noto Sans JP","Hiragino Sans",system-ui,sans-serif}
:lang(en) body,body:lang(en){font-family:Inter,system-ui,sans-serif;line-height:1.7}
a{color:var(--ac)}.w{max-width:760px;margin:0 auto;padding:0 20px}header{border-bottom:1px solid #dfe4e4}header .w{display:flex;flex-wrap:wrap;gap:4px 22px;align-items:center;padding-top:12px;padding-bottom:12px}
header a{color:inherit;text-decoration:none;font-size:15px;display:inline-flex;align-items:center;min-height:44px}header .b{font-weight:700;font-size:18px;margin-right:auto}
h1{font-size:clamp(27px,6.4vw,40px);line-height:1.4;margin:36px 0 14px;text-wrap:balance;word-break:auto-phrase}h2{font-size:23px;line-height:1.5;margin:48px 0 12px;text-wrap:balance;word-break:auto-phrase}h3{font-size:18px;margin:26px 0 4px}p{margin:0 0 16px}
ul,ol{padding-left:1.4em;margin:0 0 18px}li{margin:6px 0}.t{overflow-x:auto;margin:0 0 20px}table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.7}th,td{text-align:left;vertical-align:top;padding:12px 14px 12px 0;border-bottom:1px solid #dfe4e4}th{font-weight:700}
.k{border:2px solid var(--ac);padding:18px 20px 4px;margin:24px 0}.k p:first-child{font-weight:700}.n{font-size:15px;color:#59646a}.go{display:inline-flex;align-items:center;min-height:50px;padding:0 24px;background:var(--ac);color:#fff;text-decoration:none;font-weight:700;margin:4px 0 18px}
.cards a{display:block;border-top:1px solid #dfe4e4;padding:18px 0;text-decoration:none;color:inherit}.cards a:last-child{border-bottom:1px solid #dfe4e4}.cards b{display:block;font-size:19px;line-height:1.5;color:var(--ac)}
label.c{display:grid;grid-template-columns:26px 1fr;gap:12px;padding:12px 0;border-bottom:1px solid #dfe4e4;cursor:pointer}label.c input{width:22px;height:22px;margin:5px 0 0;accent-color:var(--ac)}button,input[type=date]{font:inherit;min-height:50px;padding:0 20px;border:1px solid var(--ac);background:#fff;color:var(--ac);font-weight:700;border-radius:0}#o{white-space:pre-wrap;background:#f4f7f6;padding:18px 20px;margin:20px 0}
footer{border-top:1px solid #dfe4e4;margin-top:64px;padding:26px 0 44px;font-size:15px;color:#59646a}:focus-visible{outline:3px solid var(--ac);outline-offset:3px}'''
def site(out,host,lang,name,head,css,nav,foot,pages):
    shutil.rmtree(out,ignore_errors=True);e=html.escape
    for p,t,d,body,*x in pages:
        u=f'https://{host}{p}';h1=re.search(r'<h1>(.*?)</h1>',body)[1]
        ld={'@context':'https://schema.org','@type':'WebSite' if p=='/' else 'Article','name' if p=='/' else 'headline':name if p=='/' else re.sub('<.*?>','',h1),'url':u,'inLanguage':lang}
        if p!='/':ld|={'datePublished':'2026-12-24','dateModified':DATES.get(p,'2026-12-24'),'description':d}
        if x:ld=x[0] or ld
        os.makedirs(out+p,exist_ok=True)
        open(out+p+'index.html','w').write(f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<title>{e(t)}</title><meta name="description" content="{e(d)}"><link rel="canonical" href="{u}">
<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{u}"><meta property="og:site_name" content="{e(name)}"><meta property="og:type" content="{'website' if p=='/' else 'article'}">
{'<meta name="robots" content="noindex">' if SAMPLE else ''}<meta name="google-site-verification" content="MmM3OGz9LIPxBOmE4jR8GdP4vACP_FrchZwBLT3W0sM">
<script src="/assets/ga.js" defer></script>
{head}<style>{css}</style><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head>
<body><header><div class="w"><a class="b" href="/">{name}</a>{''.join(f'<a href="{a}">{b}</a>' for a,b in nav)}</div></header><main class="w">{body}</main><footer><div class="w">{foot}</div></footer></body></html>''')
    open(out+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{host}{p[0]}</loc><lastmod>{(p[4]['datePosted'] if len(p)>4 and p[4] else DATES.get(p[0],"2026-12-24"))}</lastmod></url>' for p in pages)+'</urlset>\n')
    open(out+'/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: https://{host}/sitemap.xml\n');open(out+'/CNAME','w').write(host+'\n');open(out+'/.nojekyll','w').close()
    os.makedirs(out+'/assets');open(out+'/assets/ga.js','w').write(open(HERE+'/ga.tpl.js').read().replace('__HOST__',host).replace('__TOOLS__','["b"]'))
T=lambda rows:'<div class="t"><table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 or j==0 else "td"}>{c}</{"th" if i==0 or j==0 else "td"}>' for j,c in enumerate(r))+'</tr>' for i,r in enumerate(rows))+'</table></div>'
L=lambda xs,o='ul':f'<{o}>'+''.join(f'<li>{x}</li>' for x in xs)+f'</{o}>'
JA='<h2>アクセス解析について</h2><p>サイトをよくするために、Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、道具を使った回数、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：入力した文字や、選んだ項目の中身</li><li><b>使う目的</b>：見られたページや回数を集計し、内容を直すため</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul>'
EN='<h2>Analytics and cookies</h2><p>We use Google Analytics (Google LLC, USA) to see which pages help readers.</p><ul><li><b>Sent</b>: page address, previous page, how often a tool is used, browser and device type, IP address, and an ID stored in a cookie</li><li><b>Not sent</b>: your ticks and the dates you enter</li><li><b>EU, EEA, UK and Switzerland</b>: analytics cookies are turned off by default</li><li><b>Opt out</b>: use the <a href="https://tools.google.com/dlpage/gaoptout">Google opt-out add-on</a> or block cookies in your browser</li></ul>'
# ---------- kango
JNA='https://www.nurse.or.jp/home/assets/20250624_nl02.pdf';NC='https://www.nurse-center.net/nccs/scontents/NCCS/html/pdf/2024/202_2.pdf'
SR=f'<h2>出典</h2><ul class="n"><li><a href="{NC}">日本看護協会「2024年度 ナースセンター登録データに基づく看護職の求職・求人・就職に関する分析」</a></li><li><a href="{JNA}">日本看護協会「2024年度 看護職員の賃金に関する実態調査」結果</a></li><li><a href="https://www.nurse.or.jp/nursing/assets/houmonkango-chousa2024.pdf">日本看護協会「訪問看護実態調査」（2023年3月）</a></li></ul><p class="n">確認日：2026年12月24日</p>'
FIND='<h2>求人はどこで探すか</h2>'+T([['探し方','向いている使い方'],['<a href="https://www.nurse-center.net/">eナースセンター</a>','看護協会が運営する、看護職向けの無料の職業紹介。復職の相談もできる'],['<a href="https://www.hellowork.mhlw.go.jp/">ハローワーク</a>','地元の求人を広く見る。窓口で条件の確認を頼める'],['<a href="https://www.kaigokensaku.mhlw.go.jp/">介護サービス情報公表システム</a>','国のサイト。気になる事業所の職員数や体制を、応募前に調べる'],['民間の紹介会社','条件の交渉を任せたいとき。連絡の方法と回数を、最初に伝えておく']])
QS=[['オンコールの負担','オンコールの当番は、1人あたり月に何回ですか？'],['オンコールの負担','夜間や休日の電話は、実際に月に何回ほどありますか？そのうち出動は何回ですか？'],['オンコールの負担','入職後に、オンコールへ入るようお願いされる可能性はありますか？'],['オンコールの負担','待機、電話、出動の手当は、それぞれいくらですか？'],['出動の翌日','夜中に出動した翌日の勤務は、どうなりますか？'],['教育','1人で訪問するまでに、同行訪問は何週間ありますか？'],['教育','判断に迷ったとき、訪問先から誰に相談できますか？'],['訪問の量','1日の訪問は何件ですか？移動と記録の時間は、勤務時間に入りますか？'],['移動','移動は車ですか、自転車ですか？事故のときの保険は、どうなっていますか？'],['人の定着','この1年で、入職した方と退職した方は何人ですか？'],['年齢と体力','60代のスタッフはいますか？定年と再雇用の決まりを教えてください。'],['働く日数','子どもの急病などで休むとき、訪問は誰が代わりますか？']]
qbox=''.join(f'<label class="c"><input type="checkbox" value="{html.escape(q)}"><span>{q}<br><small class="n">{k}</small></span></label>' for k,q in QS)
JOBS=J.load(J.HERE+'/jobs-sample.json' if SAMPLE else None)
kango=[
('/','訪問看護の求人｜オンコールの回数・手当・同行期間まで分かる','訪問看護の求人サイト。オンコールの回数と手当、1人で訪問するまでの同行期間、訪問件数、60代の職員がいるかまで載せます。会員登録なしで、事業所へ直接応募できます。',
f'<div class="hero full"><div><h1>夜の当番まで分かる、訪問看護の求人</h1><p>オンコールの当番は、1か月の30夜のうち平均7.7回。けれど、事業所による差は大きいです。このサイトの求人には、回数、手当、同行の期間、訪問の件数まで載せます。会員登録はいりません。応募は事業所へ直接届きます。</p>{'<a class="go" href="#jobs">求人を見る</a>' if JOBS else '<a class="go" href="/check/">面接で聞く質問リストを作る</a>'}</div>{NIGHTS}</div><p class="n" style="margin-top:26px">図の並び方は一例です。訪問看護ステーションで、オンコール待機をした人の回答の平均。回数は2024年12月のもの。手当のない人も含むとみられます。事業所による差は大きいので、面接で必ず確かめてください。<a href="{JNA}">日本看護協会の調査</a></p>'
+(J.MIHON if SAMPLE else '')+J.listing(JOBS)+FIND.replace('求人はどこで探すか','公的な窓口などで探す')+'<h2>応募の前に読むガイド</h2><div class="cards"><a href="/guide/oncall-nashi/"><b>オンコールなしの訪問看護はある？</b>3つの働き方と、求人票の読み方</a><a href="/guide/60sai/"><b>60歳からの看護師の仕事</b>体力に合う職場の選び方</a><a href="/check/"><b>面接で聞く質問リスト</b>気になるものを選んで、コピーできます</a><a href="/keisai/"><b>事業所の方へ</b>求人を無料で掲載できます</a></div>'),
('/guide/oncall-nashi/','オンコールなしの訪問看護はある？働き方3つと求人票の読み方','オンコールなしで働ける訪問看護はあります。働き方の3つの形、求人票の「オンコールなし」の読み方、面接で聞くこと、給与への影響をまとめました。',
'<h1>オンコールなしの訪問看護はある？働き方と、求人票の読み方</h1><div class="k"><p>結論</p><p>あります。多くは「日中だけのパート」か「当番を分けている事業所の常勤」です。求人票の「オンコールなし」が、いつまで、誰に当てはまるのかを面接で確かめてください。</p></div>'
'<h2>オンコールとは</h2><p>夜間や休日に、利用者さんや家族からの電話を受け、必要なら訪問する当番です。日本看護協会の調査では、夜間をオンコールで対応している事業所が90.6%でした。夜間の対応をしていない事業所は6.5%です。</p>'
'<h2>オンコールなしで働ける3つの形</h2>'+T([['形','働き方','向いている人'],['日中だけのパート','訪問は日中だけ。夜は常勤の職員が受け持つ','子育て中、復職、60歳から'],['当番を分けている事業所','希望者や管理者が夜を担い、ほかの常勤は日勤だけ','常勤で働き、夜は休みたい'],['夜間の対応をしていない事業所','事業所全体で、夜と休日の対応がない','完全に日中だけで働きたい']])
+'<h2>求人票の「オンコールなし」の読み方</h2>'+L(['<b>「オンコールなし」</b>：事業所全体のことか、その求人だけのことかを確かめる','<b>「相談可」「少なめ」</b>：入職後に増えることがある。いまの回数を数字で聞く','<b>「慣れたらお願いします」</b>：いつからか、断れるのかを聞く'])
+'<h2>給与への影響</h2><p>待機の手当は1回平均2,233円、回数は月平均7.7回でした。単純に掛けると<b>月に約1万7,000円</b>です。オンコールをしない場合は、この分がなくなると考えると比べやすくなります。電話や出動の手当は別です。</p>'
+'<h2>知っておきたい弱点</h2>'+L(['同じ常勤でも、月の収入が低くなることがある','急な状態の変化に対応する経験は、積みにくい','少ない人数に夜の負担が偏ると、職場の方針が変わることがある'])+'<a class="go" href="/check/">面接で聞く質問を選ぶ</a>'+FIND+SR),
('/guide/60sai/','60歳からの看護師の仕事｜体力に合う職場の選び方と探し方','60歳以上の看護師が働きやすい職場と、応募前に確かめたいこと。ナースセンターに登録する60歳以上の求職者は毎年1万3,000人台です。',
'<h1>60歳からの看護師の仕事。体力に合う職場の選び方</h1><div class="k"><p>結論</p><p>職場の種類よりも、「勤務時間」「夜の当番」「移動の方法」の3つで選ぶと、無理なく続けやすくなります。</p></div>'
'<h2>60歳を過ぎて仕事を探す人は、珍しくない</h2><p>都道府県のナースセンターに登録する60歳以上の求職者は、2022年度から毎年1万3,000人台で続いています。</p><p>2024年度の求人倍率は、看護職全体で2.51倍、訪問看護ステーションでは4.54倍でした。求人が多いという意味で、年齢を問わず採用されやすいという意味ではありません。</p>'
'<h2>職場ごとの、確かめたいこと</h2>'+T([['職場','合いやすい点','確かめること'],['訪問看護','日中が中心。1人とじっくり向き合える','夜の当番、車か自転車か、階段の多さ'],['介護施設','日勤のパートを選びやすい','夜間の連絡、看護師の人数、体を支える介助の量'],['クリニック','時間が決まっている','患者の数、立ち仕事の長さ'],['健診・デイサービス','急な変化への対応が比較的少ない','季節による忙しさ、早朝の勤務']])
+'<h2>応募の前に決めておくと、迷わない3つ</h2>'+L(['週に何日、何時間までなら、翌日に疲れが残らないか','できない動作（重い介助、夜の運転など）は何か','収入の目標。年金を受け取っている人は、働き方で受取額が変わることがあるため、年金事務所で確かめる'],'ol')+'<a class="go" href="/check/">面接で聞く質問を選ぶ</a>'+FIND+SR),
('/check/','訪問看護の面接で聞く質問リスト｜選んでコピーできる','訪問看護の面接で聞きたい12の質問。オンコール、同行訪問、訪問件数、退職者数など、気になるものを選んでコピーできます。',
'<h1>面接で聞く質問リスト</h1><p>気になるものを選んで、最後のボタンを押してください。5つほどに絞ると、面接で聞きやすくなります。選んだ内容は、どこにも送られません。</p>'+qbox+'''<p style="margin-top:24px"><button id="b">選んだ質問をコピーする</button></p><div id="o" hidden aria-live="polite"></div><h2>聞きにくいときの言い方</h2><p>「長く続けたいので、働き方を具体的に教えてください」と先に伝えると、条件だけを気にしている印象になりにくくなります。</p><script>document.getElementById('b').onclick=async e=>{const o=document.getElementById('o'),q=[...document.querySelectorAll('.c input:checked')].map(x=>'・'+x.value);o.hidden=false;if(!q.length){o.textContent='質問を1つ以上選んでください。';return}o.textContent=q.join('\\n');try{await navigator.clipboard.writeText(o.textContent);e.target.textContent='コピーしました'}catch{e.target.textContent='下の文を長押しでコピーしてください'}setTimeout(()=>e.target.textContent='選んだ質問をコピーする',2500)}</script>'''),
J.keisai(),*[J.page(j,SAMPLE) for j in JOBS],
('/about/','このサイトについて｜訪問看護の求人と転職ガイド','訪問看護の求人と転職ガイドの運営、求人の載せ方、記事の作り方について。',
'<h1>このサイトについて</h1>'+T([['項目','内容'],['運営','個人（SHIOKONBU）'],['していること','訪問看護の事業所から依頼を受けた求人の掲載と、転職する人のための情報提供'],['していないこと','求人のあっせん、応募の取り次ぎ、応募する人の情報の収集。応募は事業所へ直接届きます'],['求人の確かめ方','必要な項目がそろっているかを確かめ、確かめた日を求人ごとに書いています。掲載の期限は最長3か月です'],['記事の作り方','公的な調査などをAIが読んで下書きし、出典を付けています。看護の専門家による監修は、まだ受けていません'],['お金','事業所や紹介会社から、掲載料や紹介料は受け取っていません（2026年12月時点）'],['誤りの連絡','<a href="https://github.com/NORI-silver/kango-lp/issues">GitHubの連絡ページ</a>から。公開の場なので、個人情報は書かないでください']])+JA)]
site(OUT,'kango.shiokonbu.com','ja','訪問看護の求人と転職ガイド',KANGO_HEAD,KANGO_CSS+J.CSS,[('/#jobs','求人'),('/guide/oncall-nashi/','オンコール'),('/guide/60sai/','60歳から'),('/check/','質問リスト'),('/keisai/','事業所の方へ')],'<p>このサイトは求人の掲載と情報提供だけを行い、あっせんや応募の取り次ぎはしていません。条件は、必ず応募先に確かめてください。</p><p><a href="/about/">このサイトについて・アクセス解析</a></p>',kango)
