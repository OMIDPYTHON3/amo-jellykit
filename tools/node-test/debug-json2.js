const puppeteer=require('puppeteer');
(async()=>{
const b=await puppeteer.launch({executablePath:'/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
const p=await b.newPage();await p.setRequestInterception(true);
p.on('request',r=>{const u=new URL(r.url());if(['127.0.0.1','localhost'].includes(u.hostname)||u.protocol==='data:')r.continue();else r.abort();});
await p.goto('http://127.0.0.1/tools/json-formatter/',{waitUntil:'networkidle2',timeout:60000});
await new Promise(r=>setTimeout(r,1500));
const tas=await p.$$('textarea');console.log('textareas',tas.length);
if(tas[0]){await tas[0].click();await tas[0].type('{"a":1}');}
await new Promise(r=>setTimeout(r,1000));
console.log('values',await p.evaluate(()=>[...document.querySelectorAll('textarea')].map(x=>x.value)));
const bs=await p.$$('button');for(const b2 of bs){const s=await p.evaluate(e=>e.innerText.trim(),b2);if(s==='Beautify'){await b2.click();break;}}await new Promise(r=>setTimeout(r,800));const bt=await p.evaluate(()=>document.body.innerText);console.log('has formatted:',bt.includes('"a": 1')||bt.includes('"a":1'));console.log('body mid:',bt.slice(900,1500));console.log('buttons',await p.evaluate(()=>[...document.querySelectorAll('button')].map(x=>x.innerText.trim()).filter(Boolean).slice(0,15)));
await b.close();
})().catch(e=>console.error(e.message));
