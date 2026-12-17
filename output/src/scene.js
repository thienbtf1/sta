// Tesla vs Edison — procedural anime-style parody. render(t) draws frame at time t (seconds).
const W = 1280, H = 720, FPS = 30, DURATION = 38;
const cv = document.getElementById('c');
cv.width = W; cv.height = H;
const ctx = cv.getContext('2d');

// ---------- helpers ----------
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const easeOut = k => 1 - Math.pow(1 - k, 3);
const easeIn = k => k * k * k;
const easeInOut = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const backOut = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
function noise1(x, seed = 0) { const i = Math.floor(x), f = x - i; const h = n => { const r = rng(n * 7919 + seed * 104729)(); return r * 2 - 1; }; const u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u); }

function bolt(x1, y1, x2, y2, seed, opts = {}) {
  const { width = 4, color = '#7fd4ff', core = '#ffffff', depth = 6, jag = 0.28, glow = 30, branches = true } = opts;
  const r = rng(seed);
  let pts = [[x1, y1], [x2, y2]];
  let disp = Math.hypot(x2 - x1, y2 - y1) * jag;
  for (let d = 0; d < depth; d++) {
    const np = [pts[0]];
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1];
      const mx = (ax + bx) / 2, my = (ay + by) / 2;
      const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1;
      const o = (r() * 2 - 1) * disp;
      np.push([mx - dy / L * o, my + dx / L * o], [bx, by]);
    }
    pts = np; disp *= 0.55;
  }
  const stroke = (w, c, b) => {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.shadowColor = color; ctx.shadowBlur = b;
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const p of pts) ctx.lineTo(p[0], p[1]); ctx.stroke(); ctx.restore();
  };
  stroke(width * 3, color + '55', glow); stroke(width, color, glow); stroke(Math.max(1, width * 0.4), core, 6);
  if (branches && depth > 3) {
    for (let k = 0; k < 3; k++) {
      const i = Math.floor(r() * pts.length * 0.8);
      const [bx, by] = pts[i];
      const ang = Math.atan2(y2 - y1, x2 - x1) + (r() - .5) * 2;
      const len = Math.hypot(x2 - x1, y2 - y1) * (0.15 + r() * 0.2);
      bolt(bx, by, bx + Math.cos(ang) * len, by + Math.sin(ang) * len, seed * 13 + k, { ...opts, width: width * 0.5, depth: depth - 2, branches: false });
    }
  }
}

function glow(x, y, r, color, alpha = 1) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = alpha;
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, color); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.restore();
}

function aura(x, y, h, t, palette, intensity = 1) {
  // flame tongues rising from around a figure (x,y = feet)
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const r = rng(42);
  const n = 46;
  for (let i = 0; i < n; i++) {
    const ph = r(), sp = 0.6 + r() * 0.8, ox = (r() - .5) * h * 0.55;
    const life = (t * sp + ph) % 1;
    const px = x + ox * (1 - life * 0.4) + Math.sin(t * 6 + i) * 6;
    const py = y - life * h * 1.25;
    const rad = h * (0.16 + r() * 0.12) * (1 - life * 0.7) * intensity;
    const a = (1 - life) * 0.55 * intensity;
    const g = ctx.createRadialGradient(px, py, 0, px, py, rad);
    g.addColorStop(0, palette[0]); g.addColorStop(0.45, palette[1]); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.globalAlpha = a; ctx.fillStyle = g;
    ctx.beginPath(); ctx.ellipse(px, py, rad * 0.7, rad * 1.3, 0, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
  glow(x, y - h * 0.5, h * 0.9, palette[1], 0.35 * intensity);
}

function speedLines(cx, cy, t, color, count = 70, alpha = 0.5, inner = 180) {
  ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color;
  const r = rng(Math.floor(t * 12) + 7);
  for (let i = 0; i < count; i++) {
    const a = r() * Math.PI * 2, w = 1 + r() * 4, r0 = inner + r() * 120;
    ctx.lineWidth = w; ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
    ctx.lineTo(cx + Math.cos(a) * 1600, cy + Math.sin(a) * 1600); ctx.stroke();
  }
  ctx.restore();
}

function caption(str, x, y, size, fill, strokeC, k = 1, opts = {}) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y);
  const s = opts.pop ? backOut(clamp(k)) : 1; ctx.scale(s, s);
  if (opts.rot) ctx.rotate(opts.rot);
  ctx.globalAlpha = opts.pop ? 1 : clamp(k);
  ctx.font = `${opts.weight || 900} ${size}px ${opts.font || 'Inter, sans-serif'}`;
  ctx.textAlign = opts.align || 'center'; ctx.textBaseline = 'middle';
  if (strokeC) { ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.18; ctx.strokeStyle = strokeC; ctx.strokeText(str, 0, 0); }
  if (opts.glowC) { ctx.shadowColor = opts.glowC; ctx.shadowBlur = 25; }
  ctx.fillStyle = fill; ctx.fillText(str, 0, 0);
  ctx.restore();
}

function bubble(str, x, y, k, tailX, tailY, size = 30) {
  if (k <= 0) return;
  ctx.save(); ctx.font = `700 ${size}px Inter, sans-serif`;
  const w = ctx.measureText(str).width + 44, h = size + 30;
  const s = backOut(clamp(k));
  ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = '#fff'; ctx.strokeStyle = '#111'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(-14, h / 2 - 4); ctx.lineTo(tailX - x, tailY - y); ctx.lineTo(14, h / 2 - 4); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-12, h / 2 - 3); ctx.lineTo(12, h / 2 - 3); ctx.lineWidth = 6; ctx.strokeStyle = '#fff'; ctx.stroke();
  ctx.fillStyle = '#111'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(str, 0, 2);
  ctx.restore();
}

function flash(a, color = '#fff') { if (a <= 0) return; ctx.save(); ctx.globalAlpha = clamp(a); ctx.fillStyle = color; ctx.fillRect(-50, -50, W + 100, H + 100); ctx.restore(); }

function bulbShape(x, y, s, on, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (on > 0) { glow(0, -4, 120 * on, 'rgba(255,220,120,0.9)', on); glow(0, -4, 40, 'rgba(255,255,230,1)', on); }
  ctx.fillStyle = on > 0 ? `rgba(255,${230 + 25 * on},${170 + 60 * on},${0.55 + 0.45 * on})` : 'rgba(220,235,255,0.55)';
  ctx.strokeStyle = '#333'; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.arc(0, -8, 18, Math.PI * 0.8, Math.PI * 0.2); ctx.lineTo(7, 14); ctx.lineTo(-7, 14); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#9a8f7a'; ctx.fillRect(-8, 14, 16, 12); ctx.strokeRect(-8, 14, 16, 12);
  ctx.strokeStyle = on > 0 ? '#fff6c0' : '#665'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-5, 12); ctx.lineTo(-4, -8); ctx.quadraticCurveTo(0, -16, 4, -8); ctx.lineTo(5, 12); ctx.stroke();
  ctx.restore();
}

