// Сборка слайда в Figma из JSON-описания (scripts/figma_spec.py).
// Выполняется в контексте Figma Plugin API (коннектор use_figma или плагин design/figma_plugin).
// Перед этим кодом: const SPEC = {...}; const SLIDE_X = <x>;  или несколько слайдов: const SPECS = [[spec, x], ...];
// Шрифт заголовков: замените 'Oswald' на 'Bebas Neue Cyrillic', когда шрифт будет установлен.
const HEAD_FONT = 'Oswald';

const STYLES = {
  Montserrat: { 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold' },
  Oswald: { 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold' },
};
// доля кегля: от верха строки до базовой линии (ascender) и descender — нужны, чтобы
// поставить текст по базовой линии, как в SVG
const METRICS = { Montserrat: [0.968, 0.251], Oswald: [1.193, 0.289] };
const famOf = (f) => (f === 'HEAD' ? HEAD_FONT : f);
const styleOf = (fam, wt) => (STYLES[fam] && STYLES[fam][wt]) || 'Regular';
const metricsOf = (fam) => METRICS[fam] || [0.9, 0.3];

function rgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return { r: ((n >> 16) & 255) / 255, g: ((n >> 8) & 255) / 255, b: (n & 255) / 255 };
}
function paint(f) {
  if (!f) return null;
  if (f.solid) return { type: 'SOLID', color: rgb(f.solid), opacity: f.o == null ? 1 : f.o };
  const stops = (f.lin || f.rad).map(([p, c, a]) => ({ position: p, color: Object.assign(rgb(c), { a }) }));
  if (f.rad) return { type: 'GRADIENT_RADIAL', gradientTransform: [[1, 0, 0], [0, 1, 0]], gradientStops: stops };
  const tr = f.dir === 'v' ? [[0, 1, 0], [-1, 0, 1]] : [[1, 0, 0], [0, 1, 0]];
  return { type: 'GRADIENT_LINEAR', gradientTransform: tr, gradientStops: stops };
}
function shadow(s) {
  const [dx, dy, blur, c, a] = s;
  return { type: 'DROP_SHADOW', color: Object.assign(rgb(c), { a }), offset: { x: dx, y: dy }, radius: blur,
    spread: 0, visible: true, blendMode: 'NORMAL' };
}

function collectFonts(list, acc) {
  for (const e of list) {
    if (e.t === 'group') collectFonts(e.children, acc);
    if (e.t === 'text') for (const r of e.runs) { const fam = famOf(e.fam); acc[fam + '|' + styleOf(fam, r[1])] = { family: fam, style: styleOf(fam, r[1]) }; }
  }
  return acc;
}

const images = [];

function shapeCommon(n, e) {
  n.name = e.name;
  n.resize(Math.max(e.w, 0.01), Math.max(e.h, 0.01));
  n.x = e.x; n.y = e.y;
  const p = paint(e.fill);
  n.fills = p ? [p] : [];
  if (e.stroke) {
    n.strokes = [{ type: 'SOLID', color: rgb(e.stroke), opacity: e.so == null ? 1 : e.so }];
    n.strokeWeight = e.sw; n.strokeAlign = 'CENTER';
  }
  if (e.sh) n.effects = [shadow(e.sh)];
  if (e.mask) n.isMask = true;
}

function build(e, parent) {
  if (e.t === 'group') {
    const kids = e.children.map((c) => build(c, parent));
    const g = figma.group(kids, parent);
    g.name = e.name;
    return g;
  }
  if (e.t === 'rect' || e.t === 'img') {
    const n = figma.createRectangle();
    parent.appendChild(n);
    if (e.t === 'img') {
      shapeCommon(n, Object.assign({}, e, { fill: { solid: '#C9D3E3', o: 0.5 } }));
      images.push({ id: n.id, file: e.file, name: e.name });
    } else {
      shapeCommon(n, e);
      if (Array.isArray(e.r)) [n.topLeftRadius, n.topRightRadius, n.bottomRightRadius, n.bottomLeftRadius] = e.r;
      else if (e.r) n.cornerRadius = e.r;
    }
    return n;
  }
  if (e.t === 'ellipse') {
    const n = figma.createEllipse();
    parent.appendChild(n);
    shapeCommon(n, e);
    return n;
  }
  if (e.t === 'text') {
    const fam = famOf(e.fam);
    const n = figma.createText();
    parent.appendChild(n);
    n.name = e.name;
    n.fontName = { family: fam, style: styleOf(fam, e.runs[0][1]) };
    n.characters = e.runs.map((r) => r[0]).join('');
    n.fontSize = e.size;
    let pos = 0;
    for (const r of e.runs) {
      const end = pos + r[0].length;
      if (end > pos) {
        n.setRangeFontName(pos, end, { family: fam, style: styleOf(fam, r[1]) });
        if (r[2]) n.setRangeFontSize(pos, end, r[2]);
      }
      pos = end;
    }
    n.fills = [paint({ solid: e.fill })];
    pos = 0;
    for (const r of e.runs) { const end = pos + r[0].length; if (r[4] && end > pos) n.setRangeFills(pos, end, [{ type: 'SOLID', color: rgb(r[4]) }]); pos = end; }
    if (e.ls) n.letterSpacing = { unit: 'PIXELS', value: e.ls };
    if (e.lh) n.lineHeight = { unit: 'PIXELS', value: e.lh };
    n.textAutoResize = 'WIDTH_AND_HEIGHT';
    if (e.w) { n.textAutoResize = 'HEIGHT'; n.resize(e.w, Math.max(n.height, 1)); }
    n.textAlignHorizontal = e.anchor === 'middle' ? 'CENTER' : e.anchor === 'end' ? 'RIGHT' : 'LEFT';
    const [A, Dd] = metricsOf(fam);
    n.y = e.lh ? e.y - e.lh / 2 - ((A - Dd) / 2) * e.size : e.y - A * e.size;
    n.x = e.anchor === 'middle' ? e.x - n.width / 2 : e.anchor === 'end' ? e.x - n.width : e.x;
    // надстрочный знак (®): в строке оставляем прозрачный знак-заполнитель нужной ширины,
    // а видимый знак — отдельный текстовый слой над базовой линией (в Figma нет сдвига базовой линии)
    const sups = [];
    pos = 0;
    for (const r of e.runs) {
      const end = pos + r[0].length;
      if (r[3] === 'sup') {
        n.setRangeFills(pos, end, [{ type: 'SOLID', color: rgb(e.fill), opacity: 0 }]);
        const probe = figma.createText(); parent.appendChild(probe);
        probe.fontName = n.getRangeFontName(0, 1); probe.fontSize = e.size;
        if (e.ls) probe.letterSpacing = { unit: 'PIXELS', value: e.ls };
        probe.characters = n.characters.slice(0, pos).split('\n').pop() || ' ';
        const dx = probe.width; probe.remove();
        const line = n.characters.slice(0, pos).split('\n').length - 1;
        const s = figma.createText(); parent.appendChild(s);
        s.name = 'знак_' + r[0];
        s.fontName = { family: fam, style: styleOf(fam, r[1]) }; s.characters = r[0]; s.fontSize = r[2];
        s.fills = [paint({ solid: e.fill })];
        s.x = n.x + dx; s.y = e.y + line * (e.lh || 0) - 0.7 * r[2] - A * r[2];
        sups.push(s);
      }
      pos = end;
    }
    if (sups.length) { const g = figma.group([n, ...sups], parent); g.name = e.name; return g; }
    return n;
  }
  if (e.t === 'svg') {
    const w = figma.createNodeFromSvg(
      `<svg xmlns="http://www.w3.org/2000/svg" width="${CUR.w}" height="${CUR.h}" viewBox="0 0 ${CUR.w} ${CUR.h}">${e.markup}</svg>`);
    parent.appendChild(w); w.x = 0; w.y = 0;
    const kids = [...w.children];
    for (const k of kids) parent.appendChild(k);
    w.remove();
    let n;
    if (kids.length === 1) { n = kids[0]; n.name = e.name; } else { n = figma.group(kids, parent); n.name = e.name; }
    if (e.mask) n.isMask = true;
    return n;
  }
  throw new Error('unknown element ' + e.t);
}

const LIST = typeof SPECS !== 'undefined' ? SPECS : [[SPEC, SLIDE_X]];
let CUR = null;
const result = [];
for (const [spec, sx] of LIST) {
  CUR = spec;
  const fonts = Object.values(collectFonts(spec.children, {}));
  for (const f of fonts) await figma.loadFontAsync(f);
  const slide = figma.createFrame();
  figma.currentPage.appendChild(slide);
  slide.name = spec.title;
  slide.resize(spec.w, spec.h);
  slide.x = sx; slide.y = 0;
  slide.clipsContent = true;
  slide.fills = [{ type: 'SOLID', color: { r: 0.93, g: 0.95, b: 0.98 } }];
  const start = images.length;
  spec.children.forEach((c) => build(c, slide));
  result.push({ slideId: slide.id, title: spec.title, images: images.slice(start).map((i) => [i.id, i.file]) });
}
return result;
