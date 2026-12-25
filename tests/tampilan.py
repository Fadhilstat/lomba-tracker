"""Checks the page in a real browser. Not part of the weekly run.

Needs: pip install playwright, and Chrome. Run: python tests/tampilan.py [folder for screenshots]
Looks for sideways overflow, overlapping parts on the front page, small touch targets and weak contrast.
"""
import functools
import http.server
import os
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parent.parent / "site"
SIZES = [(240, 400), (280, 653), (320, 480), (320, 568), (360, 640), (360, 800), (390, 844), (430, 932), (540, 720), (600, 960),
         (568, 320), (667, 375), (844, 390), (932, 430), (768, 1024), (820, 1180), (1024, 1366), (1024, 1024), (1024, 768), (1180, 820),
         (1280, 720), (1366, 768), (1568, 766), (1440, 900), (1920, 1080), (1080, 1920), (2560, 1080), (2560, 1440), (3440, 1440), (3840, 2160)]
LOOK = """() => {
  const out=[], box=e=>e.getBoundingClientRect(), show=e=>e&&e.offsetParent&&getComputedStyle(e).visibility!=='hidden';
  const text=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
  const hit=(a,b,p=0)=>a.width&&b.width&&a.left<b.right-p&&b.left<a.right-p&&a.top<b.bottom-p&&b.top<a.bottom-p;
  if(document.documentElement.scrollWidth>innerWidth) out.push('overflow '+(document.documentElement.scrollWidth-innerWidth));
  const q=s=>document.querySelector(s), hero=box(q('.hero')), parts={};
  for(const [k,e] of Object.entries({lead:q('.lead'),btn:q('.btn'),side:q('.side p'),mark:q('.mark'),alat:q('.alat')})) if(show(e)) parts[k]=k==='btn'||k==='alat'?box(e):text(e);
  document.querySelectorAll('.nav>a:not(.mark)').forEach((e,i)=>{if(show(e))parts['nav'+i]=text(e)});
  const im=e=>{const r=box(e);return{left:r.left+r.width*.04,right:r.right-r.width*.04,top:r.top+r.height*.02,bottom:r.bottom,width:r.width}};
  const c0=box(q('.cup')), at=(l,r,t,b)=>({left:c0.left+c0.width*l,right:c0.left+c0.width*r,top:c0.top+c0.height*t,bottom:c0.top+c0.height*b,width:c0.width*(r-l)});
  const cups=[at(0,1,.02,.4),at(.24,.76,.4,1)], medal=im(q('.medal')), word=box(q('.word'));
  const names=Object.keys(parts);
  names.forEach((a,i)=>{
    for(const b of names.slice(i+1)) if(hit(parts[a],parts[b],1)) out.push(a+' x '+b);
    if(hit(parts[a],medal,2)) out.push(a+' x medal');
    for(const c of cups) if(hit(parts[a],c,2)) out.push(a+' x cup');
    if(hit(parts[a],word,2)) out.push(a+' x word');
    if(parts[a].left<0||parts[a].right>innerWidth+1||parts[a].bottom>hero.bottom+1) out.push(a+' outside');
  });
  if(word.width<1) out.push('no word');
  const w=[...document.querySelectorAll('.word span')].map(box); if(w[0].left<0||w[1].right>innerWidth+1) out.push('word cut');
  for(const e of document.querySelectorAll('.tabs button,.chips button,.rail button,.go,.btn,.kata h2,.alat button')) if(show(e)&&(e.scrollWidth>e.clientWidth+1&&e.clientWidth)) out.push('text cut '+e.textContent.slice(0,20));
  const t=[...document.querySelectorAll('.tabs button')].map(box); for(let i=1;i<3;i++) if(t[i].left<t[i-1].right-1) out.push('tabs overlap'); if(t[2].right>innerWidth) out.push('tabs outside');
  document.querySelectorAll('.kata').forEach(e=>{if(hit(text(e),im(e.parentNode.querySelector('img')),2))out.push('group text x picture')});
  for(const e of document.querySelectorAll('button,a,input,select')) if(show(e)&&!e.closest('[inert]')&&box(e).height<43.5) out.push('small '+e.outerHTML.slice(0,40));
  return [...new Set(out)];
}"""
CONTRAST = """() => {
  const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
  const rgb=v=>{c.clearRect(0,0,1,1);c.fillStyle=v;c.fillRect(0,0,1,1);return [...c.getImageData(0,0,1,1).data]};
  const lum=([r,g,b])=>[r,g,b].map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4}).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
  const low={};let min=99;
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(w.nextNode()){const e=w.currentNode.parentElement;if(!w.currentNode.data.trim()||!e.offsetParent||e.closest('script,style,.sr,noscript'))continue;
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


def main():
    shots = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url, bad = f"http://127.0.0.1:{server.server_port}/", 0
    with sync_playwright() as p:
        chrome = os.environ.get("CHROME")
        browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else p.chromium.launch(channel="chrome")
        for lang in ("id", "en"):
            page = browser.new_context(reduced_motion="reduce").new_page()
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
