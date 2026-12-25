// Daftar per bulan: satu baris lomba, tab, kategori, bulan.
function item(r){
  const g=grup(r),est=r.status==='perkiraan',buka=g==='berlangsung',nanti=g==='akan-datang'&&!est,arsipkan=g==='selesai';
  const teks=r.jenis_link==='panduan'?T('Buka panduan'):r.jenis_link==='sosial'?T('Buka akun panitia'):!buka?T('Buka situs'):T('Daftar');
  const ket=buka?`<p class="left${jarak(r.tenggat)<=3?' soonest':''}">${sisa(r)}${r.cek?T(', cek tanggalnya'):''}</p>`:nanti?`<p class="left">${T('Dibuka {0}',tgl(r.mulai))}</p>`:'';
  const asal=r.resmi?T('Tenggat sudah dicek di situs resmi panitia.'):est?T('Belum ada jadwal resmi untuk edisi berikutnya.'):T('Tenggat diambil dari {0} dan belum dicocokkan dengan situs panitia.',r.nama_sumber);
  const isi=est||!r.tenggat?'':nanti?T('Gelombang ini dibuka {0} dan ditutup {1}. Tanyakan ke panitia apakah gelombang sebelumnya masih berjalan.',tgl(r.mulai),tgl(r.tenggat)):buka?T('Pendaftaran ditutup {0}.',tgl(r.tenggat)):T('Pendaftaran sudah ditutup {0}.',tgl(r.tenggat));
  const catatan=bahasa==='en'?r.catatan_en:r.catatan,tombol=buka||nanti,label=r.link?teks:T('Lihat info');
  return `<article class="item" id="${esc(r.id)}"><details${s.id===r.id?' open':''}><summary><h4>${esc(r.judul)}</h4><p class="meta">${esc(kat(r))} ${r.biaya&&!arsipkan?`<span class="biaya">${T(BIAYA[r.biaya])}</span> `:''}<span class="det">${T('Detail')}</span></p>${ket}</summary>
  <div class="more">${isi?`<p>${esc(isi)}</p>`:''}${catatan?`<p>${esc(catatan)}</p>`:''}${r.bukti?`<p>${est?T('Edisi terakhir: {0}',esc(r.bukti)):T('Tertulis di sumber: {0}',esc(r.bukti))}</p>`:''}<p>${esc(asal)}</p>
  <div class="links">${!tombol&&r.link?`<a href="${esc(r.link)}" target="_blank" rel="noopener">${teks}</a>`:''}<a href="${esc(r.sumber)}" target="_blank" rel="noopener">${T('Baca di {0}',esc(r.nama_sumber))}</a><a href="${esc(alamat(r.id))}">${T('Halaman lomba')}</a><button type="button" data-salin="${esc(r.id)}">${T('Salin tautan')}</button></div>${tombol?`<div class="links simpan"><span>${T('Simpan tenggat:')}</span>${kalender(r)}</div>`:''}</div></details>
  ${tombol?`<a class="go" href="${esc(r.link||r.sumber)}" target="_blank" rel="noopener" aria-label="${label}: ${esc(r.judul)}">${label}</a>`:''}</article>`;
}
const kelompok=(rows,f)=>{const m=new Map;for(const r of rows){const k=f(r);m.has(k)?m.get(k).push(r):m.set(k,[r])}return[...m]};
const perHari=rows=>`<div class="days">${rows.map((r,i)=>`<div class="row${i&&rows[i-1].tenggat===r.tenggat&&r.tenggat?' lagi':''}" style="--i:${i}"><div class="date">${r.tenggat?`<b>${+r.tenggat.slice(8)}</b><span>${waktu(r.tenggat,{weekday:'short'})}</span>`:`<span>${T('Perkiraan')}</span>`}</div>${item(r)}</div>`).join('')}</div>`;

