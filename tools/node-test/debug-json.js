const puppeteer=require('puppeteer');
(async()=>{
const b=await puppeteer.launch({executablePath:'/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
const p=await b.newPage();await p.setRequestInterception(true);
p.on('request',r=>{const u=new URL(r.url());if(['127.0.0.1','localhost'].includes(u.hostname)||u.protocol==='data:')r.continue();else r.abort();});
await p.goto('http://127.0.0.1/tools/json-formatter/',{waitUntil:'networkidle2',timeout:60000});
await new Promise(r=>setTimeout(r,1500));
console.log(await p.evaluate(()=>({ta:document.querySelectorAll('textarea').length, inputs:document.querySelectorAll('input').length, pre:document.querySelectorAll('pre').length, ce:document.querySelectorAll('[contenteditable]').length, buttons:[...document.querySelectorAll('button')].map(b=>b.innerText||b.getAttribute('aria-label')).slice(0,20)})));
const ta=await p.$('textarea');
if(ta){await ta.click();await ta.type('hello');await new Promise(r=>setTimeout(r,1000));console.log('after:',(await p.evaluate(()=>document.body.innerText)).slice(300,1200));}
await b.close();
})().catch(e=>console.error(e.message));