// ---------- characters (origin at feet, y up negative) ----------
const SKIN = '#f6cfa8', SKIN_D = '#d9a57c', INK = '#1b1b22';
function limb(x1, y1, x2, y2, w, color) {
  ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = w + 5;
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  ctx.strokeStyle = color; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); ctx.restore();
}
function hand(x, y, r, fist = true) {
  ctx.fillStyle = SKIN; ctx.strokeStyle = INK; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  if (fist) { ctx.beginPath(); ctx.moveTo(x - r * .5, y - r * .2); ctx.lineTo(x + r * .5, y - r * .2); ctx.lineWidth = 1.5; ctx.stroke(); }
}
function eyes(cx, cy, gap, mood, glowC, glowK, look = 0) {
  for (const sx of [-1, 1]) {
    const ex = cx + sx * gap;
    if (glowK > 0.05) {
      glow(ex, cy, 26 * glowK + 6, glowC, glowK);
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(ex, cy, 7, 5, 0, 0, Math.PI * 2); ctx.fill();
      // glow trail
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = glowC; ctx.lineWidth = 4 * glowK; ctx.globalAlpha = glowK;
      ctx.beginPath(); ctx.moveTo(ex + sx * 6, cy); ctx.lineTo(ex + sx * 30, cy - 6); ctx.stroke(); ctx.restore();
    } else if (mood === 'shock') {
      ctx.fillStyle = '#fff'; ctx.strokeStyle = INK; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(ex, cy, 8, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(ex, cy, 2.5, 0, Math.PI * 2); ctx.fill();
    } else if (mood === 'happy') {
      ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(ex, cy + 3, 6, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke();
    } else {
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(ex, cy, 7, 6, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = INK; ctx.beginPath(); ctx.ellipse(ex + look * 3, cy + 0.5, 4, 5, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ex + look * 3 + 1.5, cy - 1.5, 1.4, 0, Math.PI * 2); ctx.fill();
    }
  }
}

// arms: {l:[hx,hy], r:[hx,hy]} hand positions relative to origin
function drawEdison(x, y, s, o = {}) {
  const { mood = 'calm', glowK = 0, arms = { l: [-50, -82], r: [50, -82] }, shirtless = false, hairUp = 0, tilt = 0, mouth = null } = o;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(tilt);
  // legs
  limb(-14, -72, -16, -6, 20, '#262833'); limb(14, -72, 16, -6, 20, '#262833');
  ctx.fillStyle = '#111'; for (const sx of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sx * 18, -3, 15, 7, 0, 0, Math.PI * 2); ctx.fill(); }
  // arms behind torso? draw back first
  const jacket = shirtless ? SKIN : '#30364a';
  limb(-36, -140, arms.l[0], arms.l[1], 17, jacket);
  limb(36, -140, arms.r[0], arms.r[1], 17, jacket);
  // torso
  ctx.fillStyle = jacket; ctx.strokeStyle = INK; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(-42, -152); ctx.quadraticCurveTo(0, -160, 42, -152); ctx.lineTo(36, -66); ctx.lineTo(-36, -66); ctx.closePath(); ctx.fill(); ctx.stroke();
  if (shirtless) {
    ctx.strokeStyle = SKIN_D; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(0, -140); ctx.lineTo(0, -80); ctx.moveTo(-26, -118); ctx.quadraticCurveTo(-12, -110, 0, -118); ctx.quadraticCurveTo(12, -110, 26, -118);
    ctx.moveTo(-12, -100); ctx.lineTo(12, -100); ctx.moveTo(-12, -88); ctx.lineTo(12, -88); ctx.stroke();
    ctx.fillStyle = '#262833'; ctx.fillRect(-36, -72, 72, 10);
  } else {
    ctx.fillStyle = '#f4f4f0'; ctx.beginPath(); ctx.moveTo(-13, -153); ctx.lineTo(13, -153); ctx.lineTo(0, -112); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#4a4f66'; ctx.beginPath(); ctx.moveTo(-6, -120); ctx.lineTo(6, -120); ctx.lineTo(0, -70); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#b3261e'; ctx.beginPath(); ctx.moveTo(0, -146); ctx.lineTo(-11, -152); ctx.lineTo(-11, -140); ctx.closePath(); ctx.moveTo(0, -146); ctx.lineTo(11, -152); ctx.lineTo(11, -140); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#d4af37'; ctx.beginPath(); ctx.arc(-18, -100, 2, 0, 7); ctx.arc(-18, -86, 2, 0, 7); ctx.fill();
  }
  hand(arms.l[0], arms.l[1], 10); hand(arms.r[0], arms.r[1], 10);
  // head
  ctx.fillStyle = SKIN; ctx.strokeStyle = INK; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.ellipse(0, -196, 36, 41, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  for (const sx of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sx * 36, -192, 7, 10, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  // jowl lines
  ctx.strokeStyle = SKIN_D; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-22, -176); ctx.quadraticCurveTo(-18, -168, -20, -162); ctx.moveTo(22, -176); ctx.quadraticCurveTo(18, -168, 20, -162); ctx.stroke();
  // hair (white)
  ctx.fillStyle = '#eef1f7'; ctx.strokeStyle = INK; ctx.lineWidth = 3;
  const hu = hairUp;
  ctx.beginPath();
  ctx.moveTo(-40, -196);
  if (hu > 0) {
    const spikes = 9;
    for (let i = 0; i <= spikes; i++) {
      const a = Math.PI + (i / spikes) * Math.PI;
      const rr = 44 + (i % 2 ? 0 : 28 * hu);
      ctx.lineTo(Math.cos(a) * rr, -206 + Math.sin(a) * rr * 1.05);
    }
  } else {
    ctx.quadraticCurveTo(-46, -238, -10, -244); ctx.quadraticCurveTo(28, -248, 42, -222); ctx.quadraticCurveTo(46, -206, 40, -196);
  }
  ctx.quadraticCurveTo(30, -224, 4, -228); ctx.quadraticCurveTo(-26, -226, -40, -196); ctx.closePath(); ctx.fill(); ctx.stroke();
  // eyebrows
  const ang = mood === 'angry' || glowK > 0.1 ? 0.4 : mood === 'shock' ? -0.3 : 0.05;
  for (const sx of [-1, 1]) { ctx.save(); ctx.translate(sx * 16, -213 + (mood === 'shock' ? -5 : 0)); ctx.rotate(sx * ang);
    ctx.fillStyle = '#8a8f9c'; ctx.beginPath(); ctx.moveTo(-12 * sx, 3); ctx.quadraticCurveTo(-2 * sx, -7, 13 * sx, -2); ctx.lineTo(9 * sx, 1); ctx.lineTo(13 * sx, 3); ctx.quadraticCurveTo(0, -1, -12 * sx, 3); ctx.closePath(); ctx.fill(); ctx.restore(); }
  eyes(0, -198, 15, mood, '#ffd24a', glowK);
  // nose
  ctx.strokeStyle = SKIN_D; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, -196); ctx.quadraticCurveTo(7, -184, 0, -180); ctx.stroke();
  // mouth
  const m = mouth || (mood === 'angry' || glowK > 0.3 ? 'shout' : mood === 'shock' ? 'o' : mood === 'happy' ? 'smile' : 'smile');
  ctx.strokeStyle = INK; ctx.lineWidth = 3;
  if (m === 'shout') { ctx.fillStyle = '#5a1010'; ctx.beginPath(); ctx.roundRect(-13, -174, 26, 13, 5); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#fff'; ctx.fillRect(-11, -173, 22, 4); }
  else if (m === 'o') { ctx.fillStyle = '#5a1010'; ctx.beginPath(); ctx.ellipse(0, -168, 6, 8, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(0, -178, 10, Math.PI * 0.2, Math.PI * 0.8); ctx.stroke(); }
  ctx.restore();
}

function drawTesla(x, y, s, o = {}) {
  const { mood = 'calm', glowK = 0, arms = { l: [-40, -100], r: [40, -100] }, tilt = 0, mouth = null, look = 0 } = o;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(tilt);
  limb(-11, -96, -13, -6, 17, '#16161d'); limb(11, -96, 13, -6, 17, '#16161d');
  ctx.fillStyle = '#060608'; for (const sx of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sx * 16, -3, 14, 6, 0, 0, Math.PI * 2); ctx.fill(); }
  limb(-30, -186, arms.l[0], arms.l[1], 14, '#1c1c26');
  limb(30, -186, arms.r[0], arms.r[1], 14, '#1c1c26');
  ctx.fillStyle = '#1c1c26'; ctx.strokeStyle = INK; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(-34, -196); ctx.quadraticCurveTo(0, -202, 34, -196); ctx.lineTo(27, -90); ctx.lineTo(-27, -90); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#f7f7f7'; ctx.beginPath(); ctx.moveTo(-11, -200); ctx.lineTo(11, -200); ctx.lineTo(0, -150); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#0a0a10'; ctx.beginPath(); ctx.moveTo(-4, -190); ctx.lineTo(4, -190); ctx.lineTo(2, -150); ctx.lineTo(-2, -150); ctx.closePath(); ctx.fill();
  // lapel highlight
  ctx.strokeStyle = '#3a3a52'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-11, -198); ctx.lineTo(-20, -150); ctx.moveTo(11, -198); ctx.lineTo(20, -150); ctx.stroke();
  // high collar
  ctx.fillStyle = '#fff'; ctx.strokeStyle = INK; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.roundRect(-13, -212, 26, 14, 3); ctx.fill(); ctx.stroke();
  hand(arms.l[0], arms.l[1], 8.5, false); hand(arms.r[0], arms.r[1], 8.5, false);
  // head
  ctx.fillStyle = SKIN; ctx.strokeStyle = INK; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.ellipse(0, -250, 29, 39, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  for (const sx of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sx * 29, -248, 5, 9, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  // hair: black, slicked, center part
  ctx.fillStyle = '#121218'; ctx.strokeStyle = INK; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(-31, -250); ctx.quadraticCurveTo(-36, -296, 0, -296); ctx.quadraticCurveTo(36, -296, 31, -250);
  ctx.quadraticCurveTo(24, -272, 2, -278); ctx.lineTo(0, -270); ctx.lineTo(-2, -278); ctx.quadraticCurveTo(-24, -272, -31, -250); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#4a4a66'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-20, -284); ctx.quadraticCurveTo(-10, -290, -4, -282); ctx.moveTo(20, -284); ctx.quadraticCurveTo(10, -290, 4, -282); ctx.stroke();
  // eyebrows
  ctx.strokeStyle = '#121218'; ctx.lineWidth = 4; ctx.lineCap = 'round';
  const ang = mood === 'angry' || glowK > 0.1 ? 0.35 : mood === 'smirk' ? 0.12 : 0;
  for (const sx of [-1, 1]) { ctx.save(); ctx.translate(sx * 12, -262); ctx.rotate(sx * ang); ctx.beginPath(); ctx.moveTo(-8, 0); ctx.lineTo(8, sx * (mood === 'smirk' ? -1 : 0)); ctx.stroke(); ctx.restore(); }
  eyes(0, -250, 12, mood === 'smirk' ? 'calm' : mood, '#8fe3ff', glowK, look);
  ctx.strokeStyle = SKIN_D; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, -248); ctx.quadraticCurveTo(6, -236, 0, -233); ctx.stroke();
  // mustache
  ctx.fillStyle = '#121218'; ctx.beginPath(); ctx.moveTo(0, -229); ctx.quadraticCurveTo(-12, -232, -17, -222); ctx.quadraticCurveTo(-9, -226, 0, -224); ctx.quadraticCurveTo(9, -226, 17, -222); ctx.quadraticCurveTo(12, -232, 0, -229); ctx.fill();
  const m = mouth || (glowK > 0.3 || mood === 'angry' ? 'shout' : mood === 'smirk' ? 'smirk' : 'line');
  ctx.strokeStyle = INK; ctx.lineWidth = 2.5;
  if (m === 'shout') { ctx.fillStyle = '#5a1010'; ctx.beginPath(); ctx.roundRect(-9, -221, 18, 10, 4); ctx.fill(); ctx.stroke(); }
  else if (m === 'smirk') { ctx.beginPath(); ctx.moveTo(-6, -217); ctx.quadraticCurveTo(3, -215, 9, -220); ctx.stroke(); }
  else { ctx.beginPath(); ctx.moveTo(-6, -217); ctx.lineTo(6, -217); ctx.stroke(); }
  ctx.restore();
}

// ---------- backgrounds ----------
function bgLab(dim = 0) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#8a5a3c'); g.addColorStop(1, '#5e3a26');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // wall planks
  ctx.strokeStyle = 'rgba(0,0,0,0.15)'; ctx.lineWidth = 2; for (let x = 0; x < W; x += 64) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 520); ctx.stroke(); }
  // window
  ctx.fillStyle = '#bfe6ff'; ctx.fillRect(560, 90, 220, 200); const sg = ctx.createLinearGradient(560, 90, 560, 290); sg.addColorStop(0, '#8fd0ff'); sg.addColorStop(1, '#e8f7ff'); ctx.fillStyle = sg; ctx.fillRect(560, 90, 220, 200);
  ctx.fillStyle = '#6d8fa8'; ctx.fillRect(590, 200, 30, 90); ctx.fillRect(630, 170, 40, 120); ctx.fillRect(690, 215, 35, 75); ctx.fillRect(735, 185, 30, 105);
  ctx.strokeStyle = '#4a2c1a'; ctx.lineWidth = 12; ctx.strokeRect(560, 90, 220, 200); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(670, 90); ctx.lineTo(670, 290); ctx.moveTo(560, 190); ctx.lineTo(780, 190); ctx.stroke();
  // shelves with jars
  for (const [sx, sy] of [[60, 160], [60, 290], [930, 170], [930, 300]]) {
    ctx.fillStyle = '#3d2416'; ctx.fillRect(sx, sy, 290, 14);
    const r = rng(sx + sy);
    for (let i = 0; i < 6; i++) {
      const jx = sx + 14 + i * 46, jh = 30 + r() * 40;
      ctx.fillStyle = ['#7fb8a0', '#d9b36c', '#a3c4e0', '#c98a6b', '#9a9ac9'][Math.floor(r() * 5)];
      ctx.globalAlpha = 0.85; ctx.fillRect(jx, sy - jh, 30, jh); ctx.globalAlpha = 1;
      ctx.strokeStyle = '#2a1a10'; ctx.lineWidth = 2; ctx.strokeRect(jx, sy - jh, 30, jh); ctx.fillStyle = '#2a1a10'; ctx.fillRect(jx - 2, sy - jh - 6, 34, 6);
    }
  }
  // floor
  const fg = ctx.createLinearGradient(0, 520, 0, H); fg.addColorStop(0, '#6b4226'); fg.addColorStop(1, '#3d2414'); ctx.fillStyle = fg; ctx.fillRect(0, 520, W, 200);
  ctx.strokeStyle = 'rgba(0,0,0,0.25)'; for (let i = 0; i < 8; i++) { ctx.beginPath(); ctx.moveTo(0, 530 + i * 26); ctx.lineTo(W, 530 + i * 26); ctx.stroke(); }
  // workbench
  ctx.fillStyle = '#4a2c1a'; ctx.fillRect(130, 500, 420, 22); ctx.fillRect(150, 522, 18, 120); ctx.fillRect(512, 522, 18, 120);
  // tea table
  ctx.fillStyle = '#4a2c1a'; ctx.beginPath(); ctx.ellipse(1010, 520, 110, 18, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillRect(1000, 520, 20, 120);
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(1060, 510, 22, 6, 0, 0, Math.PI * 2); ctx.fill();
  // apparatus on bench
  ctx.fillStyle = '#2b2b2b'; ctx.fillRect(200, 460, 60, 40); ctx.fillStyle = '#b87333'; ctx.beginPath(); ctx.arc(230, 455, 14, 0, 7); ctx.fill();
  ctx.strokeStyle = '#b87333'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(260, 480); ctx.bezierCurveTo(320, 470, 330, 420, 360, 410); ctx.stroke();
  if (dim > 0) flash(dim, '#0a0610');
}

function bgSky(t, mood = 'day') {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  if (mood === 'storm') { g.addColorStop(0, '#1a1640'); g.addColorStop(0.6, '#4b2d6b'); g.addColorStop(1, '#ff8a4c'); }
  else if (mood === 'night') { g.addColorStop(0, '#050a24'); g.addColorStop(1, '#1d2b5c'); }
  else { g.addColorStop(0, '#3a8ee6'); g.addColorStop(1, '#bfe6ff'); }
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const r = rng(mood.length * 31);
  for (let i = 0; i < 9; i++) {
    const cx = ((r() * 1600 + t * (20 + r() * 40)) % 1700) - 200, cy = r() * 420, sc = 0.6 + r() * 1.3;
    ctx.fillStyle = mood === 'storm' ? 'rgba(40,24,70,0.75)' : mood === 'night' ? 'rgba(40,55,110,0.5)' : 'rgba(255,255,255,0.9)';
    ctx.beginPath(); for (let k = 0; k < 5; k++) ctx.arc(cx + k * 38 * sc, cy + Math.sin(k * 1.7) * 12 * sc, (30 + (k % 2) * 16) * sc, 0, Math.PI * 2); ctx.fill();
  }
}

function skyline(y, color, lit = 0, seed = 5) {
  const r = rng(seed); let x = -20;
  while (x < W + 20) {
    const w = 40 + r() * 70, h = 60 + r() * 180;
    ctx.fillStyle = color; ctx.fillRect(x, y - h, w, h + 400);
    if (r() < 0.25) { ctx.fillRect(x + w / 2 - 3, y - h - 30, 6, 30); }
    for (let wy = y - h + 12; wy < y - 8; wy += 18) for (let wx = x + 8; wx < x + w - 10; wx += 16) {
      const on = r() < lit; if (on) { ctx.fillStyle = '#ffe08a'; ctx.fillRect(wx, wy, 7, 9); }
    }
    ctx.fillStyle = color; x += w + 4;
  }
}

function teslaCoil(x, y, h, k) {
  // grows with k
  const hh = h * k; if (hh < 2) return;
  ctx.fillStyle = '#3d3d4a'; ctx.fillRect(x - 30, y - 20, 60, 20);
  const cg = ctx.createLinearGradient(x - 16, 0, x + 16, 0); cg.addColorStop(0, '#8a4a1c'); cg.addColorStop(0.5, '#e09a4a'); cg.addColorStop(1, '#8a4a1c');
  ctx.fillStyle = cg; ctx.fillRect(x - 16, y - 20 - hh, 32, hh);
  ctx.strokeStyle = 'rgba(60,30,10,0.6)'; ctx.lineWidth = 1.5; for (let yy = y - 24; yy > y - 20 - hh; yy -= 6) { ctx.beginPath(); ctx.moveTo(x - 16, yy); ctx.lineTo(x + 16, yy); ctx.stroke(); }
  const ty = y - 20 - hh; const tg = ctx.createLinearGradient(0, ty - 30, 0, ty + 30); tg.addColorStop(0, '#f0f0ff'); tg.addColorStop(1, '#6a6a80');
  ctx.fillStyle = tg; ctx.beginPath(); ctx.ellipse(x, ty, 60, 24, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = '#222'; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.ellipse(x, ty + 4, 26, 9, 0, 0, Math.PI * 2); ctx.fill();
  return [x, ty];
}

function wardenclyffe(x, y, s, col) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col;
  ctx.beginPath(); ctx.moveTo(-40, 0); ctx.lineTo(-14, -260); ctx.lineTo(14, -260); ctx.lineTo(40, 0); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.arc(0, -280, 60, Math.PI, 0); ctx.closePath(); ctx.fill();
  ctx.fillRect(-120, -60, 90, 60);
  ctx.restore();
}

const STARS = (() => { const r = rng(99), a = []; for (let i = 0; i < 260; i++) a.push([r() * W, r() * H, r() * 1.8 + 0.3, r()]); return a; })();
function bgSpace(t) {
  const g = ctx.createRadialGradient(W * 0.6, H * 0.3, 50, W * 0.5, H * 0.5, 900); g.addColorStop(0, '#1a1550'); g.addColorStop(1, '#03030c');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  for (const [x, y, r, p] of STARS) { ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 3 + p * 20); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }
  ctx.globalAlpha = 1;
  glow(250, 160, 260, 'rgba(160,80,255,0.25)'); glow(1050, 520, 300, 'rgba(60,140,255,0.18)');
}

