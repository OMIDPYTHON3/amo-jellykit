const puppeteer = require('puppeteer');
const { execFileSync } = require('child_process');

const base = process.env.BASE || 'http://localhost:8080';
const chrome = process.env.CHROME || '/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome';
const cases = [
  ['/', 'EVERYTHING'],
  ['/images/', 'IMAGE TOOLS'],
  ['/tools/base64/', 'Type or paste text'],
  ['/tools/json-formatter/', 'Beautify'],
  ['/tools/case-converter/', 'UPPER'],
  ['/tools/image-compress/', 'Drop an image to compress'],
  ['/tools/pdf-compress/', 'DROP A PDF TO COMPRESS'],
];

(async () => {
  const browser = await puppeteer.launch({
    executablePath: chrome,
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
  });
  let failures = 0;
  for (const [path, needle] of cases) {
    const page = await browser.newPage();
    const issues = [];
    await page.setRequestInterception(true);
    page.on('request', (r) => {
      const u = new URL(r.url());
      if (['localhost', 'amo.local', '127.0.0.1', '127.0.0.2'].includes(u.hostname) || u.protocol === 'data:') r.continue();
      else { issues.push('EXTERNAL ' + r.url()); r.abort(); }
    });
    page.on('requestfailed', (r) => issues.push('FAILED ' + r.url()));
    page.on('pageerror', (e) => issues.push('PAGEERROR ' + e.message.slice(0, 120)));
    let status = 0;
    try {
      const resp = await page.goto(base + path, { waitUntil: 'networkidle2', timeout: 60000 });
      status = resp.status();
      await new Promise((r) => setTimeout(r, 2500));
      const text = await page.evaluate(() => document.body.innerText);
      const ok = text.includes(needle) && !text.includes('This page couldn’t load');
      console.log(`${ok ? 'PASS' : 'FAIL'} ${path} status=${status} needle=${needle} loading=${text.includes('Loading tool')} chars=${text.length}`);
      if (!ok) {
        failures++;
        for (const i of [...new Set(issues)].slice(0, 8)) console.log('   ', i);
      }
    } catch (e) {
      failures++;
      console.log(`FAIL ${path} exception=${e.message.slice(0, 120)}`);
    }
    await page.close();
  }
  await browser.close();
  console.log(failures === 0 ? 'ALL PASS' : `FAILURES=${failures}`);
  process.exit(failures ? 1 : 0);
})().catch((e) => { console.error('FATAL', e.message); process.exit(2); });
