"""まとめて問い合わせるページ（/toi/）。入力 → 近い条件の求人 → 文をコピーして公式ページから送る。動きは toi.js
/toi/send/ は、サイトが受け取って届ける形の見本。build.py の --toi を付けたときだけ入る。送信の処理はどこにもない。始める前に要ることは README"""
import jobs as J
e=J.e
# 役所のおおよその位置。近い地域を先に並べるためだけに使う。書いていない市区町村は、近さを使わない
PLACE={'練馬区':(35.736,139.652),'杉並区':(35.700,139.636),'墨田区':(35.711,139.802),'中野区':(35.707,139.664),'渋谷区':(35.664,139.698),'八王子市':(35.666,139.316),'世田谷区':(35.647,139.653),'豊島区':(35.726,139.717),'府中市':(35.669,139.478),'中央区':(35.671,139.772),'台東区':(35.713,139.780),'文京区':(35.708,139.752),'足立区':(35.775,139.805),'葛飾区':(35.743,139.847),'品川区':(35.609,139.730),'板橋区':(35.751,139.709),'江戸川区':(35.707,139.868),'大田区':(35.561,139.716),'北区':(35.753,139.733),'新宿区':(35.694,139.703),'荒川区':(35.736,139.783)}
PLACE.update({'港区': (35.658, 139.751), '江東区': (35.673, 139.817), '目黒区': (35.641, 139.698), '千代田区': (35.694, 139.753), '狛江市': (35.635, 139.579), '稲城市': (35.638, 139.505), '町田市': (35.546, 139.439), '調布市': (35.651, 139.541), '多摩市': (35.637, 139.446), '日野市': (35.671, 139.395)})
PLACE.update({'立川市': (35.714, 139.408), '武蔵野市': (35.718, 139.566), '小平市': (35.728, 139.477), '国立市': (35.683, 139.441), '東大和市': (35.745, 139.427), '清瀬市': (35.786, 139.527)})
PLACE.update({'三鷹市': (35.683, 139.560), '昭島市': (35.703, 139.357), '小金井市': (35.699, 139.503), '福生市': (35.735, 139.327), '羽村市': (35.767, 139.311), 'あきる野市': (35.729, 139.294)})
CSS=open(J.HERE+'/toi.css',encoding='utf-8').read();JS=open(J.HERE+'/toi.js',encoding='utf-8').read()
TO='<ul class="to"></ul>'
PLACE.update({'青梅市': (35.788, 139.275), '東村山市': (35.755, 139.469), '国分寺市': (35.699, 139.462), '東久留米市': (35.758, 139.530), '武蔵村山市': (35.755, 139.387), '西東京市': (35.725, 139.539)})
PLACE.update({'横浜市瀬谷区': (35.466, 139.499), '横浜市戸塚区': (35.4, 139.533), '横浜市泉区': (35.418, 139.489), '横浜市旭区': (35.475, 139.545), '川崎市高津区': (35.599, 139.608), '川崎市幸区': (35.544, 139.687), '相模原市中央区': (35.571, 139.373), '茅ヶ崎市': (35.334, 139.404)})
PLACE.update({'厚木市': (35.443, 139.363), '大和市': (35.487, 139.458), '鎌倉市': (35.319, 139.547), '横須賀市': (35.281, 139.672)})
PLACE.update({'さいたま市浦和区': (35.862, 139.646), 'さいたま市緑区': (35.871, 139.684), '川越市': (35.925, 139.486), '志木市': (35.837, 139.580), '八潮市': (35.822, 139.840), '上尾市': (35.977, 139.593)})
PLACE.update({'千葉市緑区': (35.56, 140.176), '船橋市': (35.695, 139.982), '佐倉市': (35.723, 140.224), '柏市': (35.867, 139.976), '松戸市': (35.788, 139.903), '流山市': (35.857, 139.902)})
PLACE.update({'吹田市': (34.759, 135.517), '守口市': (34.736, 135.561), '豊中市': (34.781, 135.47), '大阪市旭区': (34.721, 135.544), '大阪市城東区': (34.703, 135.546), '交野市': (34.788, 135.679), '四條畷市': (34.74, 135.639), '堺市中区': (34.528, 135.499)})
PLACE.update({'豊田市': (35.084, 137.156), '刈谷市': (34.989, 137.002), '一宮市': (35.304, 136.803), '名古屋市西区': (35.189, 136.89), '名古屋市守山区': (35.203, 136.976), '名古屋市瑞穂区': (35.132, 136.935), '名古屋市名東区': (35.176, 137.01), '春日井市': (35.247, 136.972)})
PLACE.update({'福岡市南区': (33.562, 130.427), '福岡市早良区': (33.581, 130.349), '福岡市中央区': (33.589, 130.393), '福岡市東区': (33.617, 130.418), '筑紫野市': (33.489, 130.526), '北九州市小倉南区': (33.847, 130.883)})
PLACE.update({'伊丹市': (34.784, 135.401), '西宮市': (34.738, 135.342), '石巻市': (38.434, 141.303), '仙台市泉区': (38.327, 140.881), '仙台市宮城野区': (38.266, 140.911), '仙台市太白区': (38.224, 140.877)})
PLACE.update({'札幌市西区': (43.074, 141.301), '向日市': (34.948, 135.698), '浜松市中央区': (34.711, 137.727), '静岡市葵区': (34.976, 138.383), '焼津市': (34.867, 138.323), '京都市右京区': (35.01, 135.716)})
PLACE.update({'広島市東区': (34.395, 132.482), '広島市安佐北区': (34.518, 132.508), '広島市南区': (34.380, 132.469), '岡山市北区': (34.655, 133.920), '五泉市': (37.744, 139.183)})
PLACE.update({'長野市': (36.649, 138.195), 'つくば市': (36.084, 140.076), '合志市': (32.886, 130.790), '熊本市中央区': (32.803, 130.708)})
def row(j):
    d={'i':j['id'],'s':j['station'],'c':j['city'],'e':j['emp'],'o':j['oncall'],'t':'|'.join(J.tags(j)),'l':','.join(map(str,PLACE.get(j['city'],()))),'u':j['until'],'h':j.get('src') or f'/jobs/{j["id"]}/','n':j.get('apply_tel') or '','m':j.get('apply_mail') or ''}
    more=[(l,e(j[k])) for k,l in[('oncall_count','オンコールの回数'),('hours','勤務時間'),('holidays','休日'),('move','移動の方法'),('accompany','同行'),('visits','1日の訪問件数')] if j.get(k)]
    return f'<article class="cd" {" ".join(f'data-{k}="{e(v)}"' for k,v in d.items())}><label><input type="checkbox"><span class="bx" aria-hidden="true"></span><span class="tt"><b>{e(j["station"])}</b><span>{e(j["title"])}</span></span></label><div class="in2"><p class="wy"></p><p>{j["pref"]}{e(j["city"])}・{j["emp"]}・{J.ONC[j["oncall"]]}</p><p class="pay">{e(j["pay"])}</p><details><summary>くわしい条件</summary>{J.tbl(more)}</details></div></article>'
