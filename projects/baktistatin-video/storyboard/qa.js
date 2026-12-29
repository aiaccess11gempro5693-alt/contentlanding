// Автопроверка кадров: пересечения текста с другими блоками, переполнение карточек, поля < 80px.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const files = fs.readdirSync(__dirname).filter(f => f.startsWith('v2_') && f.endsWith('.html')).sort(); let total = 0;
  for (const f of files) {
    await p.goto('file://' + path.join(__dirname, f)); await p.evaluate(() => document.fonts.ready);
    const issues = await p.evaluate(() => {
      const out = []; const W = 1920, H = 1080;
      const els = [...document.querySelectorAll('body > .l, body > svg.l')].filter(e => !e.classList.contains('full') && !e.classList.contains('glow') && !e.classList.contains('deco') && !(e.classList && e.classList.contains && e.classList.contains('deco')));
      const R = e => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, r: r.right, b: r.bottom }; };
      const isText = e => (e.innerText || '').trim().length > 0 && e.tagName !== 'IMG';
      const name = e => (e.id || e.className) + ':' + ((e.innerText || e.getAttribute('src') || '').trim().slice(0, 28).replace(/\n/g, ' '));
      const bgLayer = e => e.tagName === 'IMG' && /bg_gradient|glow\.png|bottom_shade|swirl_watermark/.test(e.getAttribute('src') || '');
      const items = els.filter(e => !bgLayer(e));
      // текстовая рамка — по реальному тексту
      const tr = e => { const rg = document.createRange(); rg.selectNodeContents(e); const r = rg.getBoundingClientRect(); return { x: r.left, y: r.top, r: r.right, b: r.bottom }; };
      const inter = (a, c, pad = 4) => !(a.r <= c.x + pad || c.r <= a.x + pad || a.b <= c.y + pad || c.b <= a.y + pad);
      for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
        const A = items[i], Bn = items[j]; if (A.contains(Bn) || Bn.contains(A)) continue;
        if (!isText(A) && !isText(Bn)) continue;
        const a = isText(A) ? tr(A) : R(A), c = isText(Bn) ? tr(Bn) : R(Bn);
        if (!inter(a, c)) continue;
        // для картинок — проверяем реальную непрозрачность в зоне пересечения
        const img = A.tagName === 'IMG' ? A : (Bn.tagName === 'IMG' ? Bn : null), tx = img === A ? c : a;
        if (img) { const ir = img.getBoundingClientRect(); const cv = document.createElement('canvas'); cv.width = Math.max(1, ir.width|0); cv.height = Math.max(1, ir.height|0);
          const g = cv.getContext('2d'); try { g.drawImage(img, 0, 0, cv.width, cv.height); const x0 = Math.max(0, (tx.x - ir.left)|0), y0 = Math.max(0, (tx.y - ir.top)|0), x1 = Math.min(cv.width, (tx.r - ir.left)|0), y1 = Math.min(cv.height, (tx.b - ir.top)|0);
            if (x1 <= x0 || y1 <= y0) continue; const d = g.getImageData(x0, y0, x1 - x0, y1 - y0).data; let hit = 0; for (let k = 3; k < d.length; k += 16) if (d[k] > 60) hit++; if (hit < 6) continue; } catch (e) {} }
        out.push('ПЕРЕСЕЧЕНИЕ  ' + name(A) + '  ×  ' + name(Bn));
      }
      for (const e of items) {
        const r = R(e); if (e.id === 'src' || e.id === 'bad' || e.id === 'info' || e.id === 'note') continue;
        if (e.tagName === 'DIV' && e.classList.contains('win') && (r.x < 0 || r.r > W)) continue;
        const t = isText(e) ? tr(e) : r;
        if (t.x < 80 || t.r > W - 80 || t.y < 40 || t.b > H - 20) out.push('ПОЛЕ  ' + name(e) + ` [${t.x|0},${t.y|0},${t.r|0},${t.b|0}]`);
        if (!e.classList.contains('ring') && e.scrollHeight > e.clientHeight + 4 && e.style.height) out.push('ПЕРЕПОЛНЕНИЕ  ' + name(e));
        for (const c of e.querySelectorAll('.card,div:not(.ring)')) if (!c.classList.contains('ring') && c.style && c.style.height && c.scrollHeight > c.clientHeight + 4) out.push('ПЕРЕПОЛНЕНИЕ  ' + name(c));
      }
      return out; });
    if (issues.length) { console.log('== ' + f); issues.forEach(i => console.log('   ' + i)); total += issues.length; }
  }
  console.log('ИТОГО замечаний: ' + total); await b.close(); })();
