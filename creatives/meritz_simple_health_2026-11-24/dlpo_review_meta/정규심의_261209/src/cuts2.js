const { chromium } = require('playwright'); const path = require('path'); const fs=require('fs');
(async () => {
  const b = await chromium.launch(); const out=JSON.parse(fs.readFileSync(process.argv[2]));
  for (const [k,f] of [['A','A_long.html'],['B','B_long.html']]) {
    const p = await b.newPage({ viewport: { width: 800, height: 1000 } });
    await p.goto('file://' + path.resolve(f)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
    const r = await p.evaluate(() => {
      const secs=[...document.querySelectorAll('body > *')].map(e=>Math.round(e.getBoundingClientRect().top));
      const kids=[];
      for (const s of document.querySelectorAll('body > *')) { const c=[...s.children]; for(let i=1;i<c.length;i++){const a=c[i-1].getBoundingClientRect(),bb=c[i].getBoundingClientRect(); if(bb.top>=a.bottom && !c[i-1].classList.contains('eyebrow') && c[i-1].tagName!=='H2') kids.push(Math.round((a.bottom+bb.top)/2));} }
      return {secs,kids,H:document.documentElement.scrollHeight};
    });
    const cand=[...new Set([...r.kids,...r.secs.filter(x=>x>84)])].sort((a,b)=>a-b);
    const near=t=>cand.reduce((x,y)=>Math.abs(y-t)<Math.abs(x-t)?y:x);
    const c1=near(r.H/3), c2=near(2*r.H/3);
    out[k]={...out[k],secs:r.secs,kids:r.kids,H:r.H,thirds:[[0,c1],[c1,c2],[c2,r.H]]};
    console.log(k,r.H,out[k].thirds);
  }
  fs.writeFileSync(process.argv[2],JSON.stringify(out)); await b.close();
})();