function earth(cx, cy, R, lights) {
  glow(cx, cy, R * 1.12, 'rgba(90,170,255,0.6)');
  const g = ctx.createRadialGradient(cx - R * 0.3, cy - R * 0.4, R * 0.1, cx, cy, R);
  g.addColorStop(0, '#3d8ad6'); g.addColorStop(0.7, '#1a4f9a'); g.addColorStop(1, '#0a1c40');
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fillStyle = g; ctx.fill(); ctx.clip();
  const r = rng(321);
  ctx.fillStyle = '#3f8f4f';
  for (let i = 0; i < 14; i++) { const a = r() * Math.PI * 2, d = r() * R * 0.95; ctx.beginPath(); ctx.ellipse(cx + Math.cos(a) * d, cy + Math.sin(a) * d * 0.6, 60 + r() * 160, 30 + r() * 80, r() * 3, 0, 7); ctx.fill(); }
  // night overlay
  ctx.fillStyle = `rgba(0,5,25,${0.35 + 0.15 * lights})`; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
  if (lights > 0) {
    const r2 = rng(777);
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 1400; i++) {
      const px = r2() * W, py = cy - R + r2() * 340;
      if (Math.hypot(px - cx, py - cy) > R - 4) { r2(); r2(); continue; }
      const delay = (Math.abs(px - W / 2) / 700);
      const k = clamp((lights - delay * 0.6) * 3);
      if (k <= 0) continue;
      ctx.fillStyle = `rgba(255,${200 + r2() * 50},120,${k * 0.9})`; ctx.beginPath(); ctx.arc(px, py, 1 + r2() * 2.2, 0, 7); ctx.fill();
    }
  }
  ctx.restore();
  ctx.strokeStyle = 'rgba(150,210,255,0.7)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
}

