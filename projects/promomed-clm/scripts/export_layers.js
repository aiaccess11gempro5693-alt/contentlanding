// Вырезает слои SVG-слайдов в отдельные прозрачные PNG по сценарию анимации.
// node scripts/export_layers.js <slides dir> <spec.json> <out dir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [dir, specPath, outDir] = process.argv.slice(2).map(p => path.resolve(p));
  const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2048, height: 1536 } });
  const result = {};
  for (const slide of Object.keys(spec)) {
    await p.goto('file://' + path.join(dir, slide + '.svg'));
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    fs.mkdirSync(path.join(outDir, slide), { recursive: true });
    result[slide] = [];
    for (const [k, row] of spec[slide].entries()) {
      const id = row[0];
      const box = await p.evaluate((id) => {
        const svg = document.querySelector('svg');
        const t = document.getElementById(id);
        if (!t) return null;
        svg.querySelectorAll('*').forEach(e => e.style.visibility = 'hidden');
        [t, ...t.querySelectorAll('*')].forEach(e => e.style.visibility = 'visible');
        svg.querySelectorAll('mask *, clipPath *, marker *').forEach(e => e.style.visibility = 'visible');
        const r = t.getBoundingClientRect();
        return { x: r.x, y: r.y, w: r.width, h: r.height };
      }, id);
      if (!box) { console.log('НЕТ СЛОЯ', slide, id); continue; }
      const pad = id === '01_фон' ? 0 : 44;
      const x = Math.max(0, Math.floor(box.x - pad)), y = Math.max(0, Math.floor(box.y - pad));
      const x2 = Math.min(2048, Math.ceil(box.x + box.w + pad)), y2 = Math.min(1536, Math.ceil(box.y + box.h + pad));
      const file = `${String(k).padStart(2, '0')}_${id}.png`;
      await p.screenshot({ path: path.join(outDir, slide, file), omitBackground: true, clip: { x, y, width: x2 - x, height: y2 - y } });
      result[slide].push({ id, file, x, y, w: x2 - x, h: y2 - y, effect: row[1], start: row[2], dur: row[3], pulse: row[4] || null });
    }
    console.log(slide, result[slide].length, 'слоёв');
  }
  fs.writeFileSync(path.join(outDir, 'layers.json'), JSON.stringify(result, null, 1));
  await b.close();
})();
