const puppeteer = require('puppeteer');

const CHROME = '/root/opencode/pro3/tools/browser/chrome-linux-arm64/chrome';
const BASE = 'http://127.0.0.1';

(async () => {
  const browser = await puppeteer.launch({
    executablePath: CHROME, headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });
  let fails = 0;

  async function newPage() {
    const page = await browser.newPage();
    await page.setRequestInterception(true);
    page.on('request', (r) => {
      const u = new URL(r.url());
      if (['localhost', '127.0.0.1', 'amo.local'].includes(u.hostname) || u.protocol === 'data:') r.continue();
      else r.abort();
    });
    return page;
  }

  // 1. Base64: type text, expect encoded output.
  {
    const page = await newPage();
    await page.goto(BASE + '/tools/base64/', { waitUntil: 'networkidle2', timeout: 60000 });
    await new Promise((r) => setTimeout(r, 1500));
    const areas = await page.$$('textarea');
    let ok = false;
    for (const a of areas) {
      await a.click();
      await a.type('hello');
      await new Promise((r) => setTimeout(r, 800));
      const vals = await page.evaluate(() => [...document.querySelectorAll('textarea')].map(x => x.value));
      if (vals.some(v => v.includes('aGVsbG8='))) { ok = true; break; }
    }
    console.log(ok ? 'PASS base64 encodes "hello" -> aGVsbG8=' : 'FAIL base64 encoding');
    if (!ok) fails++;
    await page.close();
  }

  // 2. JSON formatter: paste JSON, expect formatted output.
  {
    const page = await newPage();
    await page.goto(BASE + '/tools/json-formatter/', { waitUntil: 'networkidle2', timeout: 60000 });
    await new Promise((r) => setTimeout(r, 1500));
    const areas = await page.$$('textarea');
    let ok = false;
    if (areas[0]) {
      await areas[0].click();
      await areas[0].type('{"a":1}');
      await new Promise((r) => setTimeout(r, 600));
      const buttons = await page.$$('button');
      for (const b of buttons) {
        const label = await page.evaluate((e) => e.innerText.trim(), b);
        if (label === 'Beautify') { await b.click(); break; }
      }
      await new Promise((r) => setTimeout(r, 800));
      const body = await page.evaluate(() => document.body.innerText);
      ok = body.includes('"a": 1') || body.includes('"a":1');
    }
    console.log(ok ? 'PASS json-formatter formats input' : 'FAIL json-formatter formatting');
    if (!ok) fails++;
    await page.close();
  }

  await browser.close();
  console.log(fails ? `FAILURES=${fails}` : 'FUNCTIONAL ALL PASS');
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error('FATAL', e.message); process.exit(2); });
