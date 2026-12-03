const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1800,height:1300},deviceScaleFactor:1.5});
await p.goto('file://'+process.cwd()+'/expo.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const id of ['r1','r2']) await (await p.$('#'+id)).screenshot({path:id+'.png'});await b.close();})();
