"""サイトを組み立てる。使い方: python3 tools/build.py /tmp/site-out → 確かめてからリポジトリ直下へ上書きコピー（CNAME・.nojekyll・tools は消さない）"""
import json,html,os,shutil,re,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/site-out"
# ページごとの更新日。直したページと、足したページだけ書き足す（書かないページは 2026-12-24）
DATES={p:'2026-12-25' for p in('/','/about/','/keisai/','/contact/','/toi/','/guide/oncall-nashi/','/guide/60sai/')}
DATES.update({p:"2026-12-26" for p in ['/', '/toi/', '/jobs/goodlife-chuo/', '/jobs/suehiro-adachi/', '/jobs/gift-katsushika/', '/jobs/ryujin-shinagawa/', '/jobs/goldirocks-itabashi/', '/jobs/starq-edogawa/', '/jobs/homecare-bunkyo/', '/jobs/homecare-kita/', '/jobs/kanade-ota/', '/jobs/kirameki-shinjuku-part/', '/jobs/kirameki-arakawa/']})
DATES.update({p:"2026-12-27" for p in ['/', '/toi/', '/jobs/mirumiru-minato/', '/jobs/akari-koto/', '/jobs/heartful-meguro/', '/jobs/smiloop-chiyoda/', '/jobs/ishikai-komae/', '/jobs/wakaba-inagi/', '/jobs/machida-hospital/', '/jobs/familynurse-chofu/', '/jobs/ai-tama/', '/jobs/smile-hino/']})
DATES|={p:'2026-12-27' for p in('/','/about/')}
DATES.update({p:'2026-12-27' for p in ['/', '/toi/', '/jobs/nursingcare-tachikawa/', '/jobs/ukiyo-musashino/', '/jobs/nijumaru-kodaira/', '/jobs/nijumaru-kodaira-part/', '/jobs/niji-kunitachi-part/', '/jobs/kirameki-higashiyamato/', '/jobs/kirameki-higashiyamato-week4/', '/jobs/kirameki-kiyose/']})
DATES.update({p:'2026-12-27' for p in ['/', '/toi/', '/jobs/medper-mitaka/', '/jobs/ism-akishima/', '/jobs/linie-koganei/', '/jobs/tsubomi-fussa/', '/jobs/kensei-hamura/', '/jobs/peaceful-akiruno/', '/jobs/peaceful-akiruno-short/']})
DATES.update({p:'2026-12-28' for p in ['/', '/toi/', '/jobs/wafukai-ome/', '/jobs/sunflower-higashimurayama/', '/jobs/kensei-musashimurayama/', '/jobs/medper-nishitokyo/', '/jobs/sophia-kokubunji/', '/jobs/totalcare-higashikurume/', '/jobs/totalcare-higashikurume-part/']})
DATES.update({p:'2026-12-28' for p in ['/', '/toi/', '/jobs/maruco-sagamihara/', '/jobs/seya-medical-yokohama/', '/jobs/tomorrow-minamimaioka/', '/jobs/tomorrow-yayoidai/', '/jobs/tomorrow-ichizawa/', '/jobs/hopath-kawasaki-takatsu/', '/jobs/fureai-chigasaki/', '/jobs/marugoto-kawasaki-saiwai/']})
DATES.update({p:'2026-12-28' for p in ['/', '/toi/', '/jobs/shonan-atsugi-full/', '/jobs/shonan-atsugi-part/', '/jobs/kaede-atsugi/', '/jobs/kaede-yamato/', '/jobs/hapikea-kamakura/', '/jobs/aile-yamato-full/', '/jobs/aile-yamato-part/', '/jobs/lifetune-yokosuka-full/', '/jobs/lifetune-yokosuka-part/']})
DATES.update({p:'2026-12-28' for p in ['/', '/toi/', '/jobs/heartful-urawa-full/', '/jobs/heartful-urawa-part/', '/jobs/mizuho-kawagoe-full/', '/jobs/mizuho-kawagoe-part/', '/jobs/mizuho-shiki-full/', '/jobs/mizuho-shiki-part/', '/jobs/nijihana-yashio/', '/jobs/itsuki-saitama-midori/', '/jobs/itsuki-ageo-week4/']})
DATES.update({p:"2026-12-29" for p in ['/', '/toi/', '/jobs/ironowa-chiba-full/', '/jobs/ironowa-chiba-part/', '/jobs/iris-sakura-full/', '/jobs/iris-sakura-part/', '/jobs/peace-kashiwa-full/', '/jobs/peace-matsudo-full/', '/jobs/peace-nagareyama-full/', '/jobs/fractal-funabashi-full/', '/jobs/sterling-kashiwa-full/']})
DATES.update({p:'2026-12-29' for p in ['/', '/toi/', '/jobs/minnano-osaka-asahi/', '/jobs/prism-suita/', '/jobs/yashinoki-moriguchi/', '/jobs/yashinoki-toyonaka/', '/jobs/aeru-osaka-joto/', '/jobs/shin-katano/', '/jobs/shin-shijonawate/', '/jobs/soat-sakai-naka/']})
DATES.update({p:'2026-12-29' for p in ['/', '/toi/', '/jobs/hinata-toyota/', '/jobs/chiai-kariya-full/', '/jobs/chiai-kariya-part/', '/jobs/cocon-ichinomiya-full/', '/jobs/cocon-nagoya-nishi-full/', '/jobs/cocon-ichinomiya-part/', '/jobs/tsumugu-nagoya-moriyama/', '/jobs/kaeru-nagoya-mizuho/', '/jobs/ryujin-nagoya-meito/', '/jobs/aoiro-kasugai/']})
DATES.update({p:"2026-12-29" for p in ['/', '/toi/', '/jobs/hanaemi-fukuoka-minami/', '/jobs/hanaemi-fukuoka-sawara/', '/jobs/hanaemi-fukuoka-chuo/', '/jobs/hanaemi-fukuoka-higashi/', '/jobs/hanaemi-chikushino/', '/jobs/fukurou-fukuoka-sawara/', '/jobs/youhi-kitakyushu-kokuraminami/']})
DATES.update({p:'2026-12-30' for p in ['/', '/toi/', '/jobs/link-itami/', '/jobs/popcare-nishinomiya/', '/jobs/saintcare-ishinomaki-akebono/', '/jobs/saintcare-sendai-izumi/', '/jobs/saintcare-sendai-miyagino/', '/jobs/saintcare-sendai-taihaku-part/']})
DATES.update({p:'2026-12-30' for p in ['/', '/toi/', '/jobs/yamanote-sapporo-nishi/', '/jobs/with-muko-full/', '/jobs/lino-hamamatsu-chuo/', '/jobs/saintcare-shizuoka-ryunan/', '/jobs/saintcare-yaizu/', '/jobs/step-kyoto-yamanouchi/']})
DATES.update({p:'2026-12-30' for p in ['/', '/toi/', '/jobs/hirkango-hiroshima/', '/jobs/hirkango-hibiki/', '/jobs/kagayaki-hiroshima-minami/', '/jobs/asahi-okayama-kita/', '/jobs/shinjinkai-gosen/']})
DATES.update({p:'2026-12-30' for p in ['/', '/toi/', '/jobs/lc-nagano/', '/jobs/kakaritsuke-tsukuba/', '/jobs/nextep-koshi/', '/jobs/cocoa-kumamoto-chuo/', '/jobs/wadewade-tsukuba-week4/']})
DATES.update({p:'2026-12-31' for p in ['/', '/toi/', '/jobs/satsuki-utsunomiya/', '/jobs/wadewade-kanuma-7h/', '/jobs/kanon-gifu/', '/jobs/fureai-kasamatsu/', '/jobs/maru-maebashi/']})
DATES.update({p:'2026-12-31' for p in ['/', '/toi/', '/jobs/walk-otsu-katata/', '/jobs/walk-otsu-zeze/', '/jobs/walk-takashima/', '/jobs/yuki-ritto/', '/jobs/aoi-nara/', '/jobs/atom-nara/']})
DATES.update({p:'2026-12-31' for p in ['/', '/guide/kyuryo/', '/guide/oncall-nashi/']})
# 記事を公開した日。書かないページは 2026-12-24
PUB={'/guide/kyuryo/':'2026-12-31'}
DATES.update({p:'2026-12-31' for p in ['/', '/toi/', '/jobs/saintcare-yokkaichi/', '/jobs/saintcare-fukushima-chuo/', '/jobs/saintcare-wakayama/', '/jobs/daruma-wakayama/', '/jobs/wako-wakayama/']})
DATES.update({p:'2026-12-31' for p in ['/', '/toi/', '/jobs/will-kanazawa/', '/jobs/will-kanazawa-minami/', '/jobs/will-kahoku/', '/jobs/will-yamagata/', '/jobs/cocolo-yamagata/', '/jobs/atelier-fukui/']})
DATES.update({p:'2027-01-01' for p in ['/', '/toi/', '/jobs/tsukui-toyama/', '/jobs/tsukui-aomori/', '/jobs/tsukui-morioka/', '/jobs/ykf-momosono/', '/jobs/ykf-ikeda/']})
DATES.update({p:'2027-01-01' for p in ['/', '/toi/', '/jobs/dune-akita/', '/jobs/dune-kochi-nishi/', '/jobs/dune-tokushima/', '/jobs/dune-saga/', '/jobs/dune-nagasaki/', '/jobs/dune-okinawa/', '/jobs/dune-kagoshima/', '/jobs/tsukui-marugame/']})
DATES.update({p:'2027-01-01' for p in ['/', '/toi/', '/jobs/tsumugi-tottori/', '/jobs/nozomi-matsue/', '/jobs/seirankai-minamiyamaguchi/', '/jobs/ohisama-matsuyama/', '/jobs/orinas-beppu/', '/jobs/allgreen-miyakonojo/']})
DATES.update({p:"2027-01-01" for p in ['/', '/toi/', '/jobs/dune-sapporo-kita/', '/jobs/dune-ebetsu/', '/jobs/koudai-usagi-kobe/', '/jobs/kakaritsuke-kobe/', '/jobs/miyomiyo-tsuzuki/']})
import jobs as J, style as S, toi as Q, kyuryo as K
# --sample：見本の求人で組み立てる（確認用。公開用のフォルダへコピーしない）
SAMPLE='--sample' in sys.argv
# --toi：サイトが受け取って届ける形の見本（/toi/send/）を入れる（確認用。公開用のフォルダへコピーしない）
TOI_ON='--toi' in sys.argv
og=lambda p,x:x[0]['image'][0].split('.com')[1] if x and x[0] else '/img/og.jpg'
MB=J.I('<path d="M4 7h16M4 12h16M4 17h16"/>');TB=[J.I(x) for x in('<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/>','<path d="M12 20.500C5.500 15.500 3 12 3 8.500a4.900 4.900 0 0 1 9-2.600 4.900 4.900 0 0 1 9 2.600c0 3.500-2.500 7-9 12z"/>','<path d="M6 3.500h12v17H6zM9.500 8.500h5M9.500 12h5M9.500 15.500h3"/>')];UI=open(HERE+'/ui.js',encoding='utf-8').read();LOOK=open(HERE+'/look.css',encoding='utf-8').read()
def site(out,host,lang,name,head,css,nav,foot,pages):
    shutil.rmtree(out,ignore_errors=True);e=html.escape;links=''.join(f'<a href="{a}">{b}</a>' for a,b in nav)
    for p,t,d,body,*x in pages:
        u=f'https://{host}{p}';h1=re.search(r'<h1>(.*?)</h1>',body)[1]
        ld={'@context':'https://schema.org','@type':'WebSite' if p=='/' else 'Article','name' if p=='/' else 'headline':name if p=='/' else re.sub('<.*?>','',h1),'url':u,'inLanguage':lang}
        if p!='/':ld|={'datePublished':PUB.get(p,'2026-12-24'),'dateModified':DATES.get(p,'2026-12-24'),'description':d}
        if x:ld=x[0] or ld
        os.makedirs(out+p,exist_ok=True)
        open(out+p+'index.html','w').write(f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/favicon.ico?v=2" sizes="32x32"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2">
<title>{e(t)}</title><meta name="description" content="{e(d)}"><link rel="canonical" href="{u}">
<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{u}"><meta property="og:image" content="https://{host}{og(p,x)}"><meta name="twitter:card" content="summary_large_image"><meta property="og:site_name" content="{e(name)}"><meta property="og:type" content="{'website' if p=='/' else 'article'}">
{'<meta name="robots" content="noindex">' if SAMPLE or TOI_ON else ''}<meta name="google-site-verification" content="MmM3OGz9LIPxBOmE4jR8GdP4vACP_FrchZwBLT3W0sM">
<script src="/assets/ga.js" defer></script>
{head}<style>{css}</style><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head>
<body class="{'home' if p=='/' and JOBS else ''}"><header><div class="in"><a class="b" href="/">{name}</a><a class="cs" href="/#jobs" aria-label="求人をさがす"><span>地域</span><span>働き方</span><span>オンコール</span><i><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500 21 21"/></svg></i></a><div class="rt"><a href="/keisai/">求人を掲載する</a><button type="button" class="mb" aria-label="メニュー">{MB}</button></div></div></header><dialog class="mn" aria-label="メニュー"><a href="/#jobs">求人をさがす</a><a href="/#okiniiri">お気に入り</a><hr>{links}<hr><a href="/contact/">お問い合わせ</a><a href="/about/">このサイトについて</a></dialog><nav class="tb" aria-label="よく使うもの"><a href="/#jobs">{TB[0]}さがす</a><a href="/#okiniiri">{TB[1]}お気に入り</a><a href="/check/">{TB[2]}質問リスト</a><button type="button">{MB}メニュー</button></nav><main>{body}</main><footer><div class="in"><div><a class="b" href="/">{name}</a>{foot}</div><nav aria-label="サイト内">{links}<a href="/about/">このサイトについて</a></nav></div></footer><script>{UI}</script></body></html>''')
    open(out+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{host}{p[0]}</loc><lastmod>{(p[4]['datePosted'] if len(p)>4 and p[4] else DATES.get(p[0],"2026-12-24"))}</lastmod></url>' for p in pages)+'</urlset>\n')
    open(out+'/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: https://{host}/sitemap.xml\n');open(out+'/CNAME','w').write(host+'\n');open(out+'/.nojekyll','w').close()
    shutil.copytree(HERE+'/../img',out+'/img');os.makedirs(out+'/assets');open(out+'/assets/ga.js','w').write(open(HERE+'/ga.tpl.js').read().replace('__HOST__',host).replace('__TOOLS__','["b"]'))
T=lambda rows:'<div class="t"><table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 or j==0 else "td"}>{c}</{"th" if i==0 or j==0 else "td"}>' for j,c in enumerate(r))+'</tr>' for i,r in enumerate(rows))+'</table></div>'
L=lambda xs,o='ul':f'<{o}>'+''.join(f'<li>{x}</li>' for x in xs)+f'</{o}>'
JA='<h2>アクセス解析について</h2><p>サイトをよくするために、Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、道具を使った回数、電話・メール・事業所の公式ページへのリンクや文のコピーを押した回数（どの事業所か、文の中身は送りません）、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：入力した文字や、選んだ項目の中身</li><li><b>使う目的</b>：見られたページや回数を集計し、内容を直すため</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul>'
EN='<h2>Analytics and cookies</h2><p>We use Google Analytics (Google LLC, USA) to see which pages help readers.</p><ul><li><b>Sent</b>: page address, previous page, how often a tool is used, how often a phone, mail or employer page link or the copy button is pressed (not which employer, and not the message), browser and device type, IP address, and an ID stored in a cookie</li><li><b>Not sent</b>: your ticks and the dates you enter</li><li><b>EU, EEA, UK and Switzerland</b>: analytics cookies are turned off by default</li><li><b>Opt out</b>: use the <a href="https://tools.google.com/dlpage/gaoptout">Google opt-out add-on</a> or block cookies in your browser</li></ul>'
# ---------- kango
JNA='https://www.nurse.or.jp/home/assets/20250624_nl02.pdf';NC='https://www.nurse-center.net/nccs/scontents/NCCS/html/pdf/2024/202_2.pdf'
SR=f'<h2 id="src">出典</h2><ul class="n"><li><a href="{NC}">日本看護協会「2024年度 ナースセンター登録データに基づく看護職の求職・求人・就職に関する分析」</a></li><li><a href="{JNA}">日本看護協会「2024年度 看護職員の賃金に関する実態調査」結果</a></li><li><a href="https://www.nurse.or.jp/nursing/assets/houmonkango-chousa2024.pdf">日本看護協会「訪問看護実態調査」（2023年3月）</a></li></ul><p class="n">確認日：2026年12月24日</p>'
FIND='<h2 id="find">求人はどこで探すか</h2>'+T([['探し方','向いている使い方'],['eナースセンター','看護協会が運営する、看護職向けの無料の職業紹介。復職の相談もできる'],['ハローワーク','地元の求人を広く見る。窓口で条件の確認を頼める'],['介護サービス情報公表システム','国のサイト。気になる事業所の職員数や体制を、応募前に調べる'],['民間の紹介会社','条件の交渉を任せたいとき。連絡の方法と回数を、最初に伝えておく']])
QS=[['オンコールの負担','オンコールの当番は、1人あたり月に何回ですか？'],['オンコールの負担','夜間や休日の電話は、実際に月に何回ほどありますか？そのうち出動は何回ですか？'],['オンコールの負担','入職後に、オンコールへ入るようお願いされる可能性はありますか？'],['オンコールの負担','待機、電話、出動の手当は、それぞれいくらですか？'],['出動の翌日','夜中に出動した翌日の勤務は、どうなりますか？'],['教育','1人で訪問するまでに、同行訪問は何週間ありますか？'],['教育','判断に迷ったとき、訪問先から誰に相談できますか？'],['訪問の量','1日の訪問は何件ですか？移動と記録の時間は、勤務時間に入りますか？'],['移動','移動は車ですか、自転車ですか？事故のときの保険は、どうなっていますか？'],['人の定着','この1年で、入職した方と退職した方は何人ですか？'],['年齢と体力','60代のスタッフはいますか？定年と再雇用の決まりを教えてください。'],['働く日数','子どもの急病などで休むとき、訪問は誰が代わりますか？']]
qbox=''.join(f'<label class="c"><input type="checkbox" value="{html.escape(q)}"><span>{q}<br><small class="n">{k}</small></span></label>' for k,q in QS)
TOI='https://docs.google.com/forms/d/e/1FAIpQLScgN_S8CE5Hx2gLP56fNMppmcnRoCnCNoDnkiwnCCF-v0uafw/viewform'
WEB=[] if SAMPLE else J.load_web()
JOBS=sorted(J.load(J.HERE+'/jobs-sample.json' if SAMPLE else None)+WEB,key=lambda j:j['posted'],reverse=True)
kango=[
('/','訪問看護の求人｜オンコールの回数・手当・同行期間まで分かる','訪問看護の求人サイト。オンコールの回数と手当、1人で訪問するまでの同行期間、訪問件数、60代の職員がいるかまで載せます。会員登録なしで、事業所へ直接応募できます。',
(J.MIHON.replace('mi wide','mi top') if SAMPLE else '')+(''if JOBS else f'<section class="hero bleed{" has" if JOBS else ""}"><img src="/img/kangoshi.webp" width="2720" height="1530" alt="タブレットを手に、笑顔で働く看護師" fetchpriority="high"><div class="tx"><p class="eyebrow">訪問看護の求人・転職ガイド</p><h1>夜の当番まで分かる、<br>訪問看護の求人</h1><p>オンコールの回数も、手当も、同行期間も。<br>応募前に知りたい働き方を確かめられます。</p><a class="go" href="{"#jobs" if JOBS else "/check/"}">{"求人を見る" if JOBS else "面接で聞く質問リストを作る"}</a><div class="paths"><a href="#jobs">掲載中の求人</a><a href="/guide/oncall-nashi/">オンコールを知る</a></div></div></section>')
+J.listing(JOBS)
+('<section class="bn wide" style="max-width:1344px"><img src="/img/kangoshi.webp" width="2720" height="1530" alt="タブレットを手に、笑顔で働く看護師" loading="lazy"><div><h1>夜の当番まで分かる、<br>訪問看護の求人</h1><p>オンコールの回数も、手当も、同行期間も。<br>応募前に知りたい働き方を確かめられます。</p><a class="go" href="/guide/oncall-nashi/">オンコールを知る</a></div></section>' if JOBS else '')
+S.NIGHT+'<p class="n">図の並び方は一例です。訪問看護ステーションで、オンコール待機をした人の回答の平均。回数は2024年12月のもの。手当のない人も含むとみられます。事業所による差は大きいので、面接で必ず確かめてください。日本看護協会の調査から（<a href="/guide/oncall-nashi/#src">出典</a>）。</p></section>'
+J.KNOW
+'<h2 class="wide">応募の前に読むガイド</h2><div class="gd g4 wide"><a href="/guide/kyuryo/"><b>訪問看護師の給料と年収</b>平均の額と、求人票の見方</a><a href="/guide/oncall-nashi/"><b>オンコールなしの訪問看護はある？</b>3つの働き方と、求人票の読み方</a><a href="/guide/60sai/"><b>60歳からの看護師の仕事</b>体力に合う職場の選び方</a><a href="/check/"><b>面接で聞く質問リスト</b>気になるものを選んで、コピーできます</a></div>'
'<section class="own bleed"><div><h2>訪問看護の事業所の方へ</h2><p>求人を無料で掲載できます。掲載料も、採用が決まったときの費用もかかりません。応募は、事業所へ直接届きます。</p></div><div class="to"><a class="go" href="/keisai/">掲載の案内を見る</a><p><a href="/contact/">質問・相談のフォームへ</a></p></div></section>'),
('/guide/oncall-nashi/','オンコールなしの訪問看護はある？働き方3つと求人票の読み方','オンコールなしで働ける訪問看護はあります。働き方の3つの形、求人票の「オンコールなし」の読み方、面接で聞くこと、給与への影響をまとめました。',
'<h1>オンコールなしの訪問看護はある？働き方と、求人票の読み方</h1><div class="k"><p>結論</p><p>あります。多くは「日中だけのパート」か「当番を分けている事業所の常勤」です。求人票の「オンコールなし」が、いつまで、誰に当てはまるのかを面接で確かめてください。</p></div>'
'<h2>オンコールとは</h2><p>夜間や休日に、利用者さんや家族からの電話を受け、必要なら訪問する当番です。日本看護協会の調査では、夜間をオンコールで対応している事業所が90.6%でした。夜間の対応をしていない事業所は6.5%です。</p>'
'<h2>オンコールなしで働ける3つの形</h2>'+T([['形','働き方','向いている人'],['日中だけのパート','訪問は日中だけ。夜は常勤の職員が受け持つ','子育て中、復職、60歳から'],['当番を分けている事業所','希望者や管理者が夜を担い、ほかの常勤は日勤だけ','常勤で働き、夜は休みたい'],['夜間の対応をしていない事業所','事業所全体で、夜と休日の対応がない','完全に日中だけで働きたい']])
+'<h2>求人票の「オンコールなし」の読み方</h2>'+L(['<b>「オンコールなし」</b>：事業所全体のことか、その求人だけのことかを確かめる','<b>「相談可」「少なめ」</b>：入職後に増えることがある。いまの回数を数字で聞く','<b>「慣れたらお願いします」</b>：いつからか、断れるのかを聞く'])
+'<h2>給与への影響</h2><p>待機の手当は1回平均2,233円、回数は月平均7.7回でした。単純に掛けると<b>月に約1万7,000円</b>です。オンコールをしない場合は、この分がなくなると考えると比べやすくなります。電話や出動の手当は別です。平均の月給や年収は、<a href="/guide/kyuryo/">訪問看護師の給料と年収</a>にまとめました。</p>'
+'<h2>知っておきたい弱点</h2>'+L(['同じ常勤でも、月の収入が低くなることがある','急な状態の変化に対応する経験は、積みにくい','少ない人数に夜の負担が偏ると、職場の方針が変わることがある'])+'<a class="go" href="/check/">面接で聞く質問を選ぶ</a>'+FIND+SR),
K.page(T,L,FIND),
('/guide/60sai/','60歳からの看護師の仕事｜体力に合う職場の選び方と探し方','60歳以上の看護師が働きやすい職場と、応募前に確かめたいこと。ナースセンターに登録する60歳以上の求職者は毎年1万3,000人台です。',
'<h1>60歳からの看護師の仕事。体力に合う職場の選び方</h1><div class="k"><p>結論</p><p>職場の種類よりも、「勤務時間」「夜の当番」「移動の方法」の3つで選ぶと、無理なく続けやすくなります。</p></div>'
'<h2>60歳を過ぎて仕事を探す人は、珍しくない</h2><p>都道府県のナースセンターに登録する60歳以上の求職者は、2022年度から毎年1万3,000人台で続いています。</p><p>2024年度の求人倍率は、看護職全体で2.51倍、訪問看護ステーションでは4.54倍でした。求人が多いという意味で、年齢を問わず採用されやすいという意味ではありません。</p>'
'<h2>職場ごとの、確かめたいこと</h2>'+T([['職場','合いやすい点','確かめること'],['訪問看護','日中が中心。1人とじっくり向き合える','夜の当番、車か自転車か、階段の多さ'],['介護施設','日勤のパートを選びやすい','夜間の連絡、看護師の人数、体を支える介助の量'],['クリニック','時間が決まっている','患者の数、立ち仕事の長さ'],['健診・デイサービス','急な変化への対応が比較的少ない','季節による忙しさ、早朝の勤務']])
+'<h2>応募の前に決めておくと、迷わない3つ</h2>'+L(['週に何日、何時間までなら、翌日に疲れが残らないか','できない動作（重い介助、夜の運転など）は何か','収入の目標。年金を受け取っている人は、働き方で受取額が変わることがあるため、年金事務所で確かめる'],'ol')+'<a class="go" href="/check/">面接で聞く質問を選ぶ</a>'+FIND+SR),
('/check/','訪問看護の面接で聞く質問リスト｜選んでコピーできる','訪問看護の面接で聞きたい12の質問。オンコール、同行訪問、訪問件数、退職者数など、気になるものを選んでコピーできます。',
'<h1>面接で聞く質問リスト</h1><p>気になるものを選んで、最後のボタンを押してください。5つほどに絞ると、面接で聞きやすくなります。選んだ内容は、どこにも送られません。</p>'+qbox+'''<p style="margin-top:24px"><button id="b">選んだ質問をコピーする</button></p><div id="o" hidden aria-live="polite"></div><h2>聞きにくいときの言い方</h2><p>「長く続けたいので、働き方を具体的に教えてください」と先に伝えると、条件だけを気にしている印象になりにくくなります。</p><script>document.getElementById('b').onclick=async e=>{const o=document.getElementById('o'),q=[...document.querySelectorAll('.c input:checked')].map(x=>'・'+x.value);o.hidden=false;if(!q.length){o.textContent='質問を1つ以上選んでください。';return}o.textContent=q.join('\\n');try{await navigator.clipboard.writeText(o.textContent);e.target.textContent='コピーしました'}catch{e.target.textContent='下の文を長押しでコピーしてください'}setTimeout(()=>e.target.textContent='選んだ質問をコピーする',2500)}</script>'''),
J.keisai(),*[J.page(j,SAMPLE,JOBS) for j in JOBS],*([Q.page(JOBS)] if JOBS else []),*([Q.page(JOBS,False)] if TOI_ON else []),
('/contact/','お問い合わせ｜訪問看護の求人と転職ガイド','求人の掲載の相談、掲載中の内容の変更や終了、記事の誤りなどを、この画面から送れます。',
f'<h1>お問い合わせ</h1><p>求人の掲載の相談、掲載中の内容の変更や終了、記事の誤りなどを、この画面で書いて送れます。お名前とメールアドレスは、返信だけに使います。フォームはGoogleのしくみを使っています。</p><p>求人への応募は、ここではなく、各求人ページにある事業所の連絡先へお願いします。求人の掲載は、<a href="/keisai/">掲載の案内</a>から申し込めます。</p><div class="fm s wide"><iframe src="{TOI}?embedded=true" title="お問い合わせフォーム" loading="lazy"></iframe></div>'),
('/about/','このサイトについて｜訪問看護の求人と転職ガイド','訪問看護の求人と転職ガイドの運営、求人の載せ方、記事の作り方について。',
'<h1>このサイトについて</h1>'+T([['項目','内容'],['運営','個人（SHIOKONBU）'],['していること','訪問看護の事業所から依頼を受けた求人の掲載'+('、事業所の公式の採用ページに出ている求人の紹介' if WEB else '')+'と、転職する人のための情報提供'],['していないこと','求人のあっせん、応募の取り次ぎ、応募する人の情報の収集。応募は事業所へ直接届きます'],['写真と地図','求人の写真に「イメージ」とあるものは、Unsplashの街の写真で、事業所の写真ではありません。トップの看護師の写真は、AIで作ったイメージです。地図と地域の形は、<a href="https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-v3_0.html">「国土数値情報（行政区域データ）」（国土交通省）</a>を加工して作成しました'],['求人の確かめ方','必要な項目がそろっているかを確かめ、確かめた日を求人ごとに書いています。掲載の期限は最長3か月です'],*([['公式ページからまとめた求人','事業所の公式の採用ページにある事実だけを、月に1回以上確かめて載せます。依頼を受けた掲載ではないことを、求人ごとに書いています。並び順は、載せた日の新しい順です。事業所から訂正や取りやめの連絡があれば、すぐに対応します']] if WEB else []),['記事の作り方','公的な調査などをAIが読んで下書きし、出典を付けています。看護の専門家による監修は、まだ受けていません'],['お金','事業所や紹介会社から、掲載料や紹介料は受け取っていません（2026年12月時点）'],['連絡先','<a href="/contact/">お問い合わせフォーム</a>（掲載の相談、内容の誤り、掲載の終了など）']])+JA)]
site(OUT,'kango.shiokonbu.com','ja','訪問看護の求人と転職ガイド',S.HEAD,S.CSS+LOOK,[('/guide/kyuryo/','給料'),('/guide/oncall-nashi/','オンコール'),('/guide/60sai/','60歳から'),('/check/','質問リスト'),('/keisai/','求人を掲載する')],'<p>このサイトは求人の掲載と情報提供だけを行い、あっせんや応募の取り次ぎはしていません。条件は、必ず応募先に確かめてください。トップの看護師の写真は、AIで作ったイメージです。求人の写真に「イメージ」とあるものは街の写真で、事業所の写真ではありません。</p><p class="ct"><a href="/contact/">お問い合わせ</a></p>',kango)
J.photos(JOBS,OUT)
if TOI_ON:
    for j in JOBS:
        p=f'{OUT}/jobs/{j["id"]}/index.html';t=open(p).read().replace('href="/toi/#','href="/toi/send/#')
        open(p,'w').write(t)
