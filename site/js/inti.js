// Dipakai semua halaman: bahasa, tanggal, kelompok lomba, tema.
const $=i=>document.getElementById(i),akar=document.documentElement,mintaTenang=matchMedia('(prefers-reduced-motion:reduce)');
// Perangkat yang mematikan animasi mendapat versi tenang, kecuali pengunjungnya menekan "Nyalakan gerak".
let gerakHidup=false;try{gerakHidup=localStorage.gerak==='hidup'}catch{}
const diam={get matches(){return mintaTenang.matches&&!gerakHidup}};
const KATEGORI=['Data science','Statistika','Analisis data','Infografis','Poster','Karya tulis ilmiah','Esai','Business plan','Business case','Hackathon','Olimpiade sains'];
const BIAYA={gratis:'Gratis',berbayar:'Berbayar'};
const GRUP=[['berlangsung','Berlangsung'],['akan-datang','Akan datang'],['selesai','Selesai']];
let bahasa=akar.lang==='en'?'en':'id';
// Teks asli berbahasa Indonesia, padanan Inggrisnya di en.js. {0} tempat nilai, a|b bentuk tunggal dan jamak.
const T=(teks,...v)=>{let x=bahasa==='en'?EN[teks]??teks:teks;const p=x.split('|');if(p[1])x=v[0]===1?p[0]:p[1];return x.replace(/\{(\d)\}/g,(_,i)=>v[i])};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Jakarta'}).format(new Date());
const utc=d=>Date.parse(d+'T00:00:00Z');
const waktu=(d,o)=>new Intl.DateTimeFormat(bahasa==='en'?'en-GB':'id-ID',{timeZone:'UTC',...o}).format(utc(d));
const jarak=d=>Math.round((utc(d)-utc(today))/864e5);
const nama=m=>waktu(m+'-01',{month:'long',year:'numeric'});
const tgl=d=>waktu(d,{day:'numeric',month:'long',year:'numeric'});
const grup=r=>!r.bulan?'':r.status==='perkiraan'?'akan-datang':r.tenggat<today?'selesai':r.mulai&&r.mulai>today?'akan-datang':'berlangsung';
const s={grup:'berlangsung',bulan:{},kat:'',q:'',id:''};
let data=[],diperbarui='';

const sisa=r=>{const n=jarak(r.tenggat);return n===0?T('Tutup hari ini'):n===1?T('Tutup besok'):T('{0} hari lagi',n)};
const kat=r=>r.kategori.map(k=>T(k)).join(', ');
const cocok=r=>(!s.kat||r.kategori.includes(s.kat))&&(!s.q||(r.judul+' '+(r.penyelenggara||'')+' '+r.kategori.join(' ')+' '+kat(r)).toLowerCase().includes(s.q));
const LEMBUT='cubic-bezier(.22,1,.36,1)';
function tetap(){
  akar.lang=bahasa;
  document.querySelectorAll('[data-t]').forEach(e=>{e.dataset.t||=e.textContent;e.textContent=T(e.dataset.t)});
  document.querySelectorAll('[aria-label]:not(.go):not(#bahasa),[placeholder],img[alt]:not([alt=""])').forEach(e=>{for(const a of['aria-label','placeholder','alt'])if(e.hasAttribute(a)){e['_'+a]??=e.getAttribute(a);e.setAttribute(a,T(e['_'+a]))}});
  $('bahasa').textContent=bahasa==='en'?'ID':'EN';$('bahasa').lang=bahasa==='en'?'id':'en';
  $('bahasa').setAttribute('aria-label',bahasa==='en'?'ID, ganti ke bahasa Indonesia':'EN, switch to English');
}
const halus=f=>document.startViewTransition&&!diam.matches?document.startViewTransition(f):f();
const simpan=(k,v)=>{try{localStorage[k]=v}catch{}};
const warnaBar=()=>{const w=getComputedStyle(document.body).backgroundColor;document.querySelectorAll('meta[name=theme-color]').forEach(m=>{if(akar.dataset.theme)m.content=w})};
const gantiBahasa=gambarUlang=>{bahasa=bahasa==='en'?'id':'en';simpan('bahasa',bahasa);halus(gambarUlang)};
// tema baru membuka seperti lingkaran dari tombolnya
function gantiTema(b){
  const g=(akar.dataset.theme||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'))==='dark'?'light':'dark';simpan('tema',g);
    const k=b.getBoundingClientRect(),x=k.left+k.width/2,y=k.top+k.height/2,R=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y));akar.classList.add('lingkar');
    const v=halus(()=>{akar.dataset.theme=g;warnaBar()});
    if(v)v.ready.then(()=>akar.animate({clipPath:[`circle(0 at ${x}px ${y}px)`,`circle(${R}px at ${x}px ${y}px)`]},{duration:620,easing:'cubic-bezier(.65,0,.15,1)',pseudoElement:'::view-transition-new(root)'})).catch(()=>{});
    (v?.finished??Promise.resolve()).finally(()=>akar.classList.remove('lingkar'))
}
// alamat halaman satu lomba, dan dua cara menyimpan tenggatnya
const alamat=id=>'/lomba/'+encodeURIComponent(id)+'/';
const kalender=(r,kelas='')=>{
  const d=r.tenggat.replaceAll('-',''),b=new Date(utc(r.tenggat)+864e5).toISOString().slice(0,10).replaceAll('-','');
  const u='https://calendar.google.com/calendar/render?'+new URLSearchParams({action:'TEMPLATE',text:'Pendaftaran ditutup: '+r.judul,dates:d+'/'+b,details:(r.link||r.sumber)+'\n'+location.origin+alamat(r.id)});
  return `<a class="${kelas}" href="${esc(u)}" target="_blank" rel="noopener">Google Calendar</a><a class="${kelas}" href="${esc(alamat(r.id))}tenggat.ics" type="text/calendar">${T('Apple atau Outlook')}</a>`;
};
const salin=(b,id)=>{const u=location.origin+alamat(id);(navigator.clipboard?.writeText(u)??Promise.reject()).then(()=>{b.textContent=T('Tautan disalin')},()=>{b.textContent=u})};