// Isi ditulis ulang hanya bila berubah, supaya tombol yang sama tetap ada dan warnanya bisa bergerak halus.
const pasang=(el,html)=>{if(el._h!==html){el._h=html;el.innerHTML=html}};
const tekan=(el,k,v)=>{for(const b of el.querySelectorAll('button'))b.setAttribute('aria-pressed',b.dataset[k]===v)};
// Lapisan hitam adalah salinan baris tab. Lebar tiap salinan disamakan dengan tombol aslinya supaya tulisannya jatuh tepat di tengah di semua browser.
function geserTab(){
  const b=$('tabs').querySelector('[aria-pressed=true]'),on=$('tabs').lastElementChild;if(!b||!on.offsetWidth)return;
  const a=b.getBoundingClientRect(),k=on.getBoundingClientRect(),n=k.width/on.offsetWidth;
  const lebar=[...on.previousElementSibling.children].map(e=>e.getBoundingClientRect().width/n);[...on.children].forEach((e,i)=>e.style.cssText=`flex:none;width:${lebar[i].toFixed(3)}px;padding-inline:0;justify-content:center`);
  on.style.clipPath=`inset(0 ${((k.right-a.right)/n).toFixed(2)}px 0 ${((a.left-k.left)/n).toFixed(2)}px round 999px)`;
  if(!on.classList.contains('siap'))requestAnimationFrame(()=>requestAnimationFrame(()=>{on.classList.add('siap');$('rail').classList.add('siap')}));
}
function gambar(gerak){
  const pas=data.filter(cocok),x=pas.filter(r=>grup(r)===s.grup),arsip=s.grup==='selesai';
  if(arsip)x.reverse();
  const tab=GRUP.map(([k,t])=>[k,`${T(t)} <small>${pas.filter(r=>grup(r)===k).length}</small>`]),[asli,atas]=$('tabs').children;
  pasang(asli,tab.map(([k,t])=>`<button type="button" data-grup="${k}">${t}</button>`).join(''));
  pasang(atas,tab.map(([,t])=>`<span>${t}</span>`).join(''));
  tekan(asli,'grup',s.grup);geserTab();
  pasang($('chips'),['',...KATEGORI].map(k=>`<button type="button" data-kat="${k}">${T(k||'Semua')}</button>`).join(''));
  tekan($('chips'),'kat',s.kat);
  const bln=kelompok(x,r=>r.bulan);
  let pilih=s.bulan[s.grup]||'';
  if(s.q)pilih='';else if(!bln.some(b=>b[0]===pilih))pilih=arsip&&bln.length?bln[0][0]:'';
  const opsi=[...(arsip&&!s.q?[]:[['',T('Semua bulan'),x.length]]),...bln.map(([m,r])=>[m,nama(m),r.length])];
  pasang($('bulan'),opsi.map(([v,t,n])=>`<button type="button" data-bulan="${v}">${t}<span>${n}</span></button>`).join(''));
  tekan($('bulan'),'bulan',pilih);$('rail').style.setProperty('--n',opsi.findIndex(o=>o[0]===pilih));
  $('pilih').innerHTML=opsi.map(([v,t,n])=>`<option value="${v}"${v===pilih?' selected':''}>${t} (${n})</option>`).join('');
  const tampil=pilih?bln.filter(b=>b[0]===pilih):bln;
  let h=tampil.map(([m,r])=>`<section class="${arsip?'shut':''}"><h3 class="bln">${nama(m)}</h3>${perHari(r)}</section>`).join('');
  if(!x.length){
    const lain=GRUP.filter(([k])=>pas.some(r=>grup(r)===k));
    h=`<div class="none"><p>${s.q?T('Tidak ada lomba "{0}" di kelompok ini.',esc(s.q)):T('Tidak ada lomba {0} di kelompok ini.',esc(T(s.kat).toLowerCase()))}</p>${lain.map(([k,t])=>`<button type="button" class="plain" data-grup="${k}">${T('Lihat {0} di {1}',pas.filter(r=>grup(r)===k).length,T(t))}</button>`).join('')}<button type="button" class="plain" data-reset>${T('Hapus pencarian dan kategori')}</button></div>`;
  }else if(arsip&&pilih){const i=bln.findIndex(b=>b[0]===pilih);if(bln[i+1])h+=`<p><button type="button" class="plain" data-bulan="${bln[i+1][0]}">${T('Lihat {0}',nama(bln[i+1][0]))}</button></p>`}
  const daftar=$('list'),tampak=e=>{const k=e.getBoundingClientRect();return k.bottom>0&&k.top<innerHeight?k:null},lama=new Map;
  if(gerak&&!diam.matches)for(const e of daftar.querySelectorAll('.item')){const k=tampak(e.parentElement);if(k)lama.set(e.id,k)}
  daftar.innerHTML=h;
  if(gerak&&diam.matches)daftar.animate([{opacity:.25},{opacity:1}],{duration:200,easing:'ease-out'});
  if(gerak&&!diam.matches){
    const[gx,gy]=Array.isArray(gerak)?gerak:[0,18];let u=0;
    for(const b of daftar.querySelectorAll('.row')){const k=tampak(b);if(!k){if(u)break;continue}
      const a=gx?null:lama.get(b.lastElementChild.id);
      if(a){const x=a.left-k.left,y=a.top-k.top;if(x||y)b.animate([{transform:`translate(${x}px,${y}px)`},{transform:'none'}],{duration:460,easing:LEMBUT})}
      else b.animate([{opacity:0,transform:`translate(${gx}px,${gy}px)`},{opacity:1,transform:'none'}],{duration:440,delay:Math.min(u,9)*28,easing:LEMBUT,fill:'backwards'});
      u++}
    for(const j of daftar.querySelectorAll('.bln')){if(tampak(j))j.animate([{opacity:0,transform:`translateX(${gx*.6}px)`},{opacity:1,transform:'none'}],{duration:440,easing:LEMBUT})}
  }
  $('kabar').textContent=T('{0} lomba ditampilkan',tampil.reduce((n,b)=>n+b[1].length,0));
}
const lebarPil=()=>{for(const p of document.querySelectorAll('.pil select')){
  const u=document.createElement('span');u.textContent=p.selectedOptions[0]?.textContent;u.style.cssText='position:absolute;visibility:hidden;white-space:nowrap';p.parentElement.append(u);
  const em=parseFloat(getComputedStyle(p).fontSize);p.style.width=((u.offsetWidth+1)/em+1.72).toFixed(3)+'em';u.remove()}};
const bidang=(r,v)=>!v||v.split(',').some(k=>r.kategori.includes(k));
