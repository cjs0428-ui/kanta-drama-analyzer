// HTML 소재 -> 레이어 분리 SVG
//  배경(벡터 그라데이션) / 이미지(개별 레이어, 마스크 반영 PNG) / 도형(개별 벡터 rect) / 아이콘(벡터) / 텍스트(편집 가능)
// usage: node html2svg_layers.js src.html out.svg [outW=1080]
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [src, out, outW] = process.argv.slice(2); const K = (+outW || 1080) / 800; const W = 800, H = 800;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(src)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);

  const data = await p.evaluate(() => {
    const cv = document.createElement('canvas').getContext('2d');
    const zOf = el => { for (let e = el; e && e !== document.body; e = e.parentElement) { const z = getComputedStyle(e).zIndex; if (z !== 'auto') return +z; } return 0; };
    const opOf = el => { let o = 1; for (let e = el; e; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
    const label = el => (el.className && typeof el.className === 'string' ? el.className.split(' ')[0] : el.tagName.toLowerCase());
    const shapes = [], imgs = [], icons = [], texts = [];
    let order = 0;
    const all = [document.body, ...document.body.querySelectorAll('*')];
    for (const el of all) {
      order++;
      const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const r = el.getBoundingClientRect(); if (r.width < 0.5 || r.height < 0.5) continue;
      const z = zOf(el), op = opOf(el);
      if (el.tagName === 'IMG') { el.dataset.lid = 'img' + order; imgs.push({ id: el.dataset.lid, name: (el.getAttribute('src') || '').replace(/\.[a-z]+$/, ''), z, order }); continue; }
      if (el.tagName.toLowerCase() === 'svg') { const c = el.cloneNode(true); c.setAttribute('x', r.left); c.setAttribute('y', r.top); c.setAttribute('width', r.width); c.setAttribute('height', r.height); icons.push({ name: label(el.parentElement), html: c.outerHTML, z, order }); continue; }
      if (el.closest('svg')) continue;
      const bg = cs.backgroundColor, bi = cs.backgroundImage;
      const hasBg = bg && !/rgba\(0, 0, 0, 0\)|transparent/.test(bg);
      const hasGrad = bi && bi.startsWith('linear-gradient');
      const bw = ['Top', 'Right', 'Bottom', 'Left'].map(s => parseFloat(cs['border' + s + 'Width']) || 0);
      const bc = ['Top', 'Right', 'Bottom', 'Left'].map(s => cs['border' + s + 'Color']);
      if (hasBg || hasGrad || bw.some(v => v > 0)) {
        const isBody = el === document.body;
        shapes.push({
          name: isBody ? '배경' : label(el), body: isBody,
          x: isBody ? 0 : r.left, y: isBody ? 0 : r.top, w: isBody ? 800 : r.width, h: isBody ? 800 : r.height,
          rx: Math.min(parseFloat(cs.borderTopLeftRadius) || 0, r.width / 2, r.height / 2),
          fill: hasBg ? bg : null, grad: hasGrad ? bi : null, bw, bc, shadow: cs.boxShadow !== 'none' ? cs.boxShadow : null, op, z, order
        });
      }
    }
    // text lines
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = walker.nextNode())) {
      if (!n.textContent.trim()) continue;
      const el = n.parentElement, cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none') continue;
      const fsz = parseFloat(cs.fontSize), fw = cs.fontWeight;
      const fam = cs.fontFamily.includes('Arial Black') ? 'Arial Black' : 'Pretendard';
      cv.font = `${fw} ${fsz}px ${cs.fontFamily}`; const m = cv.measureText('가Mg');
      const asc = m.fontBoundingBoxAscent, desc = m.fontBoundingBoxDescent;
      const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing);
      const t = n.textContent; let line = null; const rg = document.createRange();
      const flush = () => { if (line && line.s.trim()) texts.push(line); line = null; };
      for (let i = 0; i < t.length; i++) {
        rg.setStart(n, i); rg.setEnd(n, i + 1); const rs = rg.getClientRects(); if (!rs.length) continue;
        const q = rs[0]; if (q.width === 0 && /\s/.test(t[i])) continue;
        const base = q.top + (q.height - (asc + desc)) / 2 + asc;
        if (line && Math.abs(line.base - base) < 2) line.s += t[i];
        else { flush(); if (/\s/.test(t[i])) continue; line = { s: t[i], x: q.left, base, fs: fsz, fw, fam, ls, fill: cs.color, op: opOf(el), sw: parseFloat(cs.webkitTextStrokeWidth) || 0, sc: cs.webkitTextStrokeColor }; }
      }
      flush();
    }
    return { shapes, imgs, icons, texts: texts.map(o => ({ ...o, s: o.s.replace(/\s+/g, ' ').trim() })) };
  });

  // 이미지: 해당 img만 보이게 하고 투명 배경으로 캡처 (마스크·크롭 그대로 반영)
  for (const im of data.imgs) {
    const box = await p.evaluate(id => {
      const st = document.getElementById('__iso') || Object.assign(document.head.appendChild(document.createElement('style')), { id: '__iso' });
      st.textContent = `html,body{background:transparent!important}body *{visibility:hidden!important;box-shadow:none!important}img[data-lid="${id}"]{visibility:visible!important}`;
      const r = document.querySelector(`img[data-lid="${id}"]`).getBoundingClientRect();
      const x = Math.max(0, r.left), y = Math.max(0, r.top), x2 = Math.min(800, r.right), y2 = Math.min(800, r.bottom);
      return { x, y, w: x2 - x, h: y2 - y };
    }, im.id);
    await p.waitForTimeout(150);
    im.box = box; im.buf = await p.screenshot({ clip: { x: box.x, y: box.y, width: box.w, height: box.h }, omitBackground: true, type: 'png' });
  }
  await b.close();

  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const f = v => (v * K).toFixed(2);
  let defs = '', gid = 0;
  const gradDef = (g, x, y, w, h) => {
    const m = g.match(/^linear-gradient\((.*)\)$/s); if (!m) return null;
    const parts = m[1].split(/,(?![^(]*\))/).map(s => s.trim());
    let ang = 180; if (/deg$/.test(parts[0])) ang = parseFloat(parts.shift()); else if (/^to /.test(parts[0])) { const d = parts.shift(); ang = { 'to top': 0, 'to right': 90, 'to bottom': 180, 'to left': 270 }[d] ?? 180; }
    const a = ang * Math.PI / 180, L = Math.abs(w * Math.sin(a)) + Math.abs(h * Math.cos(a));
    const cx = x + w / 2, cy = y + h / 2, dx = Math.sin(a) * L / 2, dy = -Math.cos(a) * L / 2;
    const stops = parts.map((s, i) => { const mm = s.match(/^(rgba?\([^)]*\)|#[0-9a-f]+|\w+)\s*([\d.]+%)?/i); return { c: mm[1], o: mm[2] || (i / (parts.length - 1) * 100) + '%' }; });
    const id = 'g' + (++gid);
    defs += `<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${f(cx - dx)}" y1="${f(cy - dy)}" x2="${f(cx + dx)}" y2="${f(cy + dy)}">${stops.map(s => `<stop offset="${s.o}" stop-color="${s.c}"/>`).join('')}</linearGradient>`;
    return `url(#${id})`;
  };
  const shadowDef = sh => {
    const m = sh.match(/(rgba?\([^)]*\))\s+(-?[\d.]+)px\s+(-?[\d.]+)px\s+([\d.]+)px/); if (!m) return '';
    const id = 's' + (++gid);
    defs += `<filter id="${id}" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="${f(+m[2])}" dy="${f(+m[3])}" stdDeviation="${f(+m[4] / 2)}" flood-color="${m[1]}"/></filter>`;
    return ` filter="url(#${id})"`;
  };
  const byZ = (a, b2) => a.z - b2.z || a.order - b2.order;
  const cnt = {}; const nm = s => { cnt[s] = (cnt[s] || 0) + 1; return cnt[s] > 1 ? `${s}_${cnt[s]}` : s; };

  let bgOut = '', shOut = '';
  for (const s of data.shapes.sort(byZ)) {
    const id = nm(s.body ? '배경' : '도형_' + s.name);
    const fill = s.grad ? gradDef(s.grad, s.x, s.y, s.w, s.h) : (s.fill || 'none');
    const op = s.op < 0.999 ? ` opacity="${s.op.toFixed(2)}"` : '';
    const eq = s.bw.every(v => v === s.bw[0]) && s.bc.every(c => c === s.bc[0]);
    let el = '';
    if (fill !== 'none' || (eq && s.bw[0] > 0)) {
      const st = eq && s.bw[0] > 0 ? ` stroke="${s.bc[0]}" stroke-width="${f(s.bw[0])}"` : '';
      const ins = eq && s.bw[0] > 0 ? s.bw[0] / 2 : 0;
      el += `<rect id="${id}" x="${f(s.x + ins)}" y="${f(s.y + ins)}" width="${f(s.w - 2 * ins)}" height="${f(s.h - 2 * ins)}"${s.rx ? ` rx="${f(Math.max(0, s.rx - ins))}"` : ''} fill="${fill}"${st}${op}${s.shadow ? shadowDef(s.shadow) : ''}/>\n`;
    }
    if (!eq) { // 개별 테두리 (예: 상단 라인)
      const [t, r, bt, l] = s.bw;
      if (t) el += `<rect id="${id}_선_상단" x="${f(s.x)}" y="${f(s.y)}" width="${f(s.w)}" height="${f(t)}" fill="${s.bc[0]}"/>\n`;
      if (bt) el += `<rect id="${id}_선_하단" x="${f(s.x)}" y="${f(s.y + s.h - bt)}" width="${f(s.w)}" height="${f(bt)}" fill="${s.bc[2]}"/>\n`;
      if (l) el += `<rect id="${id}_선_좌" x="${f(s.x)}" y="${f(s.y)}" width="${f(l)}" height="${f(s.h)}" fill="${s.bc[3]}"/>\n`;
      if (r) el += `<rect id="${id}_선_우" x="${f(s.x + s.w - r)}" y="${f(s.y)}" width="${f(r)}" height="${f(s.h)}" fill="${s.bc[1]}"/>\n`;
    }
    if (s.body) bgOut += el; else shOut += el;
  }
  let imOut = '';
  for (const im of data.imgs.sort(byZ)) {
    imOut += `<image id="${nm('이미지_' + im.name)}" x="${f(im.box.x)}" y="${f(im.box.y)}" width="${f(im.box.w)}" height="${f(im.box.h)}" preserveAspectRatio="none" xlink:href="data:image/png;base64,${im.buf.toString('base64')}"/>\n`;
  }
  let icOut = '';
  for (const ic of data.icons.sort(byZ)) {
    icOut += `<g id="${nm('아이콘_' + ic.name)}" transform="scale(${K})">${ic.html.replace(/^<svg/, '<svg overflow="visible"')}</g>\n`;
  }
  let txOut = '', ti = 0;
  for (const o of data.texts) {
    if (!o.s) continue;
    const fam = o.fam === 'Arial Black' ? "'Arial Black', Pretendard, sans-serif" : "Pretendard, 'Pretendard Variable', sans-serif";
    txOut += `<text id="텍스트_${String(++ti).padStart(2, '0')}" x="${f(o.x)}" y="${f(o.base)}" font-family="${fam}" font-size="${f(o.fs)}" font-weight="${o.fw}" fill="${o.fill}"${o.ls ? ` letter-spacing="${f(o.ls)}"` : ''}${o.op < 0.999 ? ` opacity="${o.op.toFixed(2)}"` : ''}${o.sw ? ` stroke="${o.sc}" stroke-width="${f(o.sw)}" stroke-linejoin="round" paint-order="stroke"` : ''} xml:space="preserve">${esc(o.s)}</text>\n`;
  }
  const S = Math.round(800 * K);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${S}" height="${S}" viewBox="0 0 ${S} ${S}">\n<defs>${defs}</defs>\n<g id="01_배경">\n${bgOut}</g>\n<g id="02_이미지">\n${imOut}</g>\n<g id="03_도형">\n${shOut}</g>\n<g id="04_아이콘">\n${icOut}</g>\n<g id="05_텍스트">\n${txOut}</g>\n</svg>\n`;
  fs.writeFileSync(out, svg);
  console.log(path.basename(out), `도형 ${data.shapes.length} / 이미지 ${data.imgs.length} / 아이콘 ${data.icons.length} / 텍스트 ${ti}`, (svg.length / 1e6).toFixed(1) + 'MB');
})();
