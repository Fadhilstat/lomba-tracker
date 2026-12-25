// Halaman satu lomba: sisa hari, kalender, bahasa dan tema.
{
const r=JSON.parse($('isi').textContent),g=grup(r);
function tampil(){
  tetap();
  document.querySelectorAll('[data-f]').forEach(e=>{e.textContent=T(e.dataset.f,tgl(e.dataset.v))});
  document.querySelectorAll('[data-en]').forEach(e=>{e.textContent=e.dataset[bahasa]});
  $('sisa').textContent=r.status==='perkiraan'?nama(r.bulan):g==='selesai'?T('Pendaftaran sudah ditutup'):g==='berlangsung'?sisa(r):T('Dibuka {0}',tgl(r.mulai));
  if(r.tenggat){$('tanggal').textContent=g==='selesai'?tgl(r.tenggat):T('Pendaftaran ditutup {0}.',tgl(r.tenggat));
    $('kalender').hidden=g==='selesai';$('kalender').innerHTML=`<div class="simpan"><p>${T('Simpan tenggat ke kalender')}</p>${kalender(r,'go')}</div>`}
}
// halaman dibuat seminggu sekali, jadi lomba yang sudah tutup disembunyikan saat dibuka
const lain=[...document.querySelectorAll('[data-tutup]')];lain.forEach(e=>{e.hidden=e.dataset.tutup<today});
if($('mirip')&&lain.every(e=>e.hidden))$('mirip').hidden=true;
document.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
  if(b.id==='bahasa')gantiBahasa(tampil);
  else if(b.id==='tema')gantiTema(b);
  else if(b.id==='salin')salin(b,r.id);
});
warnaBar();tampil();
}
