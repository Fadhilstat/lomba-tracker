// Etalase lomba di bawah kalimat pencari, dan pegas yang dipakai semua gerak.
// ---------- pegas: redam 1 berarti tanpa pantulan, respon dalam detik
const pegas=(o,ke,dt,respon=.45,redam=1)=>{const w=2*Math.PI/respon;for(let h;dt>0;dt-=h){h=Math.min(.004,dt);o.v+=(w*w*(ke-o.x)-2*redam*w*o.v)*h;o.x+=o.v*h}};
// ---------- mode ringan: komputer yang menggambar tanpa kartu grafis mendapat gerak yang sama, tanpa blur, putaran 3D dan pudar
let ringan=false,berat=0;
const jadiRingan=()=>{if(ringan)return;ringan=true;akar.classList.add('ringan');if(E.n)susunEtalase()};
// 24 gambar terlambat yang menumpuk selama ada gerak berarti alat ini kewalahan
const paksa=new URLSearchParams(location.search).get('gerak'); // ?gerak=penuh atau ?gerak=ringan untuk membandingkan
const ukurBeban=ms=>{if(ringan||paksa||ms>250)return;berat=Math.max(0,berat+(ms>24?1:-.5));if(berat>=24)jadiRingan()};
// ---------- etalase lomba
const E={el:[],n:0,x:0,v:0,ke:0,buka:{x:1,v:0},putar:false,w:1,id:0,lalu:0,seret:null,respon:.5,redam:1,otomatis:true,lihat:false};
const mod=(a,n)=>((a%n)+n)%n;
function susunEtalase(){
  const batas=ringan?1.45:2.5,datar=ringan||diam.matches,w=E.w,langkah=w*.87,s=E.buka.x,condong=datar?0:Math.max(-7,Math.min(7,E.v*-1.6));
  E.el.forEach((e,i)=>{
    let d=i-E.x;if(E.putar){d=mod(d,E.n);if(d>E.n/2)d-=E.n}
    const a=Math.abs(d),t=Math.sign(d);
    if(a>batas){if(e.style.visibility!=='hidden')e.style.visibility='hidden';return}
    const a1=Math.min(a,1),a2=Math.max(0,a-1);
    e.style.visibility='';e.style.zIndex=50-Math.round(a*10);
    e.style.transform=`translate3d(${(t*(a1+a2*.6)*langkah*s).toFixed(1)}px,0,0) ${datar?'':`rotateY(${(-t*a1*26*s+condong).toFixed(2)}deg)`} scale(${(1-.17*a1-.1*a2).toFixed(4)})`;
    e.style.opacity=ringan?1:(Math.max(0,1-.3*a1-.5*a2)*(a<.5?1:Math.min(1,s))).toFixed(3);
    e.style.filter=datar||a<.03?'none':`blur(${Math.min(5,a*3).toFixed(1)}px)`;
    // lapisan yang tertutup penuh tidak ikut digambar
    const c=Math.min(100,a*122).toFixed(1);
    e.firstElementChild.style.opacity=c<=0?0:1;e.lastElementChild.style.visibility=c>=100?'hidden':'';
    e.lastElementChild.style.clipPath=d>0?`inset(0 ${c}% 0 0)`:`inset(0 0 0 ${c}%)`;
  });
}
function jalanEtalase(t){
  if(E.id&&E.lalu)ukurBeban(t-E.lalu);const dt=Math.min(.034,(t-E.lalu)/1000||.016);E.lalu=t;
  if(!E.seret)pegas(E,E.ke,dt,E.respon,E.redam);
  pegas(E.buka,1,dt,1.05,.86);
  const usai=!E.seret&&Math.abs(E.ke-E.x)<.0008&&Math.abs(E.v)<.004&&Math.abs(1-E.buka.x)<.001&&Math.abs(E.buka.v)<.004;
  if(usai){E.x=E.ke;E.v=0;E.buka={x:1,v:0}}
  susunEtalase();E.id=usai?0:requestAnimationFrame(jalanEtalase);
}
const bangun=()=>{if(diam.matches){const ganti=E.x!==E.ke;E.x=E.ke;E.v=0;E.buka.x=1;susunEtalase();if(ganti)$('tiga').animate([{opacity:.25},{opacity:1}],{duration:240,easing:'ease-out'});return}if(!E.id){E.lalu=performance.now();E.id=requestAnimationFrame(jalanEtalase)}};
function tuju(k,respon=.5,redam=1){
  if(!E.putar)k=Math.max(0,Math.min(E.n-1,k));
  E.ke=k;E.respon=respon;E.redam=redam;tandaEtalase();bangun();
}
function tandaEtalase(){
  const k=E.n?mod(E.ke,E.n):0;E.el.forEach((e,i)=>{e.inert=i!==k});
  $('ke').textContent=T('{0} dari {1}',k+1,E.n);waktuPutar();
}
// batang isi pada tombol tengah sekaligus menjadi pengatur waktu putar otomatis
let hitung;
function waktuPutar(){
  hitung?.cancel();hitung=null;const hidup=E.otomatis&&E.n>1&&!diam.matches&&!akar.classList.contains('henti');
  $('putar').classList.toggle('jalan',hidup);
  $('putar').setAttribute('aria-label',hidup?T('Hentikan putar otomatis'):T('Putar otomatis'));
  if(!hidup)return;
  hitung=$('putar').firstElementChild.animate([{transform:'scaleX(0)'},{transform:'scaleX(1)'}],{duration:5200,easing:'linear'});
  hitung.onfinish=()=>tuju(E.putar||E.ke<E.n-1?E.ke+1:0,.95);
  jedaPutar();
}
const jedaPutar=()=>{if(hitung?.playState==='finished'||!hitung)return;const t=$('tiga'),stop=!E.lihat||E.seret||t.matches(':hover')||t.contains(document.activeElement)&&document.activeElement.matches(':focus-visible');stop?hitung.pause():hitung.playState==='paused'&&hitung.play()};
const tangan=()=>{if(E.otomatis){E.otomatis=false;waktuPutar()}};
const ukurEtalase=()=>{const e=E.el[0];if(e){E.w=e.offsetWidth;susunEtalase()}};
function carikan(){
  lebarPil();
  const v=$('jenis').value,k=$('kapan').value;
  const x=data.filter(r=>bidang(r,v)&&(k?grup(r)==='berlangsung'&&jarak(r.tenggat)<=+k:grup(r)==='akan-datang'));
  // yang masih sempat dikerjakan lebih dulu; yang tutup hari ini, besok, atau diragukan tanggalnya di belakang
  if(k){const telat=r=>+(jarak(r.tenggat)<2||r.cek);x.sort((a,b)=>telat(a)-telat(b))}
  const muka=r=>{const est=r.status==='perkiraan',buka=!!k,url=r.link||r.sumber,label=!r.link?T('Lihat info'):r.jenis_link==='panduan'?T('Buka panduan'):r.jenis_link==='sosial'?T('Buka akun panitia'):buka?T('Daftar'):T('Buka situs'),besar=est?waktu(r.bulan+'-01',{month:'short'}):+(buka?r.tenggat:r.mulai).slice(8);
    return `<span class="tgl" aria-hidden="true">${besar}</span><p class="kira${buka&&jarak(r.tenggat)<=3?' soonest':''}">${buka?sisa(r):est?T('Sekitar {0}',nama(r.bulan)):T('Dibuka {0}',tgl(r.mulai))}</p><h3>${esc(r.judul)}</h3><p class="meta">${esc(kat(r))}${buka?`<br>${T('Pendaftaran ditutup {0}.',tgl(r.tenggat))}`:''}</p><a class="go" href="${esc(url)}" target="_blank" rel="noopener" draggable="false" aria-label="${label}: ${esc(r.judul)}">${label}</a>`};
  const t=$('tiga');t.classList.toggle('kosong',!x.length);
  t.innerHTML=x.length?x.map(r=>{const m=muka(r);return `<article class="kartu"><div class="muka">${m}</div><div class="muka tinta" aria-hidden="true" inert>${m}</div></article>`}).join('')
    :`<div class="none"><p>${T('Belum ada yang cocok.')}</p><button type="button" class="plain" data-longgar>${T(k&&k!=='999'?'Coba kapan saja':'Coba semua bidang')}</button></div>`;
  E.el=[...t.querySelectorAll('.kartu')];E.n=E.el.length;E.putar=E.n>4;E.x=E.ke=E.v=0;E.buka={x:diam.matches?1:0,v:0};
  $('geser').hidden=E.n<2;ukurEtalase();tandaEtalase();if(E.lihat)bangun();
}
{
  const t=$('tiga');let jejak=[],klik=false;
  t.addEventListener('dragstart',e=>e.preventDefault());
  t.addEventListener('pointerdown',e=>{if(e.button||!E.n||E.seret||e.isPrimary===false)return;klik=false;E.seret={id:e.pointerId,x0:e.clientX,y0:e.clientY,p0:E.x,geser:false};jejak=[[e.timeStamp,e.clientX]]});
  t.addEventListener('pointermove',e=>{
    const g=E.seret;if(!g||e.pointerId!==g.id)return;const dx=e.clientX-g.x0;
    if(!g.geser){if(Math.abs(dx)<8||Math.abs(dx)<Math.abs(e.clientY-g.y0))return;g.geser=true;g.x0=e.clientX;g.p0=E.x;t.setPointerCapture(g.id);t.classList.add('seret');tangan();bangun();return}
    jejak.push([e.timeStamp,e.clientX]);while(jejak.length>2&&e.timeStamp-jejak[0][0]>90)jejak.shift();
    let p=g.p0-(e.clientX-g.x0)/(E.w*.87);
    // di ujung barisan kartu makin berat ditarik, tidak berhenti mendadak
    if(!E.putar){const b=p<0?0:p>E.n-1?E.n-1:p,l=p-b;p=b+l*.55/(1+.55*Math.abs(l)*2)}
    E.v=(p-E.x)*30;E.x=p;
  });
  const lepas=e=>{
    const g=E.seret;if(!g||e.pointerId!==g.id)return;E.seret=null;
    if(!g.geser)return;t.classList.remove('seret');klik=true;setTimeout(()=>{klik=false},60);
    const a=jejak[0],b=jejak.at(-1),v=e.timeStamp-b[0]>70||b[0]===a[0]?0:-(b[1]-a[1])/(b[0]-a[0])*1000/(E.w*.87);
    E.v=v;const dasar=Math.round(g.p0),jauh=Math.round(E.x+v*.24);tuju(Math.max(dasar-3,Math.min(dasar+3,jauh)),.52,Math.abs(v)>.6?.8:1);
  };
  t.addEventListener('pointerup',lepas);t.addEventListener('pointercancel',lepas);
  t.addEventListener('click',e=>{
    if(klik){e.preventDefault();e.stopPropagation();return}
    if(!E.n||e.target.closest('.go'))return;const k=t.getBoundingClientRect(),d=e.clientX-k.left-k.width/2;
    if(Math.abs(d)>E.w/2){tangan();tuju(E.ke+Math.sign(d))}
  },true);
  t.addEventListener('keydown',e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d&&E.n){e.preventDefault();tangan();tuju(E.ke+d,.32);kabarEtalase()}});
  let roda=0,akhir;
  t.addEventListener('wheel',e=>{if(!E.n||Math.abs(e.deltaX)<=Math.abs(e.deltaY))return;e.preventDefault();tangan();roda+=e.deltaX;if(Math.abs(roda)>70){tuju(E.ke+Math.sign(roda));roda=-Math.sign(roda)*140}clearTimeout(akhir);akhir=setTimeout(()=>{roda=0},160)},{passive:false});
  for(const n of['pointerenter','pointerleave','focusin','focusout'])t.addEventListener(n,()=>requestAnimationFrame(jedaPutar));
  if(window.IntersectionObserver)new IntersectionObserver(([e])=>{E.lihat=e.isIntersecting;if(E.lihat&&E.buka.x<1)bangun();jedaPutar()},{threshold:.35}).observe(t);else E.lihat=true;
}
const kabarEtalase=()=>{const e=E.el[mod(E.ke,E.n)];$('kabar').textContent=e.querySelector('h3').textContent+', '+e.querySelector('.kira').textContent};
