// Menyatukan semuanya: menggambar ulang, alamat, tombol, lalu memuat data.
function semua(){
  tetap();if(!data.length)return;
  const n=k=>data.filter(r=>grup(r)===k).length;
  GRUP.forEach(([k],i)=>gulung($('n'+(i+1)),n(k)));
  $('baru').textContent=T('Data diperbarui {0}. {1} lomba tercatat.',tgl(diperbarui),data.length);
  carikan();gambar();musim();pita();aturLaju();
}
function rute(){
  const h=decodeURIComponent(location.hash.slice(1));if(h==='tentang')return $('tentang').open||$('tentang').showModal();if(['musim','carikan'].includes(h))return $(h).scrollIntoView();
  if(GRUP.some(g=>g[0]===h)){s.grup=h;s.id='';gambar(1);return $('atasdaftar').scrollIntoView()}
  if(/^\d{4}-\d\d$/.test(h)){const r=data.find(x=>x.bulan===h);if(!r)return;s.grup=h<today.slice(0,7)?'selesai':(data.find(x=>x.bulan===h&&grup(x)==='berlangsung')?'berlangsung':grup(r));s.bulan[s.grup]=h;gambar(1);return $('atasdaftar').scrollIntoView()}
  const r=data.find(x=>x.id===h);if(!r)return;
  s.id=h;s.kat=s.q='';$('q').value='';if(grup(r)){s.grup=grup(r);s.bulan[s.grup]=s.grup==='selesai'?r.bulan:''}
  gambar();$(h)?.scrollIntoView();
}
document.addEventListener('click',e=>{
  const a=e.target.closest('a[href^="#"]');
  if(a&&a.hash===location.hash&&a.hash){e.preventDefault();return a.hash==='#atas'?scrollTo(0,0):rute()}
  if(a?.hash==='#atas'){e.preventDefault();history.replaceState(null,'',location.pathname);return scrollTo(0,0)}
  const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(b.id==='bahasa'){gantiBahasa(semua)}
  else if(b.id==='tema')gantiTema(b);
  else if(b.id==='jeda'){if(mintaTenang.matches)aturGerak(diam.matches);else{akar.classList.toggle('henti');namaJeda();waktuPutar();aturLaju()}}
  else if(b.id==='buka-tentang')$('tentang').showModal();
  else if(d.grup){const u=k=>GRUP.findIndex(g=>g[0]===k),arah=Math.sign(u(d.grup)-u(s.grup));s.grup=d.grup;s.id='';history.replaceState(null,'','#'+d.grup);gambar(arah?[arah*56,0]:1);if(!b.isConnected)document.querySelector(`#tabs [data-grup="${d.grup}"]`)?.focus({preventScroll:true})}
  else if('bulan'in d){s.bulan[s.grup]=d.bulan;const atas=$('list').getBoundingClientRect().top<0;gambar(1);if(!b.isConnected)document.querySelector(`#bulan [data-bulan="${d.bulan}"]`)?.focus({preventScroll:true});if(atas)$('list').scrollIntoView()}
  else if('kat'in d){s.kat=d.kat;gambar(1)}
  else if(d.lompat){s.kat=d.lompat;s.q='';$('q').value='';ada();$('atasdaftar').scrollIntoView()}
  else if(d.bidang){$('jenis').value=d.bidang;$('kapan').value='999';carikan();$('carikan').scrollIntoView()}
  else if(d.geser){tangan();tuju(E.ke+ +d.geser,.5);kabarEtalase()}
  else if(b.id==='putar'&&diam.matches){E.otomatis=true;aturGerak(true)}
  else if(b.id==='putar'){E.otomatis=!$('putar').classList.contains('jalan');if(E.otomatis&&akar.classList.contains('henti'))$('jeda').click();waktuPutar()}
  else if('longgar'in d){if($('kapan').value&&$('kapan').value!=='999')$('kapan').value='999';else $('jenis').value='';carikan();$('jenis').focus({preventScroll:true})}
  else if('reset'in d){s.q=s.kat='';$('q').value='';gambar();$('q').focus()}
  else if(d.salin){const u=location.href.split('#')[0]+'#'+d.salin;(navigator.clipboard?.writeText(u)??Promise.reject()).then(()=>{b.textContent=T('Tautan disalin')},()=>{b.textContent=u})}
});
// pindah ke kelompok pertama yang punya hasil
const ada=()=>{const k=GRUP.map(g=>g[0]).find(k=>data.some(r=>grup(r)===k&&cocok(r)));if(k)s.grup=k;s.id='';gambar(1)};
$('cariawal').addEventListener('submit',e=>{e.preventDefault();s.q=$('q0').value.trim().toLowerCase();$('q').value=$('q0').value.trim();s.kat='';ada();$('q0').blur();$('atasdaftar').scrollIntoView()});
$('tentang').addEventListener('click',e=>{if(e.target===e.currentTarget)e.target.close()});
$('q').addEventListener('input',e=>{s.q=e.target.value.trim().toLowerCase();gambar()});
$('pilih').addEventListener('change',e=>{s.bulan[s.grup]=e.target.value;gambar(1)});
for(const i of['jenis','kapan'])$(i).addEventListener('change',()=>{carikan()});
$('bidang').addEventListener('change',musim);
document.fonts.ready.then(()=>{lebarPil();geserTab()});
addEventListener('hashchange',rute);

// browser yang akselerasi grafisnya mati memakai penggambar perangkat lunak; itu terbaca dari namanya
if(paksa==='ringan')jadiRingan();
else if(!paksa)(window.requestIdleCallback||setTimeout)(()=>{try{const g=document.createElement('canvas').getContext('webgl'),x=g?.getExtension('WEBGL_debug_renderer_info');if(g&&/basic render|swiftshader|llvmpipe|software/i.test(g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.RENDERER)))jadiRingan();g?.getExtension('WEBGL_lose_context')?.loseContext()}catch{}},{timeout:900});
warnaBar();namaJeda();tetap();
fetch('data/lomba.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw r.status;return r.json()}).then(j=>{data=j.lomba.filter(r=>r.bulan);diperbarui=j.diperbarui;semua();rute()})
.catch(()=>{$('list').innerHTML=`<p class="none">${T('Daftar lomba gagal dimuat. Coba muat ulang halaman ini.')}</p>`});
