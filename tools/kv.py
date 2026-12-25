"""トップの絵（夜の町へ訪問に行く看護師）を img/yoru.svg に書き出す。直したら python3 tools/kv.py"""
import os,random
R=random.Random(7);o=[];a=o.append
P=lambda d,f,x='':a(f'<path d="{d}" fill="{f}" {x}/>')
B=lambda x,y,w,h,f,x2='':a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" {x2}/>')
N=lambda d,s,w,x='':a(f'<path d="{d}" fill="none" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>')
G=842                                   # 道の高さ
LIT='#ffd58a';DIM='#2b4a63'
def win(x,y,w,h,c,bar,k=''):            # 引き違いの窓
    B(x,y,w,h,c,k);N(f'M{x+w/2} {y}V{y+h}',bar,3);N(f'M{x-3} {y+h+1}H{x+w+3}',bar,3)
def house(x,w,h,c,roof,lit,g=G,two=True):  # 切妻の家
    e=14;r=w*.27;t=g-h
    P(f'M{x} {g}V{t}L{x+w/2} {t-r}L{x+w} {t}V{g}Z',c)
    P(f'M{x-e} {t+8}L{x+w/2} {t-r-9}L{x+w+e} {t+8}L{x+w+e} {t+16}L{x+w/2} {t-r+5}L{x-e} {t+16}Z',roof)
    ys=[t+26,t+h*.58] if two else [t+h*.36]
    for j,y in enumerate(ys):
        for i in range(2):
            on=(j*2+i) in lit
            win(x+w*(.15+.43*i),y,w*.27,h*.17,LIT if on else DIM,c)
    if two:P(f'M{x-8} {t+h*.5}H{x+w+8}L{x+w} {t+h*.44}H{x}Z',roof)
def pole(x,t,c,w=6,g=G):
    N(f'M{x} {g}V{t}',c,w);N(f'M{x-26} {t+16}H{x+26}M{x-20} {t+36}H{x+20}',c,4)
    B(x+5,t+50,15,28,c,'rx="3"')
def wire(p,c):
    for (x1,y1),(x2,y2) in zip(p,p[1:]):
        for dx,dy in((-24,16),(24,16),(18,36)):
            N(f'M{x1+dx} {y1+dy}Q{(x1+x2)/2+dx} {(y1+y2)/2+dy+34} {x2+dx} {y2+dy}',c,1.4)
def bush(x,y,s,c):
    P(f'M{x-s} {y}C{x-s*1.2} {y-s*.8} {x-s*.5} {y-s*1.3} {x} {y-s*1.15}C{x+s*.7} {y-s*1.3} {x+s*1.2} {y-s*.6} {x+s} {y}Z',c)