function shards(x, y, t0, t, seed, color = 'rgba(220,240,255,0.9)', n = 26, spd = 500) {
  const dt = t - t0; if (dt < 0 || dt > 1.6) return;
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2, v = spd * (0.3 + r() * 0.9);
    const px = x + Math.cos(a) * v * dt, py = y + Math.sin(a) * v * dt + 400 * dt * dt;
    const sz = 3 + r() * 7, rot = dt * (r() * 20);
    ctx.save(); ctx.translate(px, py); ctx.rotate(rot); ctx.globalAlpha = clamp(1.6 - dt);
    ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(0, -sz); ctx.lineTo(sz * 0.6, sz); ctx.lineTo(-sz * 0.6, sz * 0.4); ctx.closePath(); ctx.fill(); ctx.restore();
  }
}

function shockwave(x, y, t0, t, color, maxR = 900, dur = 1) {
  const k = (t - t0) / dur; if (k < 0 || k > 1) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = color; ctx.globalAlpha = 1 - k; ctx.lineWidth = 40 * (1 - k) + 2;
  ctx.beginPath(); ctx.arc(x, y, easeOut(k) * maxR, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
}

function letterbox(a = 1) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, 34 * a); ctx.fillRect(0, H - 34 * a, W, 34 * a); }
function vignette(a = 0.5) { const g = ctx.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 820); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function camShake(t, amt) { if (amt <= 0) return; ctx.translate(noise1(t * 40, 1) * amt, noise1(t * 40, 2) * amt); }

