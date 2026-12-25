// ---------- medali: bandul sungguhan, terdorong oleh gulir dan kursor, lalu diam sendiri
const bandul=[...document.querySelectorAll('.medal,.gantung')].map((e,i)=>({e,x:i?0:11,v:0,f:[.62,.95,.88][i]||.9,k:i%2?-1:1}));
let idBandul=0,laluBandul=0;
const ayun=t=>{
  const dt=Math.min(.034,(t-laluBandul)/1000||.016);laluBandul=t;let hidup=false;
  for(const b of bandul){pegas(b,0,dt,1/b.f,.075);b.x=Math.max(-22,Math.min(22,b.x));if(Math.abs(b.x)>.04||Math.abs(b.v)>.2)hidup=true;else b.x=b.v=0;b.e.style.rotate=b.x.toFixed(2)+'deg'}
  idBandul=hidup?requestAnimationFrame(ayun):0;
};
const dorong=(b,v)=>{if(diam.matches||!b)return;b.v+=v;if(!idBandul){laluBandul=performance.now();idBandul=requestAnimationFrame(ayun)}};
dorong(bandul[0],0);
document.querySelectorAll('.medal,.kel').forEach(e=>e.addEventListener('pointerenter',a=>{if(a.pointerType==='mouse')dorong(bandul.find(b=>b.e===e||e.contains(b.e)),Math.sign(a.movementX||1)*46)}));
// ---------- pita dan sabuk: melambat halus saat disentuh kursor, melaju sedikit saat halaman digulir
const lajur=[...document.querySelectorAll('.run')].map(e=>({e,r:1,induk:e.parentElement,sabuk:!!e.closest('.sabuk')}));
let laju=0,idLaju=0,laluLaju=0,gulirY=scrollY,gulirT=0;
const maju=()=>{
  {const t=performance.now();if(laluLaju)ukurBeban(t-laluLaju);laluLaju=t}
  laju*=.93;let gerak=laju>.02;
  for(const l of lajur){const stop=akar.classList.contains('henti')||!l.abaikan&&l.induk.matches(':hover')||l.induk.matches(':focus-within'),ke=stop||ringan&&laju>.12?0:1+(l.sabuk&&!ringan?Math.min(3.5,laju*1.3):0);
    if(Math.abs(ke-l.r)>.01){l.r+=(ke-l.r)*.11;gerak=true}else l.r=ke;
    const a=l.e.getAnimations()[0];if(a&&Math.abs(a.playbackRate-l.r)>.02||a&&l.r===0&&a.playbackRate)a.playbackRate=l.r}
  idLaju=gerak?requestAnimationFrame(maju):0;if(!idLaju)laluLaju=0;
};
const aturLaju=()=>{if(!diam.matches&&!idLaju)idLaju=requestAnimationFrame(maju)};
for(const l of lajur)for(const n of['pointerenter','pointerleave','focusin','focusout'])l.induk.addEventListener(n,()=>{if(n==='pointerleave')l.abaikan=false;aturLaju()});
addEventListener('scroll',()=>{const t=performance.now(),dt=t-gulirT,v=dt<120?(scrollY-gulirY)/Math.max(8,dt):0;gulirY=scrollY;gulirT=t;if(!v||diam.matches)return;
  laju=Math.min(3,Math.max(laju,Math.abs(v)));if(scrollY<innerHeight*2.2){aturLaju();if(!ringan)for(const b of bandul)if(Math.abs(b.v)<60)dorong(b,b.k*Math.max(-9,Math.min(9,v*3.2)))}},{passive:true});
