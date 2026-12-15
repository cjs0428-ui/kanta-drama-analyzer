// SVG → PNG (Chromium) 검증용. usage: node render_svg.cjs <svg_dir> <out_dir>
const {chromium}=require('/opt/node22/lib/node_modules/playwright');const fs=require('fs');const path=require('path');
(async()=>{const [d,o]=process.argv.slice(2);fs.mkdirSync(o,{recursive:true});const b=await chromium.launch();
for(const f of fs.readdirSync(d).filter(x=>x.endsWith('.svg'))){const s=fs.readFileSync(path.join(d,f),'utf8');
 const W=+s.match(/width="(\d+)"/)[1],H=+s.match(/height="(\d+)"/)[1];const p=await b.newPage({viewport:{width:W,height:H}});
 await p.setContent(`<html><body style="margin:0">${s}</body></html>`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
 await p.screenshot({path:path.join(o,f.replace('.svg','.png'))});await p.close();}
await b.close();})();