// ---------- scenes ----------
function scene1(t) { // 0–5: lab, the insult
  const zoom = 1 + t * 0.012; ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(zoom, zoom); ctx.translate(-W / 2, -H / 2);
  camShake(t, t > 3.9 && t < 4.5 ? 10 * (4.5 - t) : 0);
  const out = t > 4.0;
  bgLab(out ? 0.55 : 0);
  // Edison holding bulb up
  const shocked = t > 4.0;
  const EX = 380, EY = 650, ES = 1.55;
  const bx = EX + 62 * ES, by = EY - 205 * ES;
  drawEdison(EX, EY, ES, { mood: shocked ? 'shock' : 'happy', arms: { l: [-48, -84], r: [60, -195] }, mouth: shocked ? 'o' : 'smile' });
  if (!out) bulbShape(bx, by - 34, 1.6, t < 0.4 ? t / 0.4 : 1);
  else { // broken socket
    ctx.fillStyle = '#9a8f7a'; ctx.fillRect(bx - 13, by - 34 + 22, 26, 18);
  }
  // Tesla with teacup
  const snap = t > 3.6;
  const TX = 960, TY = 650, TS = 1.35;
  drawTesla(TX, TY, TS, { mood: 'smirk', look: -1, arms: { l: snap ? [-70, -235] : [-30, -100], r: [26, -228] } });
  // teacup in right hand
  ctx.fillStyle = '#fff'; ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.beginPath(); ctx.roundRect(TX + 20 * TS, TY - 240 * TS, 24, 20, 4); ctx.fill(); ctx.stroke();
  if (t > 0.6 && t < 2.6) { // steam
    ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 3; for (let i = 0; i < 2; i++) { ctx.beginPath(); const sx = TX + 20 * TS + 8 + i * 9; ctx.moveTo(sx, TY - 240 * TS - 4); ctx.bezierCurveTo(sx + 8, TY - 240 * TS - 20, sx - 8, TY - 240 * TS - 30, sx + Math.sin(t * 4 + i) * 6, TY - 240 * TS - 44); ctx.stroke(); }
  }
  const handX = TX - 70 * TS, handY = TY - 235 * TS;
  if (t > 3.6 && t < 3.85) { glow(handX, handY, 60, 'rgba(140,220,255,0.9)'); caption('*tách*', handX, handY - 50, 30, '#fff', '#000', 1); }
  if (t > 3.8 && t < 4.15) { bolt(handX, handY, bx, by - 34, Math.floor(t * 30) + 3, { width: 7, depth: 7 }); flash((4.15 - t) * 1.2, '#cdeeff'); }
  shards(bx, by - 34, 4.0, t, 11);
  if (out) glow(bx, by - 30, 60, 'rgba(255,180,80,0.5)', clamp(4.4 - t));
  ctx.restore();
  // UI
  caption('New York, 1890', 40, 70, 34, '#fff', '#000', prog(t, 0.2, 0.8), { align: 'left', weight: 800 });
  bubble('Bóng đèn của ta... hoàn hảo! 💡', 470, 170, prog(t, 0.9, 1.15) * (t < 3.0 ? 1 : 0), 440, 250);
  bubble('Dòng một chiều? Lỗi thời rồi.', 900, 120, prog(t, 2.2, 2.45) * (t < 3.6 ? 1 : 0), 960, 230);
  if (t > 4.1) caption('...', 500, 200, 60, '#fff', '#000', prog(t, 4.1, 4.3), { pop: true });
  letterbox(); vignette(0.45);
}