// ---------- sorot menu yang mengikuti kursor
{const m=$('menu'),s=m.firstElementChild;let ada=false;
m.addEventListener('pointerover',e=>{const a=e.target.closest('a');if(!a||e.pointerType!=='mouse')return;s.style.clipPath=`inset(0 ${m.clientWidth-a.offsetLeft-a.offsetWidth}px 0 ${a.offsetLeft}px round 999px)`;s.style.opacity=1;if(!ada){ada=true;s.offsetWidth;s.classList.add('siap')}});
m.addEventListener('pointerleave',()=>{s.style.opacity=0;ada=false;s.classList.remove('siap')})}
// ---------- kilau sekali pada piala, dan saat kursor masuk ke panelnya
{let akhir=0;const kilau=()=>{if(diam.matches||ringan||performance.now()-akhir<5000)return;akhir=performance.now();const k=$('kilau');k.animate([{opacity:1},{opacity:1}],{duration:1500});k.animate([{transform:'translateX(-100%)'},{transform:'translateX(100%)'}],{duration:1500,easing:'cubic-bezier(.65,0,.15,1)',pseudoElement:'::before'})};
setTimeout(kilau,1300);document.querySelector('.podium').addEventListener('pointerenter',kilau)}
const namaJeda=()=>{const b=$('jeda');b['_aria-label']=diam.matches?'Nyalakan gerak':akar.classList.contains('henti')?'Jalankan pita':'Hentikan pita berjalan';b.setAttribute('aria-label',T(b['_aria-label']))};
function aturGerak(hidup){
  gerakHidup=hidup;try{hidup?localStorage.gerak='hidup':localStorage.removeItem('gerak')}catch{}
  $('gerak').media=hidup?'all':'(prefers-reduced-motion:no-preference)';$('tenang').media=hidup?'not all':'(prefers-reduced-motion:reduce)';
  akar.classList.remove('henti');for(const l of lajur){l.r=1;l.abaikan=true}if(hidup)E.otomatis=true;namaJeda();tandaEtalase();bangun();aturLaju();if(hidup)dorong(bandul[0],60);
}
mintaTenang.addEventListener('change',()=>{namaJeda();tandaEtalase();aturLaju()});
new ResizeObserver(()=>{const on=$('tabs').lastElementChild;on.classList.remove('siap');geserTab();ukurEtalase()}).observe($('tabs'));
// bagian yang mulai terlihat menjernih sekali; kalau browser tidak mendukung, semuanya langsung tampil
if(window.IntersectionObserver&&!diam.matches){
  akar.classList.add('js');
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting||e.boundingClientRect.top<0){e.target.classList.add('ada');io.unobserve(e.target);if(e.target.matches('.silang'))setTimeout(()=>e.target.classList.add('beres'),1700);if(e.target.matches('.bingkai'))bandul.slice(1).forEach((b,i)=>setTimeout(()=>dorong(b,b.k*70),520+i*110))}}),{rootMargin:'0px 0px -8% 0px'});
  document.querySelectorAll('.m,.batang').forEach(e=>io.observe(e));
}
// piala, medali dan tiket mengikuti kursor dengan pegas; berhenti sendiri setelah diam
if(matchMedia('(hover:hover) and (pointer:fine)').matches){
  const hero=document.querySelector('.hero'),benda=[...hero.querySelectorAll('[data-dalam]')].map(e=>[e,+e.dataset.dalam]);
  let tx=0,ty=0,x=0,y=0,vx=0,vy=0,id=0,lalu=0;
  const langkah=t=>{
    let dt=Math.min(.032,(t-lalu)/1000||.016);lalu=t;
    for(;dt>0;dt-=.008){const h=Math.min(.008,dt);vx+=((tx-x)*60-vx*15.5)*h;vy+=((ty-y)*60-vy*15.5)*h;x+=vx*h;y+=vy*h}
    for(const[e,d]of benda)if(!ringan||e.matches('.tiket'))e.style.transform=`translate3d(${(x*d).toFixed(2)}px,${(y*d*.7).toFixed(2)}px,0)`;
    id=Math.abs(tx-x)+Math.abs(ty-y)+Math.abs(vx)+Math.abs(vy)>.002?requestAnimationFrame(langkah):0;
  };
  const mulai=()=>{if(!id){lalu=performance.now();id=requestAnimationFrame(langkah)}};
  hero.addEventListener('pointermove',e=>{if(diam.matches)return;const k=hero.getBoundingClientRect();tx=(e.clientX-k.left)/k.width*2-1;ty=(e.clientY-k.top)/k.height*2-1;mulai()});
  hero.addEventListener('pointerleave',()=>{tx=ty=0;mulai()});
}
