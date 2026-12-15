const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const FONT='/root/.fonts/';
const jobs=JSON.parse(fs.readFileSync('spec_new.json'));const lay=JSON.parse(fs.readFileSync('layers.json'));
const fontsB64=JSON.parse(fs.readFileSync('fonts_b64.json'));
(async()=>{const b=await chromium.launch();
for(let k=0;k<4;k++){const j=jobs[k];let L=lay[k];if(L.same!=null)L={...lay[L.same],name:L.name,hide:L.hide};
 const p=await b.newPage({viewport:{width:j.W,height:j.H}});
 const css=`@font-face{font-family:P;src:url(file://${FONT}Pretendard-Bold.otf);font-weight:700}
@font-face{font-family:P;src:url(file://${FONT}Pretendard-ExtraBold.otf);font-weight:800}
@font-face{font-family:P;src:url(file://${FONT}Pretendard-SemiBold.otf);font-weight:600}
*{margin:0;padding:0}body{width:${j.W}px;height:${j.H}px;position:relative;overflow:hidden}
.t{position:absolute;font-family:P;white-space:nowrap;word-break:keep-all}`;
 const hp=path.resolve('page_exp.html');fs.writeFileSync(hp,`<html><head><meta charset="utf-8"><style>${css}</style></head><body>${fs.readFileSync(j.svg,'utf8')}</body></html>`);await p.goto('file://'+hp);
 const out=await p.evaluate(async([j,L,F])=>{
  const NS='http://www.w3.org/2000/svg';const svg=document.querySelector('svg');
  const g=svg.querySelector('g[clip-path]');const kids=[...g.children];
  for(const a of (j.attrs||[]))for(const [k,v] of Object.entries(a.set))kids[a.idx].setAttribute(k,v);
  // text divs (same as compose)
  const divs=[];
  for(const t of j.texts){const d=document.createElement('div');d.className='t';d.innerHTML=t.html;
   Object.assign(d.style,{left:t.x+'px',top:t.y+'px',fontSize:t.size+'px',fontWeight:t.weight||800,color:t.color||'#fff',lineHeight:t.lh||1.25,letterSpacing:(t.ls??-1)+'px',textAlign:t.align||'left'});
   if(t.align==='center'){d.style.left='0';d.style.width=j.W+'px';} if(t.align==='right')d.style.whiteSpace='nowrap'; if(t.w)d.style.width=t.w+'px';
   document.body.appendChild(d);divs.push([d,t]);}
  await document.fonts.ready;
  // layers
  kids[L.hide].remove();
  for(const [name,idx] of L.L){const w=document.createElementNS(NS,'g');w.setAttribute('id',name);idx[0]===undefined;
   kids[idx[0]].parentNode.insertBefore(w,kids[idx[0]]);for(const i of idx)w.appendChild(kids[i]);}
  // reorder layer groups to original stacking: groups were inserted at first-member position; members keep order -> fine as long as ranges don't interleave
  const cv=document.createElement('canvas').getContext('2d');
  const tg=document.createElementNS(NS,'g');tg.setAttribute('id','text_layers');g.appendChild(tg);
  divs.forEach(([d,t],di)=>{const grp=document.createElementNS(NS,'g');grp.setAttribute('id',L.T[di]);tg.appendChild(grp);
   const runs=[];const walker=document.createTreeWalker(d,NodeFilter.SHOW_TEXT);let n;
   while(n=walker.nextNode()){const cs=getComputedStyle(n.parentElement);
    cv.font=`${cs.fontWeight} ${cs.fontSize} P`;const m=cv.measureText('가');const asc=m.fontBoundingBoxAscent;
    for(let i=0;i<n.data.length;i++){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const rc=r.getClientRects()[0];if(!rc)continue;
     runs.push({ch:n.data[i],x:rc.left,base:rc.top+asc,top:Math.round(rc.top),fill:cs.color,fw:cs.fontWeight,fs:parseFloat(cs.fontSize),ls:cs.letterSpacing});}}
   // group into lines -> tspans by style
   const lines={};for(const c of runs)(lines[c.top]??=[]).push(c);
   for(const key of Object.keys(lines).sort((a,b)=>a-b)){const cs=lines[key];const te=document.createElementNS(NS,'text');
    te.setAttribute('font-family',"Pretendard, 'Pretendard Variable', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif");
    te.setAttribute('font-size',cs[0].fs);te.setAttribute('letter-spacing',parseFloat(cs[0].ls));te.setAttribute('xml:space','preserve');
    let cur=null;
    for(const c of cs){ if(!cur||cur.fill!==c.fill||cur.fw!==c.fw){cur={fill:c.fill,fw:c.fw,el:document.createElementNS(NS,'tspan')};
      cur.el.setAttribute('x',c.x.toFixed(2));cur.el.setAttribute('y',Math.round(c.base).toFixed(2));cur.el.setAttribute('fill',c.fill);cur.el.setAttribute('font-weight',c.fw);te.appendChild(cur.el);}
     cur.el.textContent+=c.ch;}
    // trim trailing spaces
    grp.appendChild(te);}
   d.remove();});
  const st=document.createElementNS(NS,'style');
  st.textContent=F.map(f=>`@font-face{font-family:'Pretendard';font-weight:${f.w};src:url(data:font/woff2;base64,${f.b64}) format('woff2')}`).join('');
  svg.insertBefore(st,svg.firstChild);
  svg.removeAttribute('style');
  return new XMLSerializer().serializeToString(svg);
 },[j,L,fontsB64]);
 fs.writeFileSync('svgout/'+L.name+'.svg',out);console.log('wrote',L.name,out.length);await p.close();}
await b.close();})();
