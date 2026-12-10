// HTML 소재 -> SVG (배경/이미지 래스터 레이어 + 편집 가능한 텍스트 레이어)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [src, out, mode, outW] = process.argv.slice(2); const K = (+outW || 1600) / 800; // mode: sq | long
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 800, height: 800 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(src)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
  const W = 800, H = mode === 'sq' ? 800 : await p.evaluate(() => document.documentElement.scrollHeight);
  if (mode !== 'sq') await p.setViewportSize({ width: 800, height: H });
  await p.waitForTimeout(300);
  const texts = await p.evaluate(() => {
    const cv = document.createElement('canvas').getContext('2d'); const res = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      if (!n.textContent.trim()) continue;
      const el = n.parentElement, cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      let op = 1; for (let e = el; e; e = e.parentElement) op *= +getComputedStyle(e).opacity;
      const fs = parseFloat(cs.fontSize), fw = cs.fontWeight;
      const fam = cs.fontFamily.includes('Arial Black') ? 'Arial Black' : 'Pretendard';
      cv.font = `${fw} ${fs}px ${cs.fontFamily}`; const m = cv.measureText('가Mg');
      const asc = m.fontBoundingBoxAscent, desc = m.fontBoundingBoxDescent;
      const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing);
      const t = n.textContent; let line = null; const r = document.createRange();
      const flush = () => { if (line && line.s.trim()) res.push(line); line = null; };
      for (let i = 0; i < t.length; i++) {
        r.setStart(n, i); r.setEnd(n, i + 1); const rs = r.getClientRects(); if (!rs.length) continue;
        const q = rs[0]; if (q.width === 0 && /\s/.test(t[i])) continue;
        const base = q.top + (q.height - (asc + desc)) / 2 + asc;
        if (line && Math.abs(line.base - base) < 2) { line.s += t[i]; }
        else { flush(); if (/\s/.test(t[i])) continue; line = { s: t[i], x: q.left, base, fs, fw, fam, ls, fill: cs.color, op }; }
      }
      flush();
    }
    return res.map(o => ({ ...o, s: o.s.replace(/\s+/g, ' ').trimEnd(), x: o.x + (o.s.length - o.s.trimStart().length ? 0 : 0) }));
  });
  // 텍스트 숨긴 배경 레이어
  await p.addStyleTag({ content: '*{-webkit-text-fill-color:transparent!important;text-shadow:none!important}*::before,*::after{-webkit-text-fill-color:initial!important}' });
  await p.waitForTimeout(300);
  const buf = await p.screenshot({ fullPage: mode !== 'sq', type: mode === 'sq' ? 'png' : 'jpeg', quality: mode === 'sq' ? undefined : 93 });
  await b.close();
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const mime = mode === 'sq' ? 'image/png' : 'image/jpeg';
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${Math.round(W * K)}" height="${Math.round(H * K)}" viewBox="0 0 ${W * K} ${H * K}">\n`;
  svg += `<g id="배경_이미지"><image x="0" y="0" width="${W * K}" height="${H * K}" xlink:href="data:${mime};base64,${buf.toString('base64')}"/></g>\n<g id="텍스트">\n`;
  for (const o of texts) {
    const s = o.s.trimStart(); if (!s) continue;
    const fam = o.fam === 'Arial Black' ? "'Arial Black', Pretendard, sans-serif" : "Pretendard, 'Pretendard Variable', sans-serif";
    svg += `<text x="${(o.x * K).toFixed(1)}" y="${(o.base * K).toFixed(1)}" font-family="${fam}" font-size="${(o.fs * K).toFixed(1)}" font-weight="${o.fw}" fill="${o.fill}"${o.ls ? ` letter-spacing="${(o.ls * K).toFixed(2)}"` : ''}${o.op < 0.999 ? ` opacity="${o.op.toFixed(2)}"` : ''} xml:space="preserve">${esc(s)}</text>\n`;
  }
  svg += '</g>\n</svg>\n';
  fs.writeFileSync(out, svg); console.log(out, texts.length, 'text lines', (svg.length / 1e6).toFixed(1) + 'MB');
})();
