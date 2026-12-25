// Musim lomba, angka yang menggulung, pita dan sabuk.
function musim(){
  lebarPil();
  const v=$('bidang').value,akhir=today.slice(0,7),bl=[...Array(12)].map((_,i)=>new Date(Date.UTC(+akhir.slice(0,4),+akhir.slice(5)-12+i,1)).toISOString().slice(0,7));
  const x=data.filter(r=>r.tenggat&&bidang(r,v)),n=bl.map(m=>x.filter(r=>r.bulan===m).length),maks=Math.max(...n),total=n.reduce((a,b)=>a+b,0);
  const bulan=(m,o)=>waktu(m+'-01',{month:o}),b=$('batang'),p=$('puncak'),teks=maks?bl.filter((_,i)=>n[i]===maks).slice(0,3).map(m=>bulan(m,'long')).join(', ')+'.':'...';
  // batangnya tetap elemen yang sama, jadi tingginya bergerak dari nilai lama ke nilai baru
  if(b.children.length!==12)b.innerHTML=bl.map((m,i)=>`<a href="#${m}" style="--i:${i}"><span class="tiang"><i></i></span><span><b></b><span class="bl"></span></span></a>`).join('');
  bl.forEach((m,i)=>{const a=b.children[i];a.classList.toggle('ramai',!!maks&&n[i]===maks);a.style.setProperty('--t',maks?(n[i]/maks).toFixed(3):0);a.setAttribute('aria-label',nama(m)+', '+T('{0} lomba',n[i]));a.querySelector('.bl').textContent=bulan(m,'short');angka(a.querySelector('b'),n[i])});
  if(p.textContent!==teks){p.textContent=teks;if(!diam.matches)p.animate([{opacity:0,filter:'blur(8px)',translate:'0 .25em'},{opacity:1,filter:'none',translate:'none'}],{duration:480,easing:LEMBUT})}
  $('dasar').textContent=T('Dihitung dari {0} lomba dengan tenggat di 12 bulan terakhir, termasuk bulan ini, menurut tiga sumber kami.',total)+(total<20?' '+T('Datanya masih sedikit, jadi anggap ini gambaran kasar.'):'');
}
// angka kecil yang menghitung naik atau turun ke nilai barunya
function angka(e,ke){
  const dari=e._n;e._n=ke;cancelAnimationFrame(e._r);if(dari===undefined||diam.matches||dari===ke){e.textContent=ke;return}
  const mulai=performance.now(),f=t=>{const k=Math.min(1,Math.max(0,(t-mulai)/650));e.textContent=Math.round(dari+(ke-dari)*(1-(1-k)**4));if(k<1)e._r=requestAnimationFrame(f)};e._r=requestAnimationFrame(f);
}
// angka besar yang menggulung per digit
const gulung=(e,n)=>{e.innerHTML=`<span class="sr">${n}</span>`+[...String(n)].map((a,j)=>`<span class="gulung" aria-hidden="true" style="--a:${a};--j:${j}"><i>${[...'0123456789'].map(x=>`<span>${x}</span>`).join('')}</i></span>`).join('')};
// Pita berjalan: isi digandakan sampai lebih lebar dari layar, salinannya disembunyikan dari pembaca layar.
function jalan(el,isi,laju){
  const ul=a=>`<ul${a?' aria-hidden="true" inert':''}>${isi.map(x=>`<li>${x}</li>`).join('')}</ul>`;
  el.innerHTML=ul();const satu=el.scrollWidth,n=Math.max(1,Math.ceil(screen.width*1.1/(satu||1e4)));
  el.innerHTML=ul()+ul(1).repeat(2*n-1);el.style.setProperty('--dur',Math.round(satu*n/laju)+'s');
}
function pita(){
  const x=data.filter(r=>grup(r)==='berlangsung'),nanti=data.filter(r=>grup(r)!=='selesai');
  if(x.length)jalan($('run'),x.slice(0,12).map(r=>`<a href="#${esc(r.id)}"><span>${esc(r.judul)}</span> <b>${sisa(r).toLowerCase()}</b></a>`),42);
  jalan($('sabuk1'),KATEGORI.map(k=>`<button type="button" data-lompat="${k}">${T(k)} <small>${nanti.filter(r=>r.kategori.includes(k)).length}</small></button>`),46);
  jalan($('sabuk2'),kelompok(nanti,r=>r.bulan).sort((a,b)=>a[0]<b[0]?-1:1).map(([m,r])=>`<a href="#${m}">${nama(m)} <small>${T('{0} lomba',r.length)}</small></a>`),38);
  // dua tiket di halaman depan: yang paling dekat tapi masih sempat dikerjakan
  const pas=x.filter(r=>jarak(r.tenggat)>=3&&!r.cek&&r.judul.length<60);
  ['tiket1','tiket2'].forEach((i,n)=>{const r=pas[n],e=$(i);e.hidden=!r;if(r){e.href='#'+r.id;e.innerHTML=`<b>${sisa(r)}</b><span>${esc(r.judul)}</span>`}});
  $('pintas').innerHTML=[...$('jenis').options].slice(1).map(o=>`<button type="button" data-bidang="${o.value}">${o.textContent[0].toUpperCase()+o.textContent.slice(1)}</button>`).join('');
}