function scene2(t) { // 5–10: Edison power-up
  const lt = t - 5;
  ctx.save(); camShake(t, lt > 1 ? 4 + lt * 3 : 2);
  const zoom = 1.0 + 0.08 * easeInOut(prog(lt, 0, 5));
  ctx.translate(W / 2, H / 2); ctx.scale(zoom, zoom); ctx.translate(-W / 2, -H / 2);
  // dramatic bg
  const g = ctx.createRadialGradient(640, 330, 50, 640, 360, 800); g.addColorStop(0, '#5c2a08'); g.addColorStop(1, '#120404');
  ctx.fillStyle = g; ctx.fillRect(-60, -60, W + 120, H + 120);
  speedLines(640, 330, t, 'rgba(255,200,90,0.9)', 80, 0.25 + 0.4 * prog(lt, 1, 3), 220);
  const pk = prog(lt, 1.0, 3.0);
  // ground cracks + floating rocks
  const r = rng(5);
  for (let i = 0; i < 18; i++) { const rx = r() * W, ry = 700 - (lt > 1.5 ? (lt - 1.5) * (40 + r() * 120) : 0) - r() * 20, rs = 6 + r() * 18; ctx.fillStyle = '#4a2c1a'; ctx.beginPath(); ctx.moveTo(rx, ry - rs); ctx.lineTo(rx + rs, ry); ctx.lineTo(rx, ry + rs * 0.8); ctx.lineTo(rx - rs * 0.9, ry); ctx.closePath(); ctx.fill(); }
  aura(640, 900, 760, t, ['rgba(255,255,210,1)', 'rgba(255,170,30,0.9)'], 0.25 + 0.95 * pk);
  // orbiting bulbs
  const nb = 12;
  for (let i = 0; i < nb; i++) {
    const appear = prog(lt, 1.5 + i * 0.1, 1.8 + i * 0.1); if (appear <= 0) continue;
    const a = t * 1.6 + i / nb * Math.PI * 2; const rx = 430, ry = 120;
    const bx = 640 + Math.cos(a) * rx, by = 330 + Math.sin(a) * ry;
    const front = Math.sin(a) > 0;
    if (!front) bulbShape(bx, by, 1.4 * appear, appear);
    bulbs2.push([bx, by, appear, front]);
  }
  const hairUp = easeOut(prog(lt, 1.0, 2.2));
  drawEdison(640, 1000, 3.3, { mood: lt < 1 ? 'angry' : 'angry', glowK: prog(lt, 0.6, 1.4), hairUp, shirtless: lt > 2.6, arms: { l: [-75, -100], r: [75, -100] } });
  for (const [bx, by, ap, front] of bulbs2) if (front) bulbShape(bx, by, 1.4 * ap, ap);
  bulbs2.length = 0;
  // shirt rip
  shards(640, 600, 7.6, t, 77, '#30364a', 30, 700);
  ctx.restore();
  caption('GRRRRR...', 300, 120, 56, '#ffe9a0', '#3a1500', prog(lt, 0.3, 0.6) * (lt < 2.2 ? 1 : 0), { pop: true, rot: -0.12 });
  caption('DÒNG ĐIỆN MỘT CHIỀU!!!', 640, 110, 74, '#ffd23a', '#3a1500', prog(lt, 2.6, 2.9), { pop: true, glowC: '#ff9a00' });
  caption('— DC MODE —', 640, 610, 40, '#fff', '#3a1500', prog(lt, 3.0, 3.3), { pop: true });
  flash(prog(t, 9.6, 10.0), '#fff6d8');
  letterbox(); vignette(0.6);
}
const bulbs2 = [];

