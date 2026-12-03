// node compose.cjs spec.json  -> renders each job to PNG
// job: {svg, out, W, H, setSvgSize?, bgRect?:[w,h], moves:[{idx:[..], to:[x,y], s, from?:[x,y]}], attrs:[{idx, set:{k:v}}], texts:[{html,x,y,w,size,weight,color,align,lh}]}
const {chromium} = require('playwright');
const fs = require('fs');
const path = require('path');
const FONT = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/bw/fontp/';
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch();
  for (const j of jobs) {
    const p = await b.newPage({viewport: {width: j.W, height: j.H}, deviceScaleFactor: 2});
    const svg = fs.readFileSync(j.svg, 'utf8');
    const css = `@font-face{font-family:P;src:url(file://${FONT}Pretendard-Bold.otf);font-weight:700}
@font-face{font-family:P;src:url(file://${FONT}Pretendard-ExtraBold.otf);font-weight:800}
@font-face{font-family:P;src:url(file://${FONT}Pretendard-SemiBold.otf);font-weight:600}
*{margin:0;padding:0}body{width:${j.W}px;height:${j.H}px;position:relative;overflow:hidden}
.t{position:absolute;font-family:P;white-space:nowrap;word-break:keep-all}`;
    const hp=path.resolve('page_tmp.html');fs.writeFileSync(hp,`<html><head><meta charset="utf-8"><style>${css}</style></head><body>${svg}</body></html>`);await p.goto('file://'+hp);
    await p.evaluate(async (j) => {
      const svg = document.querySelector('svg');
      if (j.setSvgSize) { svg.setAttribute('width', j.W); svg.setAttribute('height', j.H); svg.setAttribute('viewBox', `0 0 ${j.W} ${j.H}`);
        const cp = svg.querySelector('clipPath rect'); if (cp) { cp.setAttribute('width', j.W); cp.setAttribute('height', j.H); } }
      svg.style.position = 'absolute'; svg.style.left = '0'; svg.style.top = '0';
      const g = svg.querySelector('g[clip-path]') || svg;
      const kids = [...g.children];
      for (const a of (j.attrs || [])) for (const [k, v] of Object.entries(a.set)) kids[a.idx].setAttribute(k, v);
      for (const m of (j.moves || [])) {
        const els = m.idx.map(i => kids[i]);
        let x0 = 1e9, y0 = 1e9;
        if (m.from) { [x0, y0] = m.from; } else for (const e of els) { const bb = e.getBBox(); x0 = Math.min(x0, bb.x); y0 = Math.min(y0, bb.y); }
        const s = m.s || 1, tx = m.to[0] - s * x0, ty = m.to[1] - s * y0;
        const wrap = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        wrap.setAttribute('transform', `translate(${tx},${ty}) scale(${s})`);
        els[0].parentNode.insertBefore(wrap, els[0]);
        for (const e of els) wrap.appendChild(e);
      }
      for (const t of (j.texts || [])) {
        const d = document.createElement('div'); d.className = 't'; d.innerHTML = t.html;
        Object.assign(d.style, {left: t.x + 'px', top: t.y + 'px', fontSize: t.size + 'px', fontWeight: t.weight || 800, color: t.color || '#fff',
          lineHeight: t.lh || 1.25, letterSpacing: (t.ls ?? -1) + 'px', textAlign: t.align || 'left'});
        if (t.align === 'center') { d.style.left = '0'; d.style.width = j.W + 'px'; }
        if (t.align === 'right') { d.style.whiteSpace = 'nowrap'; }
        if (t.w) d.style.width = t.w + 'px';
        document.body.appendChild(d);
      }
      await document.fonts.ready;
    }, j);
    await p.waitForTimeout(400);
    await p.screenshot({path: j.out + '@2x.png'});
    await p.close();
    console.log('ok', j.out);
  }
  await b.close();
})();
