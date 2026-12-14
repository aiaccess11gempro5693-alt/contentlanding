// Рендер SVG-слайдов в PNG через Chromium. node scripts/render_svg.js <папка slides> [scale]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]); const scale = Number(process.argv[3] || 1);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2048, height: 1536 }, deviceScaleFactor: scale });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort()) {
    await p.goto('file://' + path.join(dir, f)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
    await p.screenshot({ path: path.join(dir, f.replace('.svg', '.png')) }); console.log('png', f);
  }
  await b.close();
})();
