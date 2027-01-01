// まとめて問い合わせる。入力した文字は、この画面の中だけで扱う（保存しない・送らない・アドレスに入れない）
(()=>{
const R=document.getElementById('toi'),$=s=>R.querySelector(s),$$=s=>[...R.querySelectorAll(s)],copy=R.classList.contains('cp'),F=$('form');
const today=new Date(Date.now()+324e5).toISOString().slice(0,10),ls=$('.ls'),id=location.hash.slice(1);
let all=$$('.cd').filter(x=>x.dataset.u>=today||(x.remove(),0));
const base=all.find(x=>x.dataset.i===id);if(!base){$('.st').hidden=true;return}
$('[data-q="0"]').hidden=true;$('[data-q="1"]').hidden=false;
const b=base.dataset,box=x=>x.querySelector('input');
$('.fr').hidden=false;$('.fr b').textContent=b.s;$('.fr span').textContent=base.querySelector('.tt span').textContent;
// 近さ。地域、働き方、オンコール、特徴の順に見る。同じ事業所は重ねて出さない
const km=(p,q)=>{if(!p||!q)return 99;const[a,c]=p.split(','),[d,f]=q.split(',');return Math.hypot((a-d)*111,(c-f)*90)};
const TG={'短い時間で働ける':1,'ブランクのある人も応募できる':1,'60':1};
const near=x=>{const d=x.dataset,k=km(b.l,d.l),w=[];let n=0;
  if(d.c===b.c){n+=4;w.push('同じ地域')}else if(k<9){n+=3;w.push('近くの地域')}else if(k<16)n+=1;
  if(d.e===b.e){n+=3;if(d.e!=='常勤')w.push(d.e)}
  if(d.o===b.o){n+=3;w.push({なし:'オンコールなし',選べる:'オンコールを選べる',応相談:'オンコール応相談（免除未確認）',要確認:'オンコール要確認',あり:'オンコールあり'}[d.o])}
  for(const t of d.t.split('|'))if(t&&b.t.split('|').includes(t)){n+=TG[t]?2:1;w.push(t==='60'?'60代の職員がいる':t)}
  return{x,n:n-k/1000,w}};
const seen=new Set([b.s]),A=all.filter(x=>x!==base).map(near).sort((p,q)=>q.n-p.n).filter(({x})=>!seen.has(x.dataset.s)&&seen.add(x.dataset.s));
ls.textContent='';
for(const{x,w}of A){for(const t of w.slice(0,3)){const s=document.createElement('span');s.textContent=t;x.querySelector('.wy').append(s)}ls.append(x)}
A.forEach(({x},i)=>x.hidden=i>3);const al=$('.al');al.hidden=A.length<5;al.onclick=()=>{A.forEach(({x})=>x.hidden=false);al.hidden=true;box(A[4].x).focus()};
const to=()=>[base,...A.map(a=>a.x).filter(x=>box(x).checked)];
const done=new Set;
const draw=()=>{const n=to().length;$('#nx').textContent=n>1?`${n}か所を選んで次へ`:'この1か所だけで次へ';for(const x of $$('.num'))x.textContent=n+'か所';if(!copy)$('#send').textContent=`${n}か所に送る（見本）`;
  for(const u of $$('.to')){u.textContent='';for(const x of to()){const l=document.createElement('li'),t=document.createElement('b');t.textContent=x.dataset.s;l.append(t);
    if(copy){const a=document.createElement('a');a.href=x.dataset.h;a.target='_blank';a.rel='noopener';a.textContent=/^http/.test(x.dataset.h)?'公式ページを開く':'求人ページを開く';const d=document.createElement('span');d.className='dn';d.textContent=done.has(x)?'開きました':'';a.onclick=()=>{done.add(x);d.textContent='開きました'};l.append(a);if(x.dataset.n){const p=document.createElement('a');p.href='tel:'+x.dataset.n;p.textContent=x.dataset.n;l.append(p)}if(x.dataset.m){const p=document.createElement('a');p.href='mailto:'+x.dataset.m+'?subject='+encodeURIComponent('訪問看護の求人について')+'&body='+encodeURIComponent($('#tx').textContent);p.textContent='メールアプリで送る';l.append(p)}l.append(d)}
    else if(x!==base&&u.closest('[data-q="3"]')){const c=document.createElement('button');c.type='button';c.textContent='外す';c.setAttribute('aria-label',x.dataset.s+'を外す');c.onclick=()=>{box(x).checked=false;$('#ok').checked=false;draw();$('[data-q="3"] h2').focus()};l.append(c)}
    u.append(l)}}};
const val=k=>{const v=F.elements[k];return v?(v.value||'').trim():''},ask=()=>[...F.querySelectorAll('[name=ask]:checked')].map(x=>x.value);
const text=()=>{const a=ask(),L=['はじめまして。訪問看護の求人を見て、ご連絡しました。'];
  if(!copy){L.push('',`お名前：${val('name')}`,`メールアドレス：${val('mail')}`);if(val('tel'))L.push(`電話番号：${val('tel')}`)}else L.push('');
  L.push(`資格：${val('lic')}`,`訪問看護の経験：${val('exp')}`,'',`聞きたいこと：${a.join('、')}`);if(val('msg'))L.push('',val('msg'));L.push('','どうぞよろしくお願いいたします。');return L.join('\n')};
let cur=1;
const go=(n,push=true)=>{cur=n;for(const s of $$('[data-q]'))s.hidden=+s.dataset.q!==n;$$('.st li').forEach((x,i)=>{const o=i<n;x.classList.toggle('on',o);i===Math.min(n,3)-1?x.setAttribute('aria-current','step'):x.removeAttribute('aria-current')});
  if(n===3){$('#tx').textContent=text();if(!copy)$('#ok').checked=false}draw();if(push)try{history.pushState({toi:n},'')}catch{}
  const h=$(`[data-q="${n}"] h2`);scrollTo(0,0);if(h&&push)h.focus({preventScroll:true})};
addEventListener('popstate',e=>go(e.state&&e.state.toi||1,false));
const err=(k,m)=>{const p=$('#er-'+k),i=F.elements[k];p.textContent=m;p.hidden=!m;if(i&&i.setAttribute)i.setAttribute('aria-invalid',!!m);return m?k:''};
F.onsubmit=ev=>{ev.preventDefault();const bad=[];
  if(!copy)bad.push(err('name',val('name')?'':'お名前を書いてください'),err('mail',/^\S+@\S+\.\S+$/.test(val('mail'))?'':'メールアドレスを確かめてください'));
  bad.push(err('lic',val('lic')?'':'資格を選んでください'),err('exp',val('exp')?'':'どちらかを選んでください'),err('ask',ask().length?'':'1つ以上選んでください'));
  const f=bad.find(Boolean);if(f){F.querySelector(`[name=${f}]`).focus();return}go(A.length?2:3)};
F.oninput=e=>{const p=$('#er-'+e.target.name);if(p&&!p.hidden)err(e.target.name,'')};ls.onchange=draw;$('#nx').onclick=()=>go(3);
for(const x of $$('.bk'))x.onclick=()=>go(cur===3&&!A.length?1:cur-1);
if(copy)$('#cp').onclick=async()=>{let ok=true;try{await navigator.clipboard.writeText($('#tx').textContent)}catch{const s=getSelection(),r=document.createRange();r.selectNodeContents($('#tx'));s.removeAllRanges();s.addRange(r);try{ok=document.execCommand('copy')}catch{ok=false}}$('#cped').textContent=ok?'コピーしました。下の公式ページを開いて、貼り付けてください。':'コピーできませんでした。文を長押しして選んでください。'};
else $('#send').onclick=()=>{const m=$('#ok').checked?'':'送る先を確かめて、チェックを入れてください',p=$('#er-ok');p.textContent=m;p.hidden=!m;if(m)$('#ok').focus();else go(4)};
const ot=$('.ot');if(ot)ot.hash=b.i;draw();$$('.st li')[0].classList.add('on');
})()
