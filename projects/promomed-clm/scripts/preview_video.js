// Видеопревью анимации по тому же сценарию (layers.json): HTML + CSS-анимации, запись Chromium.
// node scripts/preview_video.js <showcase_pptx dir> <tmp dir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [dir, tmp] = process.argv.slice(2).map(p => path.resolve(p));
  const L = JSON.parse(fs.readFileSync(path.join(dir, 'layers/layers.json'), 'utf8'));
  const b = await chromium.launch();
  for (const slide of Object.keys(L)) {
    const rows = L[slide];
    const end = Math.max(...rows.map(r => r.start + r.dur)) + 2500;
    const kf = `
      @keyframes fade{from{opacity:0}to{opacity:1}}
      @keyframes wipe-left{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
      @keyframes wipe-right{from{clip-path:inset(0 0 0 100%)}to{clip-path:inset(0 0 0 0)}}
      @keyframes wipe-down{from{clip-path:inset(100% 0 0 0)}to{clip-path:inset(0 0 0 0)}}
      @keyframes wipe-up{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 0 0)}}
      @keyframes float-left{from{opacity:0;transform:translateX(-123px)}to{opacity:1;transform:none}}
      @keyframes float-right{from{opacity:0;transform:translateX(123px)}to{opacity:1;transform:none}}
      @keyframes float-down{from{opacity:0;transform:translateY(92px)}to{opacity:1;transform:none}}
      @keyframes float-up{from{opacity:0;transform:translateY(-92px)}to{opacity:1;transform:none}}
      @keyframes zoom{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:none}}
      @keyframes pulse{from{transform:scale(1)}to{transform:scale(1.04)}}`;
    const els = rows.map(r => {
      const src = 'file://' + path.join(dir, 'layers', slide, r.file);
      const a = r.effect === 'none' ? '' : `animation:${r.effect} ${r.dur}ms ease-out ${r.start}ms both;`;
      const p = r.pulse ? `animation:pulse ${r.pulse[1] / 2}ms ease-in-out ${r.pulse[0]}ms infinite alternate;` : '';
      return `<div style="position:absolute;left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;${p}">` +
             `<img src="${src}" style="width:100%;height:100%;display:block;${a}"></div>`;
    }).join('');
    const html = `<html><head><style>${kf} body{margin:0;background:#fff;overflow:hidden}
      #s{position:relative;width:2048px;height:1536px;transform:scale(.5);transform-origin:0 0}</style></head>
      <body><div id="s">${els}</div></body></html>`;
    const hp = path.join(tmp, slide + '.html'); fs.writeFileSync(hp, html);
    // предзагрузка картинок, чтобы запись не ловила подгрузку
    const pre = await b.newPage(); await pre.goto('file://' + hp); await pre.waitForLoadState('load'); await pre.close();
    const ctx = await b.newContext({ viewport: { width: 1024, height: 768 }, recordVideo: { dir: path.join(tmp, slide), size: { width: 1024, height: 768 } } });
    const p = await ctx.newPage(); await p.goto('file://' + hp); await p.waitForTimeout(end);
    await ctx.close(); console.log(slide, end, 'мс');
  }
  await b.close();
})();
