// node build/render.js <html> <shotsDir> <pdfOut>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [html, shots, pdf] = process.argv.slice(2);
  fs.mkdirSync(shots, { recursive: true });
  for (const f of fs.readdirSync(shots)) fs.unlinkSync(path.join(shots, f));
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.5 });
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.goto('file://' + path.resolve(html));
  await pg.evaluate(() => document.fonts.ready);
  await pg.waitForTimeout(500);
  const n = await pg.evaluate(() => expandForPrint());
  await pg.addStyleTag({ content: '#deck{transform:none!important;position:static!important}#stage{position:static!important;display:block!important}#ui,#bar{display:none!important}.slide{position:relative!important}' });
  await pg.waitForTimeout(300);
  const els = await pg.$$('.slide');
  for (let i = 0; i < els.length; i++)
    await els[i].screenshot({ path: path.join(shots, `s${String(i + 1).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 92 });
  await pg.emulateMedia({ media: 'print' });
  await pg.pdf({ path: pdf, width: '1600px', height: '900px', printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 } });
  console.log(JSON.stringify({ pages: n, errs }));
  await br.close();
})();
