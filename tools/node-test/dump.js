const puppeteer=require('puppeteer');
(async()=>{
const b=await puppeteer.launch({executablePath:'/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
for(const p of ['/','/images/','/tools/base64/','/tools/pdf-compress/']){
 const page=await b.newPage();
 await page.setRequestInterception(true);
 page.on('request',r=>{const u=new URL(r.url()); if(['localhost','127.0.0.1','amo.local'].includes(u.hostname)||u.protocol==='data:') r.continue(); else r.abort();});
 await page.goto('http://127.0.0.1'+p,{waitUntil:'networkidle2',timeout:60000});
 await new Promise(r=>setTimeout(r,2000));
 const t=await page.evaluate(()=>document.body.innerText);
 console.log('=== '+p+' len='+t.length+' ===');
 console.log(t.slice(0,1200));
 await page.close();
}
await b.close();
})().catch(e=>{console.error(e.message);process.exit(2)});