function scene3(t) { // 10–15: Tesla rises over night city with coils
  const lt = t - 10;
  ctx.save(); camShake(t, 3 + prog(lt, 1, 3) * 6);
  bgSky(t, 'night');
  skyline(640, '#0b1230', 0.35, 8);
  const coils = [[180, 0.0], [1100, 0.3], [420, 0.6], [880, 0.8]];
  const tops = [];
  for (const [cx, d] of coils) { const k = easeOut(prog(lt, 0.3 + d, 1.4 + d)); const tp = teslaCoil(cx, 720, 230, k); if (tp && k > 0.9) tops.push(tp); }
  skyline(720, '#060a1c', 0.2, 13);
  const rise = easeInOut(prog(lt, 0.8, 3.2));
  const TX = 640, TY = lerp(900, 560, rise);
  const headY = TY - 250 * 1.5;
  aura(TX, TY, 520, t, ['rgba(220,250,255,1)', 'rgba(60,150,255,0.9)'], 0.3 + 0.8 * rise);
  // arcs from coil tops to Tesla's hands
  const hands = [[TX - 95 * 1.5 * 0 - 110, TY - 290], [TX + 110, TY - 290]];
  tops.forEach((tp, i) => { if (Math.floor(t * 15 + i) % 3 !== 0) bolt(tp[0], tp[1], hands[i % 2][0], hands[i % 2][1], Math.floor(t * 15) * 7 + i, { width: 3.5, depth: 6, color: '#79c8ff' }); });
  drawTesla(TX, TY, 1.5, { mood: 'angry', glowK: prog(lt, 1.8, 2.6), arms: { l: [-73, -193], r: [73, -193] } });
  ctx.restore();
  caption('Hừ. Vậy thì...', 640, 120, 46, '#fff', '#000', prog(lt, 0.4, 0.7) * (lt < 2.4 ? 1 : 0), { pop: true });
  caption('DÒNG ĐIỆN XOAY CHIỀU!!!', 640, 110, 74, '#bff0ff', '#001a3a', prog(lt, 2.6, 2.9), { pop: true, glowC: '#3cb8ff' });
  caption('— AC MODE —', 640, 660, 40, '#fff', '#001a3a', prog(lt, 3.0, 3.3), { pop: true });
  flash(1 - prog(lt, 0, 0.5), '#fff6d8');
  letterbox(); vignette(0.55);
}

function scene4(t) { // 15–23: sky clash
  const lt = t - 15;
  const push = Math.sin(lt * 1.7) * 160 * prog(lt, 1, 2) + (lt > 6.5 ? 0 : 0);
  ctx.save(); camShake(t, lt < 1.2 ? 2 : 8 + 6 * prog(lt, 6, 7.5));
  bgSky(t * 3, 'storm');
  wardenclyffe(1040, 760, 1, 'rgba(10,5,25,0.9)');
  skyline(740, '#140a22', 0.1, 21);
  const enter = easeOut(prog(lt, 0, 1.0));
  const EX = lerp(-200, 230, enter), EY = 560 + Math.sin(t * 2) * 10;
  const TX = lerp(1480, 1050, enter), TY = 540 + Math.cos(t * 2) * 10;
  aura(EX, EY, 330, t, ['rgba(255,255,210,1)', 'rgba(255,170,30,0.9)'], 0.9);
  aura(TX, TY, 360, t, ['rgba(220,250,255,1)', 'rgba(60,150,255,0.9)'], 0.9);
  drawEdison(EX, EY, 1.25, { mood: 'angry', glowK: 1, hairUp: 1, shirtless: true, arms: { l: [62, -150], r: [70, -140] } });
  drawTesla(TX, TY, 1.2, { mood: 'angry', glowK: 1, arms: { l: [-68, -205], r: [-62, -195] } });
  const eh = [EX + 72 * 1.25, EY - 145 * 1.25], th = [TX - 66 * 1.2, TY - 200 * 1.2];
  const cx = 640 + push, cy = 340 + Math.sin(lt * 2.3) * 30;
  const beamOn = prog(lt, 1.0, 1.3);
  if (beamOn > 0) {
    const bx = lerp(eh[0], cx, beamOn), by = lerp(eh[1], cy, beamOn);
    // golden beam (thick)
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
    for (const [w, c] of [[70, 'rgba(255,140,0,0.25)'], [40, 'rgba(255,190,40,0.55)'], [18, 'rgba(255,240,180,1)']]) {
      ctx.strokeStyle = c; ctx.lineWidth = w + Math.sin(t * 50) * 4; ctx.beginPath(); ctx.moveTo(eh[0], eh[1]); ctx.lineTo(bx, by); ctx.stroke();
    }
    ctx.restore();
    const tx = lerp(th[0], cx, beamOn), ty = lerp(th[1], cy, beamOn);
    for (let i = 0; i < 4; i++) bolt(th[0], th[1], tx, ty + (i - 1.5) * 6, Math.floor(t * 20) * 5 + i, { width: 6, depth: 7, color: '#6cc6ff', jag: 0.22 });
    if (beamOn >= 1) {
      glow(cx, cy, 170 + Math.sin(t * 40) * 20, 'rgba(255,255,255,0.95)');
      glow(cx, cy, 300, 'rgba(200,160,255,0.5)');
      const r = rng(Math.floor(t * 30));
      for (let i = 0; i < 14; i++) { const a = r() * Math.PI * 2, L = 80 + r() * 220; bolt(cx, cy, cx + Math.cos(a) * L, cy + Math.sin(a) * L, Math.floor(t * 30) * 11 + i, { width: 2, depth: 4, color: r() < .5 ? '#ffd24a' : '#79c8ff', branches: false }); }
      for (let k = 0; k < 6; k++) shockwave(cx, cy, 16.3 + k * 1.1, t, 'rgba(255,255,255,0.8)', 500, 0.9);
    }
  }
  ctx.restore();
  caption('ĐẤU SÚNG… À NHẦM, ĐẤU ĐIỆN!', 640, 90, 44, '#fff', '#000', prog(lt, 1.6, 1.9) * (lt < 3.6 ? 1 : 0), { pop: true });
  caption('Bóng đèn của ta thắp sáng cả thế giới!', 330, 640, 30, '#ffe9a0', '#000', prog(lt, 3.8, 4.0) * (lt < 5.2 ? 1 : 0), { pop: true });
  caption('Còn ta sẽ truyền điện không dây cho cả thế giới!', 900, 640, 30, '#bff0ff', '#000', prog(lt, 5.3, 5.5) * (lt < 6.6 ? 1 : 0), { pop: true });
  caption('HAAAAAAA!!!', 640, 110, 90, '#fff', '#000', prog(lt, 6.7, 6.9), { pop: true, glowC: '#fff' });
  flash(prog(t, 22.4, 23.0) + (1 - prog(lt, 0, 0.35)), '#ffffff');
  letterbox(); vignette(0.5);
}

