"""Checks the page in a real browser. Not part of the weekly run.

Needs: pip install playwright, and Chrome. Run: python tests/tampilan.py [folder for screenshots]
Looks for sideways overflow, overlapping parts on the front page, small touch targets, uneven pills and weak contrast,
on the home page and on the contest pages most likely to break.
Runs with ordinary scrollbars and without field-sizing, because many visitors have neither the hidden kind nor that feature.
"""
import functools
import http.server
import os
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parent.parent / "site"
sys.path.insert(0, str(SITE.parent / "scripts"))
import pages  # noqa: E402
SIZES = [(240, 400), (280, 653), (320, 480), (320, 568), (360, 640), (360, 800), (390, 844), (430, 932), (540, 720), (600, 960),
         (568, 320), (667, 375), (844, 390), (932, 430), (768, 1024), (820, 1180), (1024, 1366), (1024, 1024), (1024, 768), (1180, 820),
         (1280, 720), (1366, 768), (1568, 766), (1440, 900), (1920, 1080), (1080, 1920), (2560, 1080), (2560, 1440), (3440, 1440), (3840, 2160),
         (344, 413), (600, 600), (600, 525), (720, 720), (884, 1104), (884, 774)]  # folding phones and square windows
LOOK = """() => {
  const out=[], box=e=>e.getBoundingClientRect(), show=e=>e&&e.offsetParent&&getComputedStyle(e).visibility!=='hidden';
  const text=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
  const hit=(a,b,p=0)=>a.width&&b.width&&a.left<b.right-p&&b.left<a.right-p&&a.top<b.bottom-p&&b.top<a.bottom-p;
  if(document.documentElement.scrollWidth>innerWidth) out.push('overflow '+(document.documentElement.scrollWidth-innerWidth));
  const q=s=>document.querySelector(s), hero=box(q('.hero')), parts={};
  for(const [k,e] of Object.entries({lead:q('.antar'),form:q('.cariawal'),pills:q('.pintas')})) if(show(e)) parts[k]=k==='form'?box(e):text(e);
  document.querySelectorAll('.judul span').forEach((e,i)=>parts['word'+i]=text(e));
  // the trophy: wide cup on top, narrow stem and base below. object-fit can leave empty room, so measure the drawn part.
  const im=e=>{const r=box(e),k=Math.min(r.width/e.naturalWidth,r.height/e.naturalHeight),w=e.naturalWidth*k,h=e.naturalHeight*k,x=r.left+(r.width-w)/2;return{left:x+w*.04,right:x+w*.96,top:r.bottom-h*.98,bottom:r.bottom,width:w}};
  const c0=im(q('.cup img')), cw=c0.width, at=(l,r,t,b)=>({left:c0.left+cw*l,right:c0.left+cw*r,top:c0.top+(c0.bottom-c0.top)*t,bottom:c0.top+(c0.bottom-c0.top)*b,width:cw*(r-l)});
  const cups=[at(0,.92,0,.4),at(.2,.72,.4,1)], medal=show(q('.medal'))?im(q('.medal')):{width:0};
  const names=Object.keys(parts);
  names.forEach((a,i)=>{
    for(const b of names.slice(i+1)) if(!(a.startsWith('word')&&b.startsWith('word'))&&hit(parts[a],parts[b],1)) out.push(a+' x '+b);
    if(hit(parts[a],medal,2)) out.push(a+' x medal');
    for(const c of cups) if(a!=='pills'&&hit(parts[a],c,4)) out.push(a+' x cup');
    for(const e of document.querySelectorAll('.tiket')) if(show(e)&&hit(parts[a],box(e),2)) out.push(a+' x '+e.id);
    if(a!=='pills'&&(parts[a].left<hero.left||parts[a].right>hero.right+1)||parts[a].top<hero.top||parts[a].bottom>hero.bottom+1) out.push(a+' outside');
  });
  if(cw<70) out.push('trophy too small '+Math.round(cw));
  for(const e of document.querySelectorAll('.tiket')) if(show(e)){const r=box(e);if(r.left<hero.left||r.right>hero.right+1||r.bottom>hero.bottom) out.push(e.id+' outside');if(medal.width&&hit(r,medal,2))out.push(e.id+' x medal')}
  if(show(q('#tiket1'))&&show(q('#tiket2'))&&hit(box(q('#tiket1')),box(q('#tiket2')),2)) out.push('tickets overlap');
  const nav=[...document.querySelectorAll('.nav .mark,.nav .menu a,.nav .alat button')].filter(show).map(box); for(let i=1;i<nav.length;i++) if(nav[i].left<nav[i-1].right-1) out.push('menu overlap'); if(nav.at(-1).right>innerWidth) out.push('menu outside');
  for(const e of document.querySelectorAll('.tabs button,.chips button,.rail button,.go,.btn,.kel h2,.alat button,.hitung,.pintas button,.pil select')) if(show(e)&&(e.scrollWidth>e.clientWidth+1&&e.clientWidth)) out.push('text cut '+e.textContent.slice(0,20));
  const t=[...document.querySelectorAll('.tabs button')].map(box); for(let i=1;i<3;i++) if(t[i].left<t[i-1].right-1) out.push('tabs overlap'); if(t[2].right>innerWidth) out.push('tabs outside');
  for(const e of document.querySelectorAll('.kartu .muka:not(.tinta)')){const m=box(e);if([...e.querySelectorAll('.go')].some(x=>x.offsetTop+x.offsetHeight>e.clientHeight-10))out.push('card overflow '+Math.round(m.height))}
  for(const e of document.querySelectorAll('.date')) if(show(e)) for(const x of e.children) if(text(x).width>box(e).width-8) out.push('date tile '+x.textContent);
  // everything inside a pill, circle or date tile sits in the middle of it. The black tab is a copy of the row, so its own text is measured.
  const mid=(name,b,parts)=>{const r=parts.filter(x=>x.width&&x.height);if(!r.length)return;const x=(Math.min(...r.map(i=>i.left))+Math.max(...r.map(i=>i.right)))/2-(b.left+b.right)/2,y=(Math.min(...r.map(i=>i.top))+Math.max(...r.map(i=>i.bottom)))/2-(b.top+b.bottom)/2;if(Math.abs(x)>1.5||Math.abs(y)>3)out.push('not centred '+name+' '+x.toFixed(1)+','+y.toFixed(1))};
  const inside=e=>[...e.childNodes].flatMap(n=>{if(n.nodeType===3&&n.data.trim()){const g=document.createRange();g.selectNodeContents(n);return[g.getBoundingClientRect()]}return n.nodeType!==1?[]:n.matches('svg')?[box(n)]:show(n)?inside(n):[]});
  for(const e of document.querySelectorAll('.tabs button,.chips button,.go,.btn,.bulat,.hitung,.pintas button,.date')) if(show(e)&&!e.closest('[inert]')) mid((e.id||e.className||e.textContent).trim().slice(0,20),box(e),inside(e));
  {const o=q('.tr.on'),tabs=[...document.querySelectorAll('.tabs button')];[...o.children].forEach((e,i)=>mid('black tab '+e.textContent,box(tabs[i]),inside(e)))}
  const lane=q('.lane'); if(lane.offsetHeight-lane.clientHeight>0) out.push('scrollbar in the strip');
  const on=q('.tr.on'), c=getComputedStyle(on).clipPath.match(/inset\\(([^)]*?)(?: round|\\))/)[1].split(' ').map(parseFloat), pill={left:box(on).left+(c[3]??c[1]??0),right:box(on).right-(c[1]??0)}, tab=q('.tabs [aria-pressed=true]');
  if(Math.abs(pill.left-box(tab).left)>1||Math.abs(pill.right-box(tab).right)>1||pill.right>box(q('.tabs')).right-4) out.push('tab pill off by '+(pill.right-box(tab).right).toFixed(1));
  for(const e of document.querySelectorAll('.tabs button')) if(text(e).right>box(e).right-5||text(e).left<box(e).left+5) out.push('tab text at the edge');
  for(const h of document.querySelectorAll('.kalimat')){const r=[...h.querySelectorAll('.pil')].map(box); for(let i=1;i<r.length;i++) if(r[i].top>r[i-1].top+10&&r[i].top-r[i-1].bottom<8) out.push('pills too close');
    for(const s of h.querySelectorAll('select')){const u=document.createElement('span');u.textContent=s.selectedOptions[0].textContent;u.style.cssText='position:absolute;white-space:nowrap';s.parentElement.append(u);const f=parseFloat(getComputedStyle(s).fontSize),room=(s.clientWidth-1.68*f-u.offsetWidth)/f;u.remove();if((room<-.02||room>.35)&&box(s).width<box(h).width-2) out.push('pill width '+room.toFixed(2))}}
  const live=[...document.querySelectorAll('.kartu')].filter(e=>!e.inert); if(live.length!==1) out.push('active cards '+live.length);
  else for(const x of live[0].firstElementChild.querySelectorAll('.kira,h3,.meta,.go')){const r=box(x),m=box(live[0]);if(r.right>m.right+1||r.bottom>m.bottom+1||x.nextElementSibling&&hit(r,box(x.nextElementSibling),1))out.push('card text '+x.className)}
  document.querySelectorAll('.kel').forEach(e=>{for(const x of e.querySelectorAll('b,h2,p'))if(hit(x.matches('b')?{...box(x),left:box(x).left,right:Math.max(...[...x.querySelectorAll('.gulung')].map(g=>box(g).right)),top:box(x).top,bottom:box(x).bottom,width:1}:text(x),im(e.querySelector('img')),2))out.push('group text x picture')});
  for(const e of document.querySelectorAll('button,a,input,select')) if(show(e)&&!e.closest('[inert]')&&box(e).height<43.5) out.push('small '+e.outerHTML.slice(0,40));
  return [...new Set(out)];
}"""
ONE = """() => {
  const out=[], box=e=>e.getBoundingClientRect(), show=e=>e.offsetParent&&getComputedStyle(e).visibility!=='hidden';
  if(document.documentElement.scrollWidth>innerWidth) out.push('overflow '+(document.documentElement.scrollWidth-innerWidth));
  const ink=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
  for(const e of document.querySelectorAll('.btn,.go,.bulat,.mirip a,dd a,.mark')) if(show(e)){const b=box(e),t=ink(e);
    if(!e.matches('dd a')&&b.height<43.5) out.push('small '+e.textContent.slice(0,20));
    if(t.left<b.left-1||t.right>b.right+1) out.push('text cut '+e.textContent.slice(0,20));
    if(e.matches('.btn,.go:not(.balik),.bulat')&&Math.abs((t.left+t.right-b.left-b.right)/2)>1.5) out.push('not centred '+e.textContent.slice(0,20))}
  const nav=[...document.querySelectorAll('.nav .mark,.nav .alat button')].map(box); for(let i=1;i<nav.length;i++) if(nav[i].left<nav[i-1].right-1) out.push('menu overlap');
  for(const s of ['.lembar','.tutup']){const c=document.querySelector(s);if(c){const b=box(c);for(const e of c.querySelectorAll('*'))if(show(e)&&(box(e).right>b.right+1||box(e).left<b.left-1))out.push('outside '+s+' '+e.tagName)}}
  if(!document.querySelector('.hilang')&&/undefined|null|NaN|\\{\\d/.test(document.body.innerText)) out.push('raw value');
  return [...new Set(out)];
}"""
CONTRAST = """() => {
  const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
  const rgb=v=>{c.clearRect(0,0,1,1);c.fillStyle=v;c.fillRect(0,0,1,1);return [...c.getImageData(0,0,1,1).data]};
  const lum=([r,g,b])=>[r,g,b].map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4}).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
  const low={};let min=99;
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(w.nextNode()){const e=w.currentNode.parentElement;if(!w.currentNode.data.trim()||!e.offsetParent||e.closest('script,style,.sr,noscript,.hantu,.tgl,.rail [aria-pressed=true]'))continue;
    let b=e;while(b&&rgb(getComputedStyle(b).backgroundColor)[3]<255&&!b.matches('.hero'))b=b.parentElement;
    const back=b&&b.matches('.hero')?getComputedStyle(document.documentElement).getPropertyValue('--brandlit'):b?getComputedStyle(b).backgroundColor:'Canvas';
    c.canvas;const p=document.createElement('i');p.style.color=back;document.body.append(p);const bg=rgb(getComputedStyle(p).color);p.remove();
    const x=lum(rgb(getComputedStyle(e).color)),y=lum(bg),r=(Math.max(x,y)+.05)/(Math.min(x,y)+.05);
    min=Math.min(min,r);if(r<4.5)low[e.tagName+'.'+e.className]=+r.toFixed(2)}
  return [+min.toFixed(2),low];
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def contest_pages(browser, url, shots):
    """The pages most likely to break: longest title, longest organizer, an estimate, a closed one, one not open yet, and the not-found page."""
    pages.main()
    _, rows, _, _ = pages.load()
    size = lambda k: max(rows, key=lambda r: len(r[k] or ""))
    pick = {"title": size("judul"), "organizer": size("penyelenggara"), "note": size("catatan"), **{g: next((r for r in rows if pages.group(r) == g), None) for g in ("berlangsung", "selesai")},
            "estimate": next(r for r in rows if r["status"] == "perkiraan"), "later": next((r for r in rows if r["tenggat"] and pages.group(r) == "akan-datang"), None)}
    paths = {k: f"lomba/{r['id']}/" for k, r in pick.items() if r} | {"missing": "404.html"}
    bad = 0
    for lang in ("id", "en"):
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.evaluate(f"localStorage.bahasa='{lang}'")
        for name, path in paths.items():
            for theme in ("light", "dark"):
                page.emulate_media(color_scheme=theme)
                page.goto(url + path)
                page.evaluate("document.fonts.ready")
                lowest, low = page.evaluate(CONTRAST)
                if low:
                    bad += 1
                    print("contrast", lang, name, theme, lowest, low)
            for w, h in SIZES:
                page.set_viewport_size({"width": w, "height": h})
                found = page.evaluate(ONE)
                if found or errors:
                    bad += 1
                    print(lang, name, f"{w}x{h}", found, errors[:1])
                if shots and w in (390, 1440):
                    page.screenshot(path=shots / f"page-{lang}-{name}-{w}.png")
    print(f"{len(paths) * 2} contest pages at {len(SIZES)} sizes")
    return bad


def main():
    shots = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url, bad = f"http://127.0.0.1:{server.server_port}/", 0
    with sync_playwright() as p:
        chrome = os.environ.get("CHROME")
        browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"], ignore_default_args=["--hide-scrollbars"]) if chrome else p.chromium.launch(channel="chrome", ignore_default_args=["--hide-scrollbars"])
        for lang in ("id", "en"):
            page = browser.new_context(reduced_motion="reduce").new_page()
            page.add_init_script("addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = 'select{field-sizing:fixed!important}'; document.head.append(s) })")
            page.goto(url)
            page.evaluate(f"localStorage.bahasa='{lang}'")
            for w, h in SIZES:
                page.set_viewport_size({"width": w, "height": h})
                page.goto(url)
                page.wait_for_selector(".item")
                page.evaluate("document.fonts.ready")
                found = page.evaluate(LOOK)
                bad += bool(found)
                if found:
                    print(lang, f"{w}x{h}", found)
                if shots:
                    page.screenshot(path=shots / f"{lang}-{w}x{h}.png")
        bad += contest_pages(browser, url, shots)
        for theme in ("light", "dark"):
            page = browser.new_context(color_scheme=theme, reduced_motion="reduce").new_page()
            page.goto(url)
            page.wait_for_selector(".item")
            lowest, low = page.evaluate(CONTRAST)
            bad += bool(low)
            print(theme, "lowest contrast", lowest, low)
        browser.close()
    print(f"{len(SIZES) * 2} layouts checked, {bad} with problems")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
