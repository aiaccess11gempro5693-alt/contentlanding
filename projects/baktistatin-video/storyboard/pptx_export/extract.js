// node extract.js <out_dir> <page.html>...  — разбирает HTML-кадр на слои:
// картинки/плашки -> PNG с прозрачностью (по одному на элемент), текст -> JSON (строки, стили, координаты)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const out = process.argv[2]; const pages = process.argv.slice(3); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const f of pages) {
    const key = (process.env.PREFIX || '') + path.basename(f, '.html');
    await p.goto('file://' + path.resolve(f)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
    const info = await p.evaluate(() => {
      const els = [...document.body.children].filter(e => { const cs = getComputedStyle(e); return cs.display !== 'none' && cs.visibility !== 'hidden' && e.tagName !== 'STYLE' && e.tagName !== 'SCRIPT'; });
      const opac = el => { let o = 1; while (el && el !== document.body) { o *= parseFloat(getComputedStyle(el).opacity); el = el.parentElement; } return o; };
      const isInline = el => { const d = getComputedStyle(el).display; return d === 'inline'; };
      const res = [];
      els.forEach((e, i) => {
        e.dataset.li = i;
        const r = e.getBoundingClientRect();
        // кадр внутри страницы документа: большая картинка frames2/v2_*.png
        const frames = [...e.querySelectorAll('img'), ...(e.tagName === 'IMG' ? [e] : [])].filter(im => /frames2\/v2_/.test(im.getAttribute('src') || '') && im.getBoundingClientRect().width > 600)
          .map(im => { const q = im.getBoundingClientRect(); im.dataset.frame = 1; return { src: im.getAttribute('src'), x: q.left, y: q.top, w: q.width, h: q.height }; });
        const srcs = [...e.querySelectorAll('img'), ...(e.tagName === 'IMG' ? [e] : [])].map(im => (im.getAttribute('src') || '').split('/').pop().replace('.png', ''));
        // текст: блоки -> строки -> куски с одинаковым стилем
        const blocks = new Map(); const endSp = new Map();
        const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
        let n;
        while ((n = tw.nextNode())) {
          if (!n.textContent.trim()) continue;
          let blk = n.parentElement; while (isInline(blk) && blk !== e) blk = blk.parentElement;
          if (!blocks.has(blk)) blocks.set(blk, []);
          const par = n.parentElement, cs = getComputedStyle(par);
          let t = n.textContent; const tt = cs.textTransform; if (tt === 'uppercase') t = t.toUpperCase();
          const prevSp = endSp.get(blk) || false; endSp.set(blk, /\s$/.test(t));
          const re = /[^\s-]+-?|-+/g; let m;
          while ((m = re.exec(t))) {
            const rect = (a, b) => { const rg = document.createRange(); rg.setStart(n, a); rg.setEnd(n, b); return [...rg.getClientRects()].filter(q => q.width > 0); };
            const all = rect(m.index, m.index + m[0].length); if (!all.length) continue;
            const fsz = parseFloat(cs.fontSize); const cuts = [m.index];
            if (all.some(q => Math.abs(q.top - all[0].top) > fsz * 0.5)) {
              let pt = null;
              for (let c = m.index; c < m.index + m[0].length; c++) { const qq = rect(c, c + 1); if (!qq.length) continue; if (pt !== null && qq[0].top > pt + fsz * 0.5) cuts.push(c); pt = qq[0].top; }
            }
            cuts.push(m.index + m[0].length);
            for (let ci = 0; ci < cuts.length - 1; ci++) {
            const ps = cuts[ci], pe = cuts[ci + 1];
            const rr = rect(ps, pe); if (!rr.length) continue;
            const q = rr[0];
            const sp = par.closest('sup'); const sup = sp ? 1 : 0; const pfs = sp ? parseFloat(getComputedStyle(sp.parentElement).fontSize) : 0;
            blocks.get(blk).push({ w: t.slice(ps, pe), spBefore: ps !== m.index ? false : (m.index > 0 ? /\s/.test(t[m.index - 1]) : (blocks.get(blk).length > 0 && (prevSp || /^\s/.test(t)))), x: q.left, y: q.top, r: rr[rr.length - 1].right, h: q.height,
              fs: parseFloat(cs.fontSize), fw: parseInt(cs.fontWeight), it: cs.fontStyle === 'italic' ? 1 : 0, col: cs.color, op: opac(par), ls: cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing), ff: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), sup, pfs });
            }
          }
        }
        const texts = [];
        for (const [blk, words] of blocks) {
          if (!words.length) continue;
          const bc = getComputedStyle(blk), br = blk.getBoundingClientRect();
          const lines = []; let cur = null;
          for (const w of words) {
            if (!cur || (w.y > cur.y + Math.max(w.fs, cur.fs) * 0.5 && !w.sup)) { cur = { y: w.y, fs: w.fs, words: [] }; lines.push(cur); }
            cur.words.push(w);
          }
          let lh = parseFloat(bc.lineHeight); const fs0 = Math.max(...words.map(w => w.fs));
          if (isNaN(lh)) lh = fs0 * 1.22;
          if (isNaN(parseFloat(bc.lineHeight)) && lines.length > 1) lh = (lines[lines.length - 1].y - lines[0].y) / (lines.length - 1) || lh;
          const xs = words.map(w => w.x), rs = words.map(w => w.r);
          texts.push({ align: bc.textAlign, bx: br.left, bw: br.width, x: Math.min(...xs), r: Math.max(...rs),
            y: Math.min(...lines[0].words.filter(w => !w.sup).map(w => w.y + w.h / 2)), lh, fs0,
            lines: lines.map(l => l.words) });
        }
        res.push({ i, tag: e.tagName, id: e.id, cls: e.className, x: r.left, y: r.top, w: r.width, h: r.height, frames, srcs, texts });
      });
      const st = document.createElement('style'); st.id = '__x';
      st.textContent = 'html,body{background:transparent!important}.__hide{visibility:hidden!important}.__notext,.__notext *{color:transparent!important;text-shadow:none!important}img[data-frame]{visibility:hidden!important}';
      document.head.appendChild(st);
      return res;
    });
    for (const L of info) {
      await p.evaluate(i => { [...document.body.children].forEach(e => { if (e.id === '__x') return; e.classList.toggle('__hide', e.dataset.li != i); e.classList.toggle('__notext', e.dataset.li == i); }); }, L.i);
      await p.screenshot({ path: path.join(out, `${key}__${String(L.i).padStart(2, '0')}.png`), omitBackground: true });
    }
    fs.writeFileSync(path.join(out, key + '.json'), JSON.stringify(info));
  }
  await b.close();
})();
