// どのページにもある動き：メニュー、下のボタン、求人ページの写真・お気に入り・共有
(()=>{
const D=document,$=s=>D.querySelector(s),$$=s=>[...D.querySelectorAll(s)],m=$('.mn');
for(const b of $$('.mb,.tb button'))b.onclick=()=>m.showModal();
m.onclick=e=>{if(e.target===m||e.target.closest('a'))m.close()};
const get=()=>{try{return JSON.parse(localStorage.okiniiri)||[]}catch{return[]}};
const id=D.body.dataset.job;
if(id){
  const hs=$$('.dh .ht,.sd .ht'),dr=()=>hs.forEach(h=>h.setAttribute('aria-pressed',get().includes(id)));
  hs.forEach(h=>h.onclick=()=>{const l=get();try{localStorage.okiniiri=JSON.stringify(l.includes(id)?l.filter(x=>x!==id):[...l,id])}catch{}dr()});dr();
  for(const b of $$('.sr'))b.onclick=async()=>{const u=location.href.split('#')[0];try{if(navigator.share)await navigator.share({title:D.title,url:u});else{await navigator.clipboard.writeText(u);$('.toast').hidden=false;setTimeout(()=>$('.toast').hidden=true,2200)}}catch{}};
  $('.bk0').onclick=e=>{if(D.referrer.startsWith(location.origin)&&history.length>1){e.preventDefault();history.back()}};
  const g=$('.gl'),d=$$('.dots i');g.addEventListener('scroll',()=>{const n=Math.round(g.scrollLeft/g.clientWidth);d.forEach((x,i)=>x.classList.toggle('on',i===n))},{passive:true});
  addEventListener('scroll',()=>$('.dh').classList.toggle('on',scrollY>360),{passive:true});
}})()
