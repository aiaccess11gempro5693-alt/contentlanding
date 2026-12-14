// Прототип анимации слайда в Figma: кадры-состояния + переходы «After delay → Smart Animate».
// Выполняется в Figma Plugin API. Перед кодом: const SRC_ID = '<id готового слайда>';
// const PLAN = {...план из figma_anim.py для этого слайда...}; const ROW = <номер строки>;
const PAGE_NAME = 'Анимация (прототип)';
const GAP = 160, ROW_H = 1536 + 400;

const src = await figma.getNodeByIdAsync(SRC_ID);
if (!src || src.type !== 'FRAME') throw new Error('slide frame not found');
for (const fam of ['Montserrat', 'Oswald']) {
  for (const st of ['Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold']) {
    try { await figma.loadFontAsync({ family: fam, style: st }); } catch (e) { /* нет такого начертания */ }
  }
}
let page = figma.root.children.find((p) => p.name === PAGE_NAME);
if (!page) { page = figma.createPage(); page.name = PAGE_NAME; }

const byName = (f, name) => f.findOne((n) => n.name === name);

function hide(n, eff) {
  // столбики графиков растут снизу вверх
  if (eff.startsWith('wipe') && n.type === 'GROUP' && n.children.length === 1 && n.children[0].type === 'RECTANGLE') {
    const r = n.children[0]; const b = r.y + r.height;
    r.resize(r.width, 1); r.y = b - 1; return;
  }
  n.opacity = 0;
  const d = 120;
  if (eff === 'float-left' || eff === 'wipe-left') n.x -= d;
  if (eff === 'float-right' || eff === 'wipe-right') n.x += d;
  if (eff === 'float-down' || eff === 'wipe-down') n.y -= 60;
  if (eff === 'float-up' || eff === 'wipe-up') n.y += 60;
  if (eff === 'zoom') {
    const cx = n.x + n.width / 2, cy = n.y + n.height / 2;
    n.rescale(0.5); n.x = cx - n.width / 2; n.y = cy - n.height / 2;
  }
}

const steps = PLAN.steps;
const frames = [];
const missing = [];
for (let k = 0; k <= steps.length; k++) {
  const f = src.clone();
  page.appendChild(f);
  f.name = `${src.name} — шаг ${k}`;
  f.x = k * (2048 + GAP); f.y = ROW * ROW_H;
  for (let j = k; j < steps.length; j++) {
    for (const [name, eff] of steps[j].layers) {
      const n = byName(f, name);
      if (!n) { if (k === 0) missing.push(name); continue; }
      hide(n, eff);
    }
  }
  frames.push(f);
}
// кадр пульсации: главный элемент чуть крупнее, финал ↔ пульсация по кругу
let pulseFrame = null;
if (PLAN.pulse.length) {
  pulseFrame = src.clone(); page.appendChild(pulseFrame);
  pulseFrame.name = `${src.name} — пульсация`;
  pulseFrame.x = (steps.length + 1) * (2048 + GAP); pulseFrame.y = ROW * ROW_H;
  for (const [name] of PLAN.pulse) {
    const n = byName(pulseFrame, name);
    if (!n) { missing.push(name); continue; }
    const cx = n.x + n.width / 2, cy = n.y + n.height / 2;
    n.rescale(1.05); n.x = cx - n.width / 2; n.y = cy - n.height / 2;
  }
}

const go = (dest, delay, dur, easing) => [{
  trigger: { type: 'AFTER_TIMEOUT', timeout: delay },
  actions: [{ type: 'NODE', destinationId: dest.id, navigation: 'NAVIGATE',
    transition: { type: 'SMART_ANIMATE', easing: { type: easing }, duration: dur },
    preserveScrollPosition: false, resetVideoPosition: false }],
}];
for (let k = 0; k < steps.length; k++) {
  await frames[k].setReactionsAsync(go(frames[k + 1], steps[k].delay, steps[k].dur, 'EASE_OUT'));
}
if (pulseFrame) {
  const half = PLAN.pulse[0][1];
  await frames[steps.length].setReactionsAsync(go(pulseFrame, 0.2, half, 'EASE_IN_AND_OUT'));
  await pulseFrame.setReactionsAsync(go(frames[steps.length], 0.001, half, 'EASE_IN_AND_OUT'));
}
const flows = (page.flowStartingPoints || []).filter((p) => p.name !== src.name);
page.flowStartingPoints = [...flows, { nodeId: frames[0].id, name: src.name }];
return { page: page.id, frames: frames.map((f) => f.id), pulse: pulseFrame && pulseFrame.id, missing };