a('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"><defs>
<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1828"/><stop offset=".42" stop-color="#17364f"/><stop offset=".66" stop-color="#3f6379"/><stop offset=".8" stop-color="#c08e72"/><stop offset=".9" stop-color="#e8b583"/></linearGradient>
<radialGradient id="h"><stop offset="0" stop-color="#ffdf9c" stop-opacity=".55"/><stop offset="1" stop-color="#ffdf9c" stop-opacity="0"/></radialGradient>
<linearGradient id="b"><stop offset="0" stop-color="#ffeec4" stop-opacity=".75"/><stop offset="1" stop-color="#ffeec4" stop-opacity="0"/></linearGradient></defs>
<style>.r{animation:r 5s cubic-bezier(.2,.6,.3,1) both}.w{transform-box:fill-box;transform-origin:center;animation:w 5s cubic-bezier(.2,.6,.3,1) both}.d{animation:d 1.2s 4.6s both}.e{animation:d .8s 2.2s both}@keyframes r{from{transform:translateX(-620px)}}@keyframes w{from{transform:rotate(-1300deg)}}@keyframes d{from{opacity:0}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>''')
B(0,0,1600,900,'url(#s)')
for x,y in [(R.randint(10,1590),R.randint(12,400)) for _ in range(46)]:
    if not(1340<x<1470 and 90<y<290):a(f'<circle cx="{x}" cy="{y}" r="{R.choice([1,1,1.4,1.9])}" fill="#fff" opacity="{R.choice([.3,.5,.75])}"/>')
P('M1400 178a50 50 0 1 0 42 74a41 41 0 1 1-42-74Z','#fff3d3')
# 山と遠くの町
P('M0 640C160 570 260 600 400 632S640 560 800 606 1040 640 1180 590 1430 540 1600 600V900H0Z','#36566b')
P('M0 700C220 650 420 690 640 668S1080 690 1240 660 1500 640 1600 668V900H0Z','#284659')
x=-20
while x<1610:
    w=R.randint(58,104);h=R.randint(74,124);house(x,w,h,'#1f3b50','#183244',{R.randint(0,5)},800,R.random()<.6);x+=w+R.randint(4,26)
B(0,790,1600,110,'#183244')
wire([(-60,560),(860,470),(1363,410),(1900,380)],'#142a3b')
# 手前の町
D='#10273a';K='#0a1b2a'
pole(860,470,K,7)
house(-46,196,186,D,K,{1});house(172,168,150,D,K,{2,3});bush(368,G,30,K)
house(436,190,176,D,K,{0});house(650,160,140,D,K,{3},two=True);bush(816,G,24,K)
house(1392,250,268,D,K,{1,2});pole(1363,410,K,7)
# 訪問先の家
X=980;H='#17354b'
P(f'M{X} {G}V560H{X+350}V{G}Z',H)
P(f'M{X-26} 566L{X+58} 474H{X+292}L{X+376} 566V578H{X-26}Z',K)
for i in range(9):N(f'M{X+66+i*27} 480L{X+14+i*40} 562','#15293a',1.5)
P(f'M{X-30} 706L{X} 672H{X+350}L{X+380} 706V716H{X-30}Z',K)
win(X+40,596,92,58,DIM,K);B(X+212,596,100,58,LIT,'class="e"');win(X+212,596,100,58,'none',K)
a(f'<circle cx="{X+96}" cy="775" r="190" fill="url(#h)"/>')
B(X+34,734,150,84,LIT);P(f'M{X+34} 734h24c4 30-4 56-12 84h-12zM{X+184} 734h-24c-4 30 4 56 12 84h12z','#f1b968')
# 窓辺で待つ人
P(f'M{X+118} 818c0-22 8-32 24-32s26 10 26 32z','#8b5a48')
a(f'<circle cx="{X+140}" cy="771" r="13" fill="#d99f7d"/><circle cx="{X+155}" cy="757" r="6.500" fill="#f3ece1"/>')
P(f'M{X+130} 763c3-9 24-10 25 6 0 9-5 14-10 14-2-6 1-10-2-15-4-1-9-1-13-5z','#f3ece1')
N(f'M{X+109} 734V818M{X+34} 776H{X+184}','#5b4a3c',2,'opacity=".35"');N(f'M{X+34} 734H{X+184}V818H{X+34}Z',K,5)
# 玄関
B(X+242,724,66,G-724,'#0d2131');B(X+248,730,54,G-730,LIT,'class="d"');N(f'M{X+275} 730V{G}M{X+248} 768H{X+302}','#a9713f',3)
a(f'<circle class="d" cx="{X+275}" cy="800" r="130" fill="url(#h)"/>');a(f'<circle cx="{X+228}" cy="744" r="7" fill="#fff0c4"/>')
bush(X+210,G,22,K);bush(X-14,G,30,K);bush(X+352,G,26,K)
# 道
B(0,G,1600,58,'#0a1928');N(f'M0 {G}H1600','#29475c',2);N('M0 886H1600','#1b3448',3,'stroke-dasharray="70 54"')
P(f'M{X+248} {G}h54l34 40h-122z',LIT,'opacity=".28" class="d"')
# 自転車の看護師
a('<g class="r"><g transform="translate(866 862)">')
P('M108-50L250-20V2H176Z','url(#b)')
for cx in(0,92):
    a(f'<g class="w"><circle cx="{cx}" cy="-24" r="23" fill="none" stroke="#dbe6ec" stroke-width="3"/>');N(f'M{cx-22} -24H{cx+22}M{cx} -46V-2M{cx-15} -39L{cx+15} -9M{cx+15} -39L{cx-15} -9','#dbe6ec',.8);a('</g>')
N('M0-24H38L30-62M38-24L78-60M0-24L31-58M92-24L76-76L66-80','#e9875f',4.5)
N('M20-65H40','#0a1b2a',7);P('M82-70h30l-4 24H86z','#c9d6de')            # サドル、前かご
B(-20,-68,36,25,'#f4f7f8','rx="3"');B(-20,-59,36,5,'#e9875f')    # 訪問かばん（赤十字の印は法律で使えないので描かない）
N('M31-70L56-46L45-20H54','#24485f',11);N('M31-70L50-40L36-14H45','#2f5a75',11)   # 脚
P('M20-70C18-96 28-118 44-122C56-122 60-112 57-102L44-66C36-62 24-62 20-70Z','#f4f8fa')  # 上着
N('M48-112L56-88L72-79','#f4f8fa',9);N('M66-82L73-79','#e2a583',7)
N('M50-122L52-130','#e2a583',8);a('<circle cx="56" cy="-140" r="13" fill="#e2a583"/>')
P('M46-128C38-134 40-146 46-150L62-148C54-144 54-134 46-128Z','#3a2a26')
P('M40-143C40-163 72-164 72-143Z','#fff');N('M40-143H75','#c9d6de',2.500)
a('</g></g></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../img/yoru.svg'),'w').write('\n'.join(o))

# 夜の住宅を訪ねる場面。別の構図をホーム用に用意し、旧画像は保持。
from pathlib import Path
Path(__file__).resolve().parents[1].joinpath('img/home-visit.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 690">
<defs>
 <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#122a43"/><stop offset="1" stop-color="#426d7a"/></linearGradient>
 <linearGradient id="light" x2="0" y2="1"><stop stop-color="#fff2b4"/><stop offset="1" stop-color="#e7a957"/></linearGradient>
 <radialGradient id="glow"><stop stop-color="#ffe8ae" stop-opacity=".46"/><stop offset="1" stop-color="#ffe8ae" stop-opacity="0"/></radialGradient>
</defs>
<path fill="url(#sky)" d="M0 0h960v690H0z"/>
<g fill="#b4d3d1" opacity=".8"><circle cx="106" cy="98" r="2"/><circle cx="160" cy="173" r="2"/><circle cx="279" cy="89" r="2"/><circle cx="375" cy="48" r="2"/><circle cx="812" cy="92" r="2"/><circle cx="914" cy="150" r="2"/></g>
<path fill="#fce9ba" d="M221 87a38 38 0 1 0 48 53 42 42 0 0 1-48-53z"/>
<path fill="#35596b" d="M0 334Q124 236 236 296t240 8 215 7 269-81v279H0z"/><path fill="#244755" d="M0 381q148-99 274-42t304 51 382-67v232H0z"/>
<path fill="#243d50" d="M0 438l103-91 109 89v115H0zM140 448l89-67 90 63v111H140z"/>
<g fill="#d9a15c"><rect x="67" y="453" width="31" height="34" rx="2"/><rect x="119" y="453" width="32" height="34" rx="2"/><rect x="212" y="468" width="28" height="28" rx="2"/></g>
<path fill="#19333d" d="M0 543h960v147H0z"/><path fill="#526467" d="M494 535h200l200 155H317z"/><path fill="#72827c" d="M511 535h161l106 155H386z"/>
<path fill="#ded2b7" d="M443 309l236-144 224 161v224H443z"/><path fill="#aa9e87" d="M445 530h457v20H445z"/>
<path fill="#243447" d="M416 317l260-177 251 170-15 24-235-152-243 157z"/>
<path fill="#c1b298" d="M678 190l225 137v204H678z"/>
<path fill="#43505a" d="M525 363h130v180H525z"/><path fill="url(#light)" d="M537 375h106v157H537z"/>
<path fill="#957651" d="M585 375h7v157h-7zM537 440h106v7H537z"/>
<path fill="#52646b" d="M730 365h127v95H730z"/><path fill="#f9d899" d="M739 375h109v76H739z"/><path fill="#a28761" d="M790 375h6v76h-6zM739 411h109v5H739z"/>
<path fill="#fce6af" d="M480 398h19v25h-19z"/><ellipse cx="576" cy="473" rx="211" ry="144" fill="url(#glow)"/>
<path d="M0 592q102-31 224-15t101 113H0zM960 573q-105-35-174 13t-11 104h185z" fill="#183139"/>
<g fill="#315453"><ellipse cx="89" cy="578" rx="80" ry="36"/><ellipse cx="167" cy="586" rx="64" ry="30"/><ellipse cx="900" cy="580" rx="88" ry="40"/><ellipse cx="814" cy="598" rx="69" ry="27"/></g>
<ellipse cx="415" cy="639" rx="93" ry="15" fill="#152b39" opacity=".4"/>
<!-- 明かりのある玄関へ、鞄を手に歩く訪問看護師 -->
<path fill="#243745" d="M390 523l30 1 6 52-24 53h-21l14-56-9-34z"/><path fill="#354e58" d="M421 525l27-8 13 43 11 43-14 11-28-53-14-23z"/>
<path fill="#e8d4a7" d="M380 621q11 5 24 0l5 10-5 6h-30q-4-6 6-16zM454 608l17-10 12 11 17 4q6 3 0 10h-26l-11-5z"/>
<path fill="#78a9a4" d="M396 450l22-8 24 11q14 28 9 72l-25 16-39-9q-8-49 9-82z"/>
<path fill="#59908b" d="M441 458q12 4 18 27l17 24-10 9-22-23-12-21z"/>
<path fill="#f1c59d" d="M465 506q11-1 13 7l-4 9-13-4z"/>
<path fill="#2a404b" d="M461 528q1-21 15-19 15 2 14 21h-5q0-14-9-15t-10 13z"/><path fill="#263b4b" d="M450 529l43-4 10 41-56 4z"/><path fill="#c7aa72" d="M452 541l43-3 1 5-45 3z"/>
<path fill="#f1c59d" d="M409 427h16l1 20-13 7-11-7z"/><path fill="#f1c59d" d="M403 403q18-12 33 5l3 17-8 12-17 0-10-14z"/>
<path fill="#293540" d="M401 426q-11-14-6-26 7-15 23-15 19 0 22 17l-7 7-15-4-12 12 2 10z"/><path fill="#293540" d="M396 409q-14 1-16 15l4 18 15-5z"/>
<path d="M403 454q-5 24-13 39l-10 21" fill="none" stroke="#9fc4b8" stroke-width="9" stroke-linecap="round"/><path d="M380 512l-3 9" stroke="#edbf9b" stroke-width="8" stroke-linecap="round"/>
</svg>
''', encoding='utf-8')
