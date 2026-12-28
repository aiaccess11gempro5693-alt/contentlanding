// node render_all.js — рендер всех shot_*.html в frames/*.png одним запуском браузера
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const only = process.argv.slice(2);
  for (const f of fs.readdirSync(__dirname).filter(f => f.startsWith('shot_') && f.endsWith('.html')).sort()) {
    if (only.length && !only.includes(f.replace('.html',''))) continue;
    await p.goto('file://' + path.join(__dirname, f)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(__dirname, 'frames', f.replace('.html', '.png')) }); }
  await b.close(); })();
