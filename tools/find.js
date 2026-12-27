(()=>{
const $=s=>document.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],F=$('#jobs'),sb=$('.sb'),grid=$('.jobs'),rows=$('.rows');
const today=new Date(Date.now()+324e5).toISOString().slice(0,10),week=new Date(Date.now()+324e5-1728e5).toISOString().slice(0,10);
// 端末の中だけに置く。使えない設定でも、探すことはできる
const box=(s,k)=>({get(){try{return JSON.parse(s()[k])}catch{return null}},set(v){try{s()[k]=JSON.stringify(v)}catch{}}});
const keep=box(()=>sessionStorage,'sagasu'),fav=box(()=>localStorage,'okiniiri');
let likes=new Set(fav.get()||[]);
const all=$$('.job',grid).filter(x=>x.dataset.u>=today||(x.remove(),0));
for(const x of all)if(x.dataset.d>=week&&!x.querySelector('.new.on'))x.querySelector('.new').hidden=false;
const S={p:'',e:'',o:'',t:[]},LB={p:'すべての地域',e:'常勤もパートも',o:'こだわらない'};
const has=(x,s)=>{const d=x.dataset;return(!s.p||d.p===s.p||d.p+'|'+d.c===s.p)&&(!s.e||d.e===s.e)&&(!s.o||d.o===s.o)&&(s.t||[]).every(t=>t==='fav'?likes.has(d.i):d.t.split('|').includes(t))};
const on=()=>S.p||S.e||S.o||S.t.length;
const hearts=()=>{for(const b of $$('.ht',F)){const v=likes.has(b.closest('.job').dataset.i);b.setAttribute('aria-pressed',v)}const c=$('.ch [value=fav]');c.hidden=!likes.size&&!S.t.includes('fav')};
const arrows=r=>{const l=r.querySelector('.ln'),[a,b]=r.querySelectorAll('.ar button');a.disabled=l.scrollLeft<4;b.disabled=l.scrollLeft+l.clientWidth>l.scrollWidth-4;r.querySelector('.ar').hidden=a.disabled&&b.disabled};
// 横に並ぶ一覧。3件以上あるまとまりだけを出す。求人が少ないあいだは、まとめずに全部を並べる
const prefs=[...new Set(all.map(x=>x.dataset.p))].map(p=>[p+'の求人',{p}]).sort((a,b)=>all.filter(x=>has(x,b[1])).length-all.filter(x=>has(x,a[1])).length);
const sets=[['新しく載った求人',null],['オンコールなしで働ける',{o:'なし'}],...prefs,['パートで働ける',{e:'パート'}],...$$('.ch button:not([value=fav])').map(b=>[b.dataset.r,{t:[b.value]}]),['オンコールを選べる',{o:'選べる'}],['常勤の求人',{e:'常勤'}]];
if(all.length>=6)for(const[h,s]of sets){
  if(rows.children.length>8)break;
  const m=all.filter(x=>!s||has(x,s));if(m.length<3||(s&&m.length===all.length))continue;
  const r=document.createElement('section');r.className='rw';
  r.innerHTML='<div class="hd"><h3></h3><div class="ar"><button type="button" aria-label="前へ">‹</button><button type="button" aria-label="次へ">›</button></div></div><div class="ln"></div>';
  const t=r.querySelector('h3');if(s){const b=document.createElement('button');b.type='button';b.textContent=h;b.onclick=()=>{Object.assign(S,{p:'',e:'',o:'',t:[]},s,{t:[...(s.t||[])]});draw();top()};t.append(b)}else t.textContent=h;
  const l=r.querySelector('.ln');m.forEach(x=>l.append(x.cloneNode(true)));
  r.querySelectorAll('.ar button').forEach((b,i)=>b.onclick=()=>l.scrollBy({left:(i?1:-1)*l.clientWidth*.9,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}));
  l.addEventListener('scroll',()=>arrows(r),{passive:true});rows.append(r)}
const a1=$('.ar1');if(a1){a1.querySelectorAll('.ar button').forEach((b,i)=>b.onclick=()=>{const l=a1.querySelector('.ln');l.scrollBy({left:(i?1:-1)*l.clientWidth*.9,behavior:'smooth'})});a1.querySelector('.ln').addEventListener('scroll',()=>arrows(a1),{passive:true});for(const b of $$('.pl',a1))b.onclick=()=>{Object.assign(S,{p:b.value,e:'',o:'',t:[]});draw();F.scrollIntoView()}}
addEventListener('resize',()=>$$('.rw').forEach(arrows));
const top=()=>{if(F.getBoundingClientRect().top<0)F.scrollIntoView()};
const name=k=>S[k]?sb.querySelector(`[name=${k}][value="${S[k]}"]`).dataset.n:LB[k];
const draw=()=>{
  let n=0;for(const x of all){const k=has(x,S);x.hidden=!k;n+=k}
  const list=!on()&&rows.children.length>0;rows.hidden=!list;grid.hidden=list;$('.res').hidden=!on();
  $('#cnt').textContent=n?n+'件の求人があります。':S.t.includes('fav')&&!likes.size?'お気に入りはまだありません。':'条件に合う求人はありません。条件をゆるめてみてください。';
  $('.fn').hidden=!S.t.includes('fav');
  for(const k of'peo'){const f=sb.querySelector(`.fi[data-k=${k}]`);f.querySelector('.op span').textContent=name(k);f.classList.toggle('set',!!S[k]);f.querySelector(`[value="${S[k]}"]`).checked=true}
  const c=[...'peo'].filter(k=>S[k]).map(name);$('.mo span').textContent=c.join('・');$('.mo').classList.toggle('v',!!c.length);
  {const s=document.querySelectorAll('.cs span');if(s.length)[...'peo'].forEach((k,i)=>s[i].textContent=S[k]?name(k):['地域','働き方','オンコール'][i])}
  $('.se i').textContent=n+'件を見る';
  for(const b of $$('.ch button'))b.setAttribute('aria-pressed',S.t.includes(b.value));
  hearts();keep.set(S);document.querySelectorAll('.tb a').forEach((a,i)=>i<2&&(!!i===S.t.includes('fav')?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current')));$$('.rw').forEach(arrows)};
// 検索
const phone=matchMedia('(max-width:760px)'),fi=$$('.fi',sb);
const pick=f=>{for(const x of fi){const v=x===f;x.querySelector('.pop').hidden=!v;x.querySelector('.op').setAttribute('aria-expanded',v)}sb.classList.toggle('act',!!f)};
const rest=()=>[...document.body.children,...document.querySelector('main').children,...F.children].filter(x=>!x.contains(sb)&&x.tagName!=='SCRIPT');
const sheet=v=>{sb.classList.toggle('open',v);document.documentElement.style.overflow=v?'hidden':'';for(const x of rest())x.inert=v;pick(v?fi[0]:null);(v?$('.x'):$('.mo')).focus({preventScroll:true})};
const close=()=>sb.classList.contains('open')?sheet(false):pick(null);
$('.mo').onclick=()=>sheet(true);$('.x').onclick=close;
fi.forEach((f,i)=>{
  f.querySelector('.op').onclick=()=>pick(f.querySelector('.pop').hidden?f:null);
  f.addEventListener('change',e=>{S[f.dataset.k]=e.target.value;draw()});
  // 指やマウスで選んだら次の項目へ。矢印キーで選んでいるあいだは動かさない
  f.querySelector('.pop').addEventListener('click',e=>{if(e.detail&&e.target.tagName!=='INPUT'&&e.target.closest('label'))next=setTimeout(()=>pick(fi[i+1]||null),120)})});
let next;sb.onsubmit=e=>{e.preventDefault();clearTimeout(next);close();F.scrollIntoView()};
addEventListener('keydown',e=>{if(e.key==='Escape'&&(sb.classList.contains('act')||sb.classList.contains('open'))){const b=sb.querySelector('[aria-expanded=true]');close();if(!phone.matches)b?.focus()}});
addEventListener('pointerdown',e=>{if(!phone.matches&&!sb.contains(e.target))pick(null)});
phone.addEventListener('change',()=>{if(sb.classList.contains('open'))sheet(false)});
const clear=()=>{Object.assign(S,{p:'',e:'',o:'',t:[]});draw()};
$$('.clr').forEach(b=>b.onclick=clear);
F.addEventListener('click',e=>{
  const h=e.target.closest('.ht'),c=e.target.closest('.ch button');
  if(h){const i=h.closest('.job').dataset.i;likes=new Set(fav.get()||likes);likes.has(i)?likes.delete(i):likes.add(i);fav.set([...likes]);S.t.includes('fav')?draw():hearts()}
  if(c){S.t=S.t.includes(c.value)?S.t.filter(t=>t!==c.value):[...S.t,c.value];draw();top()}});
const o=keep.get();if(o){for(const k of'peo')if([...$$(`[name=${k}]`,sb)].some(r=>r.value===o[k]))S[k]=o[k];S.t=(o.t||[]).filter(t=>$$('.ch button').some(b=>b.value===t))}
draw();
// 検索が画面の上へ隠れたら、ヘッダーの小さい検索を出す
const cs=document.querySelector('.cs');if(cs){new IntersectionObserver(([x])=>document.body.classList.toggle('dn',!x.isIntersecting&&x.boundingClientRect.top<80),{rootMargin:'-80px 0px 0px'}).observe($('.ba'));
  cs.onclick=e=>{e.preventDefault();scrollTo({top:0});pick(fi[0]);fi[0].querySelector('.op').focus({preventScroll:true})}}
const favs=()=>{if(location.hash==='#okiniiri'){Object.assign(S,{p:'',e:'',o:'',t:['fav']});draw();scrollTo(0,0)}};addEventListener('hashchange',favs);favs();
const tb=document.querySelectorAll('.tb a');tb.forEach((a,i)=>a.addEventListener('click',e=>{if(i<2){e.preventDefault();history.replaceState(null,'',i?'#okiniiri':'#jobs');Object.assign(S,{p:'',e:'',o:'',t:i?['fav']:[]});draw();scrollTo(0,0)}}));
})()
