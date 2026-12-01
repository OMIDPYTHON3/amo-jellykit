const puppeteer = require('puppeteer');

const base = process.env.BASE || 'http://localhost:8080';
const path = process.argv[2] || '/tools/base64/';
const needle = process.argv[3] || 'Base64 output';

(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME || '/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome',
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
  });
  const page = await browser.newPage();
  const failed = [];
  await page.setRequestInterception(true);
  page.on('request', (r) => {
    const u = new URL(r.url());
    if (['localhost', 'amo.local', '127.0.0.1', '127.0.0.2'].includes(u.hostname) || u.protocol === 'data:') {
      r.continue();
    } else {
      failed.push('EXTERNAL ' + r.url());
      r.abort();
    }
  });
  page.on('requestfailed', (r) => failed.push('FAILED ' + r.url() + ' ' + (r.failure()?.errorText || '')));
  page.on('response', (r) => { if (r.status() >= 400) failed.push('HTTP' + r.status() + ' ' + r.url()); });
  page.on('console', (m) => { if (m.type() === 'error') failed.push('CONSOLE ' + m.text().slice(0, 200)); });
  page.on('pageerror', (e) => failed.push('PAGEERROR ' + e.message + '\nSTACK ' + (e.stack || '').slice(0, 1200)));

  const resp = await page.goto(base + path, { waitUntil: 'networkidle2', timeout: 60000 });
  await new Promise((r) => setTimeout(r, 4000));
  const text = await page.evaluate(() => document.body.innerText);
  const title = await page.title();
  console.log('STATUS', resp.status());
  console.log('TITLE', title);
  console.log('TEXT_LENGTH', text.length);
  console.log('NEEDLE', text.includes(needle) ? 'FOUND' : 'MISSING');
  console.log('LOADING', text.includes('Loading tool') ? 'PRESENT' : 'GONE');
  console.log('ISSUES', failed.length);
  for (const f of [...new Set(failed)].slice(0, 25)) console.log('  ', f);
  await browser.close();
  process.exit(text.includes(needle) ? 0 : 1);
})().catch((e) => { console.error('FATAL', e.message); process.exit(2); });