def page(js,copy=True):
    f=lambda k,l,x,n='':f'<div class="f"><label for="q-{k}">{l}{n}</label>{x}<p class="er" id="er-{k}" hidden></p></div>'
    ch=lambda k,l,xs,t='radio':f'<fieldset class="f"><legend>{l}</legend><div class="pk">'+''.join(f'<label><input type="{t}" name="{k}" value="{x}"><span>{x}</span></label>' for x in xs)+f'</div><p class="er" id="er-{k}" hidden></p></fieldset>'
    must='<i>必須</i>'
    form=('' if copy else f('name','お名前','<input id="q-name" name="name" autocomplete="name" aria-describedby="er-name">',must)+f('mail','メールアドレス','<input id="q-mail" name="mail" type="email" autocomplete="email" inputmode="email" aria-describedby="er-mail">',must)+f('tel','電話番号','<input id="q-tel" name="tel" type="tel" autocomplete="tel" inputmode="tel">','<i class="o">任意</i>'))
    form+=ch('lic','資格'+must,['看護師','准看護師'])+ch('exp','訪問看護の経験'+must,['ある','ない'])+ch('ask','聞きたいこと'+must,['見学したい','応募したい','オンコールの実際','勤務時間と休み','給与と手当','同行の期間'],'checkbox')
    form+=f('msg','そのほかに伝えたいこと','<textarea id="q-msg" name="msg" rows="4" maxlength="600"></textarea>','<i class="o">任意</i>')
    head='<h1>まとめて問い合わせる</h1>'+('<p>問い合わせの文を1つ作り、選んだ事業所の公式ページから送ります。</p>' if copy else '')
    act='<label class="ag"><input type="checkbox" id="ok"><span class="bx" aria-hidden="true"></span><span>選んだ<b class="num"></b>に、上の内容を送ることに同意します</span></label><p class="er" id="er-ok" hidden></p><button type="button" id="send"></button><p class="n">ここに出ていない事業所には送りません。</p>'
    if copy:act='<button type="button" id="cp">問い合わせの文をコピーする</button><p id="cped" class="n" aria-live="polite"></p>'
    s4='' if copy else '<section data-q="4" hidden><h2 tabindex="-1">見本はここまでです</h2><p>本番では、ここで選んだ<b class="num"></b>へ同じ内容が届きます。いまは、どこにも送っていません。</p><ul class="to"></ul><a class="go" href="/#jobs">求人の一覧に戻る</a><p><a class="ot" href="/toi/">このサイトで情報を受け取らない形も見る</a></p></section>'
    s3='それぞれの公式ページに、コピーした文を貼って送ってください。電話で聞くときのメモにも使えます。' if copy else '次の事業所へ、同じ内容を送ります。'
    st=['入力','近い求人','コピー' if copy else '確認']
    body=('' if copy else '<p class="mi top">公開前の見本です。入力しても、どこにも送りません。</p>')+f'<style>{CSS}</style><div id="toi" class="{"cp" if copy else ""}">{head}<ol class="st">'+''.join(f'<li>{x}</li>' for x in st)+f'''</ol>
<section data-q="0"><h2>はじめに、求人を1つ選んでください</h2><p>求人のページにある「まとめて問い合わせる」から進めます。</p><a class="go" href="/#jobs">求人を見る</a></section>
<section data-q="1" hidden><div class="fr" hidden><p>問い合わせ先</p><b></b><span></span></div><p class="n">{"入力した内容は、このサイトにも事業所にも送りません。この画面を閉じると消えます。" if copy else "入力した内容は、あなたが選んだ事業所だけに届きます。"}</p><form novalidate>{form}<button>次へ</button></form></section>
<section data-q="2" hidden><h2 tabindex="-1">近い条件の求人にも、いっしょに聞きますか</h2><p>気になるところだけ選んでください。選ばなくても進めます。</p><div class="ls">{"".join(map(row,js))}</div><button type="button" class="al">ほかの求人もすべて見る</button><p class="n">並び順は、はじめに選んだ求人との、地域・働き方・オンコール・特徴の近さで決めています。</p><div class="ne"><button type="button" id="nx"></button><button type="button" class="bk">入力に戻る</button></div></section>
<section data-q="3" hidden><h2 tabindex="-1">{"文をコピーして、公式ページから送る" if copy else "送る前の確認"}</h2><p>{s3}</p>{"" if copy else TO}<h3>{"1. 文をコピーする" if copy else "送る内容"}</h3><pre id="tx"></pre>{act}{"<h3>2. 公式ページを開いて、貼り付ける</h3>"+TO if copy else ""}<button type="button" class="bk">選びなおす</button></section>{s4}</div><script>{JS}</script>'''
    return('/toi/' if copy else '/toi/send/','訪問看護の事業所へまとめて問い合わせる｜文を作ってコピー','見学や応募、オンコールの質問などを選ぶと、問い合わせの文ができます。条件の近い事業所も選んで、それぞれの公式ページから送れます。入力した内容は、このサイトに送られません。',body)