function scene5(t) { // 23–31: space battle + world lights
  const lt = t - 23;
  ctx.save(); camShake(t, lt > 5.3 && lt < 6.8 ? 14 : 2);
  bgSpace(t);
  const lights = prog(lt, 6.4, 8.0);
  earth(640, 1230, 820, lights);
  // comets
  const trail = (fx, col, col2) => { for (let k = 14; k >= 0; k--) { const [x, y] = fx(t - k * 0.025); glow(x, y, 90 - k * 4, col2, 0.6 * (1 - k / 15)); } const [x, y] = fx(t); glow(x, y, 130, col, 1); glow(x, y, 40, '#fff', 1); return [x, y]; };
  let pe, pt;
  const orbitE = tt => { const l = tt - 23; if (l < 4.3) { const a = l * 2.3; return [640 + Math.cos(a) * 420, 300 + Math.sin(a * 1.3) * 160]; } const k = easeIn(prog(l, 4.3, 5.3)); const a = 4.3 * 2.3; return [lerp(640 + Math.cos(a) * 420, 640, k), lerp(300 + Math.sin(a * 1.3) * 160, 300, k)]; };
  const orbitT = tt => { const l = tt - 23; if (l < 4.3) { const a = l * 2.3 + Math.PI; return [640 + Math.cos(a) * 420, 300 + Math.sin(a * 1.3 + 1) * 160]; } const k = easeIn(prog(l, 4.3, 5.3)); const a = 4.3 * 2.3 + Math.PI; return [lerp(640 + Math.cos(a) * 420, 640, k), lerp(300 + Math.sin(a * 1.3 + 1) * 160, 300, k)]; };
  if (lt < 5.3) {
    pe = trail(orbitE, 'rgba(255,200,60,1)', 'rgba(255,150,20,1)');
    pt = trail(orbitT, 'rgba(120,200,255,1)', 'rgba(40,120,255,1)');
    // mini faces in comets (small characters)
    drawEdison(pe[0], pe[1] + 75, 0.5, { mood: 'angry', glowK: 1, hairUp: 1, shirtless: true });
    drawTesla(pt[0], pt[1] + 80, 0.46, { mood: 'angry', glowK: 1 });
    if (Math.floor(lt * 3) % 2 === 0 && lt > 0.8) bolt(pe[0], pe[1], pt[0], pt[1], Math.floor(t * 20), { width: 3, depth: 6, color: '#c9a0ff' });
  }
  // big moon-sized bulb + tesla coil in space at clash? keep: shockwave
  if (lt >= 5.3) {
    const k = prog(lt, 5.3, 6.6);
    glow(640, 300, 200 + 900 * easeOut(k), 'rgba(255,255,255,1)', 1 - k * 0.6);
    shockwave(640, 300, 28.3, t, 'rgba(255,220,150,1)', 1400, 1.4);
    shockwave(640, 300, 28.5, t, 'rgba(140,200,255,1)', 1400, 1.6);
    shards(640, 300, 28.3, t, 909, '#fff1b0', 60, 900);
  }
  ctx.restore();
  caption('Trận chiến lan ra… vũ trụ!', 640, 90, 44, '#fff', '#000', prog(lt, 0.4, 0.7) * (lt < 3.2 ? 1 : 0), { pop: true });
  caption('…và cả thế giới bừng sáng ✨', 640, 120, 48, '#ffe9a0', '#000', prog(lt, 6.8, 7.2), { glowC: '#ffb000' });
  flash(prog(lt, 5.25, 5.4) * (1 - prog(lt, 5.6, 6.6)), '#fff');
  flash(prog(t, 30.6, 31.0), '#fff');
  letterbox(); vignette(0.4);
}

function scene6(t) { // 31–38: twist — Menlo Park, a bulb finally lights
  const lt = t - 31;
  // dark room
  ctx.fillStyle = '#120c08'; ctx.fillRect(0, 0, W, H);
  const flick = lt < 1.6 ? 0 : lt < 2.6 ? (Math.sin(lt * 37) > 0.3 ? 0.5 : 0.05) * (0.5 + noise1(lt * 20)) : clamp((lt - 2.6) * 2);
  const BX = 700, BY = 330;
  // warm light fills room
  glow(BX, BY, 1000, 'rgba(255,180,90,0.7)', flick);
  // desk & items
  ctx.fillStyle = '#2b1a10'; ctx.fillRect(330, 470, 760, 26); ctx.fillRect(360, 496, 22, 200); ctx.fillRect(1040, 496, 22, 200);
  ctx.fillStyle = '#3a3a3a'; ctx.fillRect(900, 420, 90, 50); ctx.fillStyle = '#b87333'; ctx.fillRect(915, 408, 14, 12); ctx.fillRect(960, 408, 14, 12);
  ctx.strokeStyle = '#b87333'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(922, 408); ctx.bezierCurveTo(860, 340, 760, 420, BX, BY + 40); ctx.stroke();
  ctx.fillStyle = '#6b5a40'; ctx.fillRect(BX - 30, 455, 60, 15); ctx.fillStyle = '#555'; ctx.fillRect(BX - 4, BY + 40, 8, 415 - BY);
  // papers
  ctx.fillStyle = '#e8dcc0'; ctx.save(); ctx.translate(470, 462); ctx.rotate(-0.1); ctx.fillRect(0, 0, 120, 10); ctx.restore();
  // edison
  const happy = lt > 3.0;
  drawEdison(450, 720, 1.9, { mood: happy ? 'happy' : 'calm', arms: { l: [-48, -84], r: [74, -150] }, mouth: happy ? 'smile' : 'smile' });
  bulbShape(BX, BY, 2.4, flick);
  // darkness overlay
  flash(0.7 * (1 - flick), '#05030a');
  if (flick > 0) glow(BX, BY, 260, 'rgba(255,230,160,0.8)', flick);
  caption('Menlo Park, 1879', 40, 70, 34, '#fff', '#000', prog(lt, 0.6, 1.2), { align: 'left', weight: 800 });
  bubble('Được rồi!!! 💡', 330, 220, prog(lt, 3.2, 3.45), 400, 300);
  caption('Hóa ra… tất cả chỉ là giấc mơ lúc chờ bóng đèn sáng 😄', 640, 640, 30, '#fff', '#000', prog(lt, 4.0, 4.4) * (lt < 5.9 ? 1 : 0));
  flash(1 - prog(lt, 0, 0.9), '#fff');
  // end card
  const ek = prog(lt, 5.9, 6.3);
  if (ek > 0) {
    flash(ek, '#07070d');
    caption('TESLA ⚡ vs 💡 EDISON', 640, 330, 72, '#fff', null, ek, { glowC: '#8fd0ff' });
    caption('Ai thắng? Bình luận nhé 👇', 640, 420, 36, '#ffd23a', null, ek);
  }
  letterbox(); vignette(0.5);
}

function render(frame) {
  const t = frame / FPS;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, W, H);
  if (t < 5) scene1(t); else if (t < 10) scene2(t); else if (t < 15) scene3(t); else if (t < 23) scene4(t); else if (t < 31) scene5(t); else scene6(t);
}
window.render = render; window.TOTAL = DURATION * FPS;
