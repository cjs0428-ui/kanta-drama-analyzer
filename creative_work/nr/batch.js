const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h}});await p.goto('file://'+j.i);await p.waitForTimeout(300);await p.screenshot({path:j.o,omitBackground:!!j.t});await p.close();}
await b.close();})();
