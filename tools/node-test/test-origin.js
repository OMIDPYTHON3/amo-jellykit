const puppeteer = require('puppeteer');
(async()=>{
 const b=await puppeteer.launch({executablePath:'/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--proxy-server=socks5://127.0.0.1:2080']});
 const p=await b.newPage();
 const issues=[];
 p.on('pageerror',e=>issues.push('PAGEERROR '+e.message.slice(0,150)));
 await p.goto('https://jellykit.site/tools/base64/',{waitUntil:'networkidle2',timeout:90000});
 await new Promise(r=>setTimeout(r,3000));
 const t=await p.evaluate(()=>document.body.innerText);
 console.log('TITLE',await p.title());
 console.log('NEEDLE',t.includes('Base64 output'));console.log('TEXTLEN',t.length);console.log(t.slice(800,2065));
 console.log('ERROR PAGE',t.includes('couldn'));
 console.log('ISSUES',issues.slice(0,5));
 await b.close();
 process.exit(t.includes('Base64 output')?0:1);
})().catch(e=>{console.error('FATAL',e.message);process.exit(2)});
