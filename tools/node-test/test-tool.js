const { JSDOM, VirtualConsole } = require('jsdom');

const url = process.argv[2] || 'http://localhost:8080/tools/base64/';
const needle = process.argv[3] || 'Base64 output';

const vc = new VirtualConsole();
vc.on('jsdomError', () => {});
vc.on('error', () => {});

(async () => {
  const dom = await JSDOM.fromURL(url, {
    resources: 'usable',
    runScripts: 'dangerously',
    pretendToBeVisual: true,
    virtualConsole: vc,
  });
  await new Promise((r) => setTimeout(r, 10000));
  const html = dom.serialize();
  console.log('DOM bytes:', html.length);
  console.log('Loading tool present:', html.includes('Loading tool'));
  console.log('Needle present:', html.includes(needle));
  console.log('Title:', dom.window.document.title);
  dom.window.close();
  process.exit(html.includes(needle) ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
