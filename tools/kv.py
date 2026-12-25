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
