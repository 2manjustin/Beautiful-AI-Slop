import * as T from './three.module.js';
export { T };
export const W = 1920, H = 1080, FPS = 24;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = (t, a, b) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
export const lerp = (a, b, k) => a + (b - a) * k;
export const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
export const mat = (color, o = {}) => new T.MeshPhysicalMaterial({ color, roughness: .42, metalness: .0, clearcoat: .55, clearcoatRoughness: .28, envMapIntensity: .55, ...o });
export function rbox(w, h, d, color, r = .05, o) {
  r = Math.min(r, w / 2.01, h / 2.01, d / 2.01);
  const s = new T.Shape(), x = w / 2 - r, y = h / 2 - r;
  s.moveTo(-x, -y); s.lineTo(x, -y); s.lineTo(x, y); s.lineTo(-x, y); s.closePath();
  const g = new T.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelSize: r, bevelThickness: r, bevelSegments: 7 });
  g.translate(0, 0, -(d / 2 - r));
  return shade(new T.Mesh(g, color.isMaterial ? color : mat(color, o)));
}
const shade = m => { m.castShadow = m.receiveShadow = true; return m; };
export const box = (w, h, d, c, o) => shade(new T.Mesh(new T.BoxGeometry(w, h, d), c.isMaterial ? c : mat(c, o)));
export const cyl = (r1, r2, h, c, o) => shade(new T.Mesh(new T.CylinderGeometry(r1, r2, h, 28), mat(c, o)));
export const ball = (r, c, o) => shade(new T.Mesh(new T.SphereGeometry(r, 24, 16), mat(c, o)));
export const at = (m, x, y, z, ry = 0) => { m.position.set(x, y, z); m.rotation.y = ry; return m; };
const at0 = (m, x, y, z) => m.position.set(x, y, z);
export const group = (...c) => { const g = new T.Group(); c.forEach(m => g.add(m)); return g; };
// textured plane drawn with a 2D-canvas callback draw(ctx,w,h); call mesh.redraw(fn) to change it
export function panel(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = Math.round(1024 * h / w);
  const x = c.getContext('2d'), tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
  const M = o.glow ? new T.MeshBasicMaterial({ map: tex, side: 2 }) : new T.MeshStandardMaterial({ map: tex, transparent: true, side: 2, roughness: .7 });
  const m = new T.Mesh(new T.PlaneGeometry(w, h), M);
  m.redraw = f => { x.clearRect(0, 0, c.width, c.height); f(x, c.width, c.height); tex.needsUpdate = true; };
  m.redraw(draw); return m;
}
const SK = '#f3c6a0';
const LOOK = {
  LEO: { top: '#2468cf', hair: '#1b1a1c', style: 'messy', legs: '#2b2f3a' },
  MOM: { top: '#f3efe6', hair: '#17161a', style: 'bun', legs: '#2b2b33', apron: '#b81f24' },
  NAINAI: { top: '#4c8a57', hair: '#a9aaae', style: 'curly', legs: '#5a4a44', glasses: 1, scale: .86 },
  WHITFIELD: { top: '#7a5534', hair: '#f1f1ee', style: 'neat', legs: '#4a3a2c', stache: 1, bow: 1 },
  GARY: { top: '#97773f', hair: '#46301f', style: 'bald', legs: '#75593a', coat: 1 },
  COOK: { top: '#f7f7f5', hair: '#1c1b1d', style: 'hat', legs: '#444' },
};
// extras: char('X', {top:'#hex', hair:'#hex', style:'neat|bun|messy|curly'})
export function char(name, over = {}) {
  const L = { top: '#6b7f5a', hair: '#3a2618', style: 'neat', legs: '#3a3d48', ...(LOOK[name] || {}), ...over };
  const root = new T.Group(), body = new T.Group(); root.add(body);
  const torso = at(rbox(.86, .82, .46, L.top, .07), 0, 1.2, 0); body.add(torso);
  if (name === 'LEO') {
    body.add(at(box(.2, .78, .02, '#fafafa'), 0, 1.2, .232));
    for (const s of [-1, 1]) { body.add(at(box(.025, .78, .03, '#e8b93a'), s * .115, 1.2, .235)); body.add(at(box(.025, .78, .03, '#fff'), s * .145, 1.2, .234)); body.add(at(box(.17, .15, .02, '#1d59b5'), s * .28, 1.33, .235)); }
  }
  if (L.apron) { body.add(at(rbox(.66, .95, .06, L.apron, .025), 0, .98, .25)); for (const s of [-1, 1]) body.add(at(box(.07, .3, .03, L.apron), s * .24, 1.5, .235)); }
  if (name === 'NAINAI') for (let i = 0; i < 4; i++) body.add(at(ball(.025, '#f5e6b8'), 0, .95 + i * .16, .24));
  if (L.coat) { body.add(at(box(.2, .3, .02, '#efe6d2'), 0, 1.46, .232)); for (const s of [-1, 1]) { const l = at(rbox(.17, .36, .05, '#86683a', .02), s * .15, 1.42, .245); l.rotation.z = s * .3; body.add(l); body.add(at(rbox(.22, .05, .03, '#86683a', .012), s * .25, 1.0, .24)); } for (let i = 0; i < 3; i++) body.add(at(ball(.026, '#5a4326'), 0, .9 + i * .14, .235)); body.add(at(rbox(.9, .42, .5, L.top, .06), 0, .74, 0)); }
  if (L.bow) { body.add(at(box(.24, .5, .02, '#fff'), 0, 1.36, .233)); body.add(at(rbox(.26, .1, .06, '#a3242b', .03), 0, 1.53, .26)); }
  const head = new T.Group(); head.position.set(0, 1.66, 0); body.add(head);
  head.add(at(rbox(.64, .6, .58, SK, .13), 0, .3, 0));
  const face = panel(.6, .56, () => { }); at(face, 0, .3, .294); face.material.roughness = .45; head.add(face);
  const hm = mat(L.hair, { roughness: .3 }), hb = (w, h, d, x, y, z, r = .08) => head.add(at(rbox(w, h, d, hm, r), x, y, z));
  if (L.style === 'bald') { for (const s of [-1, 1]) hb(.07, .26, .34, s * .335, .34, -.08, .034); hb(.56, .24, .07, 0, .33, -.29, .034); }
  else if (L.style === 'hat') { head.add(at(cyl(.36, .33, .2, '#fff'), 0, .68, 0)); for (let i = 0; i < 7; i++) head.add(at(ball(.17, '#fff'), Math.cos(i * .9) * .22, .84, Math.sin(i * .9) * .22)); }
  else {
    hb(.7, .2, .66, 0, .6, -.02); hb(.7, .52, .2, 0, .4, -.26); hb(.1, .3, .4, -.33, .46, -.1, .04); hb(.1, .3, .4, .33, .46, -.1, .04);
    if (L.style === 'messy') for (let i = 0; i < 13; i++) { const m = at(ball(.12 + (i % 3) * .025, hm.color), -.3 + (i % 5) * .15, .62 + (i % 2) * .07, .27 - Math.floor(i / 5) * .25); m.scale.y = .8; head.add(m); }
    if (L.style === 'curly') for (let i = 0; i < 22; i++) head.add(at(ball(.12, hm.color), -.32 + (i % 6) * .13, .62 + (i % 3) * .05, .24 - Math.floor(i / 6) * .17));
    if (L.style === 'bun') { head.add(at(ball(.19, hm.color), 0, .34, -.42)); hb(.7, .1, .12, 0, .56, .27, .04); }
  }
  if (L.glasses) for (const s of [-1, 1]) { const r = new T.Mesh(new T.TorusGeometry(.105, .014, 10, 28), mat('#3a2a20')); head.add(at(r, s * .14, .33, .32)); }
  if (L.stache) { for (const s of [-1, 1]) { const m = at(rbox(.17, .07, .05, hm, .025), s * .08, .185, .31); m.rotation.z = -s * .22; head.add(m); } }
  const arm = s => {
    const a = new T.Group(); a.position.set(s * .55, 1.52, 0); a.add(at(rbox(.25, .46, .28, L.top, .06), 0, -.16, 0));
    const e = new T.Group(); e.position.set(0, -.36, 0); a.add(e); e.add(at(rbox(.24, .38, .27, L.top, .06), 0, -.14, 0));
    if (name === 'LEO') { e.add(at(box(.25, .03, .28, '#e8b93a'), 0, -.27, 0)); }
    const hand = shade(new T.Mesh(new T.TorusGeometry(.078, .044, 14, 26, 4.7), mat(SK))); hand.rotation.set(Math.PI / 2, 0, -.8); hand.scale.z = 1.9; at0(hand, 0, -.42, .02); e.add(hand); a.elbow = e; a.hand = hand; body.add(a); return a;
  };
  const leg = s => { const g = new T.Group(); g.position.set(s * .22, .8, 0); g.add(at(rbox(.38, .8, .42, L.legs, .05), 0, -.38, 0)); body.add(g); return g; };
  const c = { name, root, body, head, armL: arm(1), armR: arm(-1), legL: leg(1), legR: leg(-1), eyes: 'open', mouth: 'smile', brow: 0, talking: false, seed: name.length * 1.7 + (over.seed || 0) };
  root.scale.setScalar(L.scale || 1);
  // arm pose: up = shoulder raise forward in radians (0 hang, 1.57 straight ahead, 2.8 overhead), bend = elbow, out = sideways
  c.arm = (side, up, bend = 0, out = 0) => { const a = side === 'L' ? c.armL : c.armR; a.rotation.set(-up, 0, (side === 'L' ? 1 : -1) * out); a.elbow.rotation.x = -bend; };
  c.sit = () => { c.seated = true; body.position.y = -.25; c.legL.rotation.x = c.legR.rotation.x = -1.5; c.arm('L', .75, .75); c.arm('R', .75, .75); return c; };
  c.walk = (t, speed = 8) => { const s = Math.sin(t * speed) * .55; c.legL.rotation.x = s; c.legR.rotation.x = -s; body.position.y = Math.abs(Math.cos(t * speed)) * .05; };
  c.look = (yaw, pitch = 0, roll = 0) => head.rotation.set(pitch, yaw, roll); // +yaw turns toward character's own +x (screen right when facing camera); +pitch = down
  c.put = (x, z, ry = 0, y = 0) => { root.position.set(x, y, z); root.rotation.y = ry; return c; };
  c.hold = (side, obj, x = 0, y = -.5, z = .12) => { (side === 'L' ? c.armL : c.armR).elbow.add(at(obj, x, y, z)); return obj; };
  let last = '';
  c.draw = t => {
    body.scale.y = 1 + Math.sin(t * 2.2 + c.seed) * .008;
    const bl = ((t + c.seed) % 3.3) < .12, ey = bl && c.eyes !== 'happy' ? 'closed' : c.eyes;
    const mo = c.talking ? ['open', 'o', 'flat', 'open', 'small'][Math.floor(t * 11 + c.seed) % 5] : c.mouth;
    const key = ey + mo + c.brow + c.sweat; if (key === last) return; last = key;
    face.redraw((x, w, h) => {
      x.lineCap = 'round'; x.fillStyle = x.strokeStyle = '#1d1512';
      for (const s of [-1, 1]) {
        const cx = w / 2 + s * 205, cy = h * .46;
        x.lineWidth = 24; x.beginPath();
        if (ey === 'closed') { x.moveTo(cx - 60, cy); x.quadraticCurveTo(cx, cy + 40, cx + 60, cy); x.stroke(); }
        else if (ey === 'happy') { x.moveTo(cx - 60, cy + 25); x.quadraticCurveTo(cx, cy - 55, cx + 60, cy + 25); x.stroke(); }
        else if (ey === 'tired') { x.fillStyle = '#fff'; x.beginPath(); x.ellipse(cx, cy + 8, 70, 52, 0, 0, 7); x.fill(); x.fillStyle = '#1d1512'; x.beginPath(); x.arc(cx, cy + 20, 32, 0, 7); x.fill(); x.fillStyle = '#d9a982'; x.beginPath(); x.ellipse(cx, cy - 22, 80, 44, 0, 0, 7); x.fill(); x.lineWidth = 12; x.beginPath(); x.moveTo(cx - 74, cy + 4); x.lineTo(cx + 74, cy + 4); x.stroke(); x.lineWidth = 8; x.strokeStyle = 'rgba(90,50,30,.5)'; x.beginPath(); x.arc(cx, cy + 40, 62, .5, 2.6); x.stroke(); x.strokeStyle = '#1d1512'; }
        else { const k = ey === 'wide' ? 1.35 : 1; x.ellipse(cx, cy, 46 * k, 70 * k, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(cx + 14, cy - 26, 17 * k, 0, 7); x.fill(); x.fillStyle = '#1d1512'; }
        x.lineWidth = 22; x.beginPath(); const by = cy - 125 - (ey === 'wide' ? 35 : 0); x.moveTo(cx - 65, by + s * c.brow * 30); x.lineTo(cx + 65, by - s * c.brow * 30); x.stroke(); // brow>0 determined, <0 worried
      }
      const mx = w / 2, my = h * .76; x.lineWidth = 20; x.beginPath();
      if (mo === 'smile') { x.moveTo(mx - 80, my - 10); x.quadraticCurveTo(mx, my + 60, mx + 80, my - 10); x.stroke(); }
      else if (mo === 'sad') { x.moveTo(mx - 70, my + 30); x.quadraticCurveTo(mx, my - 35, mx + 70, my + 30); x.stroke(); }
      else if (mo === 'flat') { x.moveTo(mx - 60, my + 10); x.lineTo(mx + 60, my + 10); x.stroke(); }
      else if (mo === 'grin' || mo === 'open') { const g = mo === 'grin' ? 130 : 78; x.moveTo(mx - g, my - 25); x.quadraticCurveTo(mx, my - 5, mx + g, my - 25); x.quadraticCurveTo(mx, my + 170 * g / 130, mx - g, my - 25); x.fillStyle = '#7a1f22'; x.fill(); x.fillStyle = '#fff'; x.fillRect(mx - g * .7, my - 14, g * 1.4, 22); }
      else { x.ellipse(mx, my + 10, mo === 'o' ? 42 : 34, mo === 'o' ? 52 : 18, 0, 0, 7); x.fillStyle = '#7a1f22'; x.fill(); }
      x.fillStyle = 'rgba(240,120,100,.22)'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(mx + s * 330, h * .64, 70, 42, 0, 0, 7); x.fill(); }
      if (c.sweat) { x.fillStyle = '#7fd4ff'; for (const p of [[860, 250], [130, 330]]) { x.beginPath(); x.arc(p[0], p[1], 32, 0, 7); x.fill(); x.beginPath(); x.moveTo(p[0] - 28, p[1] - 14); x.lineTo(p[0], p[1] - 80); x.lineTo(p[0] + 28, p[1] - 14); x.fill(); } }
    });
  };
  return c;
}
// ---------- props ----------
export const teapot = () => { const g = group(at(ball(.13, '#f7f4ec'), 0, .12, 0), at(cyl(.06, .08, .04, '#f7f4ec'), 0, .25, 0), at(ball(.025, '#c33'), 0, .285, 0)); const s = at(cyl(.02, .035, .16, '#f7f4ec'), .16, .15, 0); s.rotation.z = -.8; const h = new T.Mesh(new T.TorusGeometry(.07, .014, 8, 20), mat('#f7f4ec')); g.add(s, at(h, -.15, .13, 0)); return g; };
export const cup = () => at(cyl(.05, .04, .08, '#f7f4ec'), 0, .04, 0);
export const dumplings = () => { const g = group(at(cyl(.24, .18, .035, '#f7f4ec'), 0, .02, 0)); for (let i = 0; i < 6; i++) { const d = at(ball(.065, '#f6e6c4'), Math.cos(i * 1.05) * .12, .07, Math.sin(i * 1.05) * .12); d.scale.y = .75; g.add(d); } return g; };
export const tray = () => group(at(cyl(.32, .3, .025, '#6b3b22'), 0, 0, 0), at(dumplings(), 0, .015, 0));
export const pitcher = () => { const g = group(at(cyl(.1, .13, .32, '#c9d2da', { metalness: .85, roughness: .22 }), 0, .16, 0)); g.add(at(new T.Mesh(new T.TorusGeometry(.08, .016, 8, 20), mat('#c9d2da', { metalness: .8 })), -.16, .17, 0)); return g; };
export const book = (c = '#d9822b', label = 'SAT') => { const g = group(rbox(.42, .09, .55, c, .015)); const p = panel(.36, .3, (x, w, h) => { x.fillStyle = '#fff'; x.font = 'bold 380px Arial'; x.textAlign = 'center'; x.fillText(label, w / 2, h * .65); }); p.rotation.x = -Math.PI / 2; p.position.y = .048; g.add(p); return g; };
export const paperBall = (r = .08) => shade(new T.Mesh(new T.IcosahedronGeometry(r, 0), mat('#f5f3ec', { flatShading: true, roughness: .9 })));
export const card = (txt, w = .3, h = .2) => panel(w, h, (x, cw, ch) => { x.fillStyle = '#fffdf2'; x.fillRect(0, 0, cw, ch); x.strokeStyle = '#2468cf'; x.lineWidth = 24; x.strokeRect(12, 12, cw - 24, ch - 24); x.fillStyle = '#222'; x.font = `bold ${Math.min(170, 1500 / txt.length)}px Arial`; x.textAlign = 'center'; x.fillText(txt, cw / 2, ch * .56); });
export const phone = () => rbox(.14, .27, .025, '#15171c', .012);
// laptop: origin at keyboard centre, screen faces local +z. .screen.redraw((ctx,w,h)=>..) changes the display; .light is the glow
export function laptop(draw) { const g = new T.Group(); g.add(at(rbox(.62, .03, .42, '#b9bfc7', .012), 0, .015, 0)); const lid = new T.Group(); lid.position.set(0, .03, -.2); lid.rotation.x = -.22; lid.add(at(rbox(.62, .42, .025, '#b9bfc7', .012), 0, .21, 0)); g.screen = at(panel(.57, .37, draw || ((x, w, h) => { x.fillStyle = '#eaf3ff'; x.fillRect(0, 0, w, h); }), { glow: 1 }), 0, .21, .016); lid.add(g.screen); g.add(lid); g.light = new T.PointLight('#9cc8ff', .3, 2.5); g.light.position.set(0, .35, .35); g.add(g.light); return g; }
export const pennant = () => panel(1.5, .75, (x, w, h) => { x.fillStyle = '#14295c'; x.beginPath(); x.moveTo(30, 10); x.lineTo(w - 10, h / 2); x.lineTo(30, h - 10); x.fill(); x.fillStyle = '#f5f5f0'; x.fillRect(0, 0, 34, h); x.font = 'bold 190px Georgia'; x.fillText('YALE', 130, h / 2 + 66); });
export const photo = () => panel(.5, .38, (x, w, h) => { x.fillStyle = '#f4ead2'; x.fillRect(0, 0, w, h); x.fillStyle = '#d9b27a'; x.fillRect(50, 50, w - 100, h - 100); x.fillStyle = '#8a3b24'; x.fillRect(180, 260, w - 360, h - 310); x.fillStyle = '#f3dfae'; x.fillRect(150, 180, w - 300, 110); x.fillStyle = '#8a1d1d'; x.font = 'bold 84px Georgia'; x.textAlign = 'center'; x.fillText('GRAND OPENING', w / 2, 262, 660); x.fillStyle = '#f9e3a0'; x.fillRect(260, 370, 170, 150); x.fillRect(w - 430, 370, 170, 150); x.fillStyle = '#4a2413'; x.fillRect(w / 2 - 60, 350, 120, 380); });
export const lantern = (r = .3) => { const b = ball(r, '#e2231a', { emissive: '#ff3a16', emissiveIntensity: .95 }); b.scale.y = .82; b.castShadow = false; const g = group(b, at(cyl(r * .5, r * .5, .07, '#e0b040'), 0, r * .8, 0), at(cyl(r * .5, r * .5, .07, '#e0b040'), 0, -r * .8, 0), at(cyl(r * .3, r * .35, .26, '#e8b93a', { emissive: '#a86a10', emissiveIntensity: .5 }), 0, -r * .8 - .16, 0), at(cyl(.008, .008, 1.2, '#321'), 0, r + .6, 0)); g.glow = b.material; return g; };
export const chair = () => { const g = group(at(rbox(.55, .08, .55, '#5a2f1c', .02), 0, .5, 0), at(rbox(.55, .6, .07, '#5a2f1c', .02), 0, .85, -.25)); for (const a of [-1, 1]) for (const b of [-1, 1]) g.add(at(box(.06, .5, .06, '#4a2415'), a * .22, .25, b * .22)); return g; };
export const roundTable = (set = true) => { const g = group(at(cyl(.75, .75, .06, '#8a5232'), 0, .8, 0), at(cyl(.07, .1, .8, '#3d2013'), 0, .4, 0), at(cyl(.38, .42, .05, '#3d2013'), 0, .03, 0)); if (set) { g.add(at(teapot(), 0, .83, 0)); for (let i = 0; i < 3; i++) g.add(at(group(cup()), Math.cos(i * 2.1) * .45, .83, Math.sin(i * 2.1) * .45)); } return g; };
// confetti/napkins: const c=confetti(w,80); c.update(secondsSinceLaunch)
export function confetti(w, n = 80, colors = ['#fff', '#f7f1e2', '#ffd95a', '#5ee7ff', '#ff6a4d'], origin = [0, 1.9, -3]) { const ms = []; for (let i = 0; i < n; i++) { const m = new T.Mesh(new T.PlaneGeometry(.13, .13), new T.MeshStandardMaterial({ color: colors[i % colors.length], side: 2 })); m.visible = false; w.scene.add(m); ms.push(m); } const R = (i, k) => ((Math.sin(i * 127.1 + k * 311.7) * 43758.5) % 1 + 1) % 1; return { update(t) { ms.forEach((m, i) => { m.visible = t > 0; const vx = (R(i, 1) - .5) * 3.2, vz = (R(i, 2) - .3) * 2.6, vy = 2 + R(i, 3) * 2; m.position.set(origin[0] + vx * Math.min(t, 1.2) + Math.sin(t * 3 + i) * .12, Math.max(.02, origin[1] + vy * t * Math.exp(-t * .9) - .42 * t * t * .6), origin[2] + vz * Math.min(t, 1.2)); m.rotation.set(t * 4 + i, t * 3 + i * 2, i); }); } }; }
export function steam(w, x, y, z, n = 6) { const ms = []; for (let i = 0; i < n; i++) { const m = new T.Mesh(new T.SphereGeometry(.09, 12, 8), new T.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: .1, depthWrite: false })); w.scene.add(m); ms.push(m); } w.tick.push(t => ms.forEach((m, i) => { const k = (t * .4 + i / n) % 1; m.position.set(x + Math.sin(k * 5 + i) * .07, y + k * .7, z); m.scale.setScalar(.5 + k * 1.6); m.material.opacity = .13 * Math.sin(k * 3.14); })); }
// ---------- world ----------
// set: 'restaurant' | 'gym'; night dims everything but one lantern; chairsUp stacks chairs on tables; tables:false removes floor tables
export function world({ set = 'restaurant', night = false, chairsUp = false, tables = true, pennantOn = true } = {}) {
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(38, W / H, .05, 60), w = { scene, cam, chars: [], tick: [], huds: [], lanterns: [], flash: 0, fade: 0 };
  w.add = o => { if (o.root) { w.chars.push(o); scene.add(o.root); } else scene.add(o); return o; };
  w.shot = (pos, look, fov = 38) => { cam.position.set(...pos); cam.lookAt(...look); if (cam.fov !== fov) { cam.fov = fov; cam.updateProjectionMatrix(); } };
  const gym = set === 'gym'; scene.background = new T.Color(gym ? '#8fa3b5' : night ? '#0d0a12' : '#3a1d12');
  scene.fog = new T.Fog(scene.background, 9, 26);
  w.hemi = new T.HemisphereLight(gym ? '#eaf2ff' : night ? '#4a5a90' : '#ffe2bd', gym ? '#8a6a40' : '#5a2a18', gym ? 1.7 : night ? .9 : 2.1); scene.add(w.hemi);
  const k = w.key = new T.DirectionalLight(gym ? '#fff' : night ? '#8ea6e0' : '#ffd9a6', gym ? 2 : night ? .5 : 2.1); k.position.set(-3, 6, 5); k.target.position.set(0, .8, -2.5); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); Object.assign(k.shadow.camera, { left: -8, right: 8, top: 7, bottom: -6, near: .1, far: 25 }); k.shadow.bias = -.0006; k.shadow.normalBias = .02; k.shadow.radius = 5; scene.add(k, k.target);
  if (gym) {
    scene.add(at(box(24, .1, 24, '#c98f4e', { roughness: .25 }), 0, -.05, -4), at(box(24, 8, .2, '#dfe4e8'), 0, 4, -12), at(box(24, 1.2, .25, '#14295c'), 0, 1.4, -11.95));
    w.desk = (x, z) => { const g = at(group(at(rbox(.95, .06, .6, '#c9a36b', .02), 0, .84, 0), at(box(.06, .84, .5, '#777'), -.42, .42, 0), at(box(.06, .84, .5, '#777'), .42, .42, 0)), x, 0, z); const p = panel(.34, .44, (c, a, b) => { c.fillStyle = '#fff'; c.fillRect(0, 0, a, b); c.fillStyle = '#456'; for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) { c.beginPath(); c.arc(300 + j * 170, 160 + i * 125, 38, 0, 7); (i + j * 3) % 4 ? c.stroke() : c.fill(); } }); p.rotation.x = -Math.PI / 2; p.position.y = .875; g.add(p); scene.add(g); return g; };
    const hands = group(at(box(.05, .55, .03, '#111'), 0, .22, .05)), hour = group(at(box(.06, .38, .03, '#111'), 0, .15, .05)), cl = at(group(new T.Mesh(new T.CylinderGeometry(.95, .95, .1, 40), mat('#222')), at(hands, 0, 0, 0), hour), 0, 4.4, -11.8); cl.children[0].rotation.x = Math.PI / 2; const f = new T.Mesh(new T.CircleGeometry(.85, 40), new T.MeshBasicMaterial({ color: '#fff' })); f.position.z = .06; cl.add(f); hands.position.z = hour.position.z = .05; hour.rotation.z = -1.9; scene.add(cl); w.clock = cl; w.tick.push(t => { hands.rotation.z = -Math.floor(t * 2) * .105; });
    return w;
  }
  const wood = '#6b3d22', wall = '#d9ad78';
  scene.add(at(box(24, .1, 22, '#8a5a3c', { roughness: .3 }), 0, -.05, 2), at(box(24, 4.2, .2, wall, { roughness: .8 }), 0, 2.1, -5.1), at(box(24, 1.15, .12, wood), 0, .57, -4.98), at(box(24, .1, 22, '#a88260', { roughness: .9 }), 0, 4.2, 2));
  for (const s of [-1, 1]) scene.add(at(box(.2, 4.2, 22, wall, { roughness: .8 }), s * 8, 2.1, 2));
  // booths along the back wall: centres x = -0 (hero), 3.9, -3.9. Bench faces camera (+z); table in front of it
  for (const bx of [0, 3.9]) { scene.add(at(rbox(2.7, .5, .75, '#9c1b1c', .07), bx, .27, -4.35), at(rbox(2.7, .95, .28, '#b02222', .1), bx, .98, -4.78)); for (let i = -2; i <= 2; i++) scene.add(at(rbox(.5, .85, .1, '#bd2a28', .05), bx + i * .53, .98, -4.62)); scene.add(at(box(2.8, .1, .34, wood), bx, 1.5, -4.8), at(rbox(1.9, .07, .95, '#8a5232', .03), bx, .84, -3.3), at(box(.16, .82, .16, '#3d2013'), bx, .41, -3.3)); }
  scene.add(at(box(.75, 4.2, .6, '#6a3a1f'), 1.95, 2.1, -4.7)); for (let i = -2; i <= 2; i++) scene.add(at(box(.012, 4.2, .01, '#4a2412'), 1.95 + i * .15, 2.1, -4.395));
  w.pennant = at(pennant(), 2.3, 2.25, -4.36); w.pennant.visible = pennantOn; scene.add(w.pennant);
  w.frame = at(group(at(box(.72, .58, .05, '#3a1d10'), 0, 0, 0), at(photo(), 0, 0, .03)), -.95, 2.3, -4.96); scene.add(w.frame);
  scene.add(at(panel(.9, .9, (c, a, b) => { c.fillStyle = '#b3201c'; c.translate(a / 2, b / 2); c.rotate(.785); c.fillRect(-340, -340, 680, 680); c.rotate(-.785); c.fillStyle = '#f2c14a'; c.font = 'bold 440px "Microsoft YaHei",SimHei'; c.textAlign = 'center'; c.fillText('福', 0, 155); }), .75, 2.35, -4.96));
  // kitchen pass-through window, centre x=-4.2, sill height 1.25; put a cook/Mom at z=-5.6 behind it
  scene.add(at(box(2.5, 1.45, .06, '#ffdf9a', { emissive: '#ffb45a', emissiveIntensity: .75 }), -4.2, 1.95, -5.0)); for (const s of [-1, 1]) scene.add(at(box(.16, 1.7, .4, wood), -4.2 + s * 1.3, 1.95, -4.9)); scene.add(at(box(2.8, .16, .4, wood), -4.2, 2.78, -4.9), at(rbox(2.9, .12, .7, '#8a5232', .03), -4.2, 1.2, -4.65));
  w.passZ = -4.75; // stand a character here (x≈-4.2) to look like they lean out of the kitchen window
  if (tables) for (const [x, z] of [[-3.4, -1.2], [3.6, -.9], [-5.6, 1.4], [5.6, 1.6]]) { scene.add(at(roundTable(!chairsUp), x, 0, z)); for (const a of [.6, 2.7, 4.8]) { const c = chair(); if (chairsUp) { c.position.set(x + Math.cos(a) * .35, 1.36, z + Math.sin(a) * .35); c.rotation.set(Math.PI, a, 0); } else at(c, x + Math.cos(a) * 1.15, 0, z + Math.sin(a) * 1.15, -a - Math.PI / 2); scene.add(c); } }
  [[-2.1, 3.1, -3.4], [.2, 3.25, -3.9], [3.5, 3.1, -3.2], [-5.2, 3.1, -2.2], [1.2, 3.35, -1.2], [5.6, 3.2, -3.6], [-3.2, 3.3, -.2]].forEach((p, i) => { const l = at(lantern(i % 2 ? .24 : .31), ...p); if (night && i !== 1) { l.glow.emissiveIntensity = .05; l.glow.color.set('#5a1512'); } scene.add(l); w.lanterns.push(l); w.tick.push(t => { l.rotation.z = Math.sin(t * .9 + i) * .03; }); });
  for (const p of night ? [[.2, 2.6, -3.2]] : [[-2.4, 2.7, -2.6], [.8, 2.7, -2.4], [4, 2.7, -2.4]]) { const l = new T.PointLight('#ffab6e', night ? 5 : 4, 8, 1.6); l.position.set(...p); scene.add(l); }
  return w;
}
// ---------- HUD (2D overlay, crisp) ----------
// w.huds.push(hud({t0:3,t1:8,x:.72,y:.3,w:620,title:'SIDE QUEST',lines:['REFILL TABLE 6'],bar:t=>0..1,color:'#5ee7ff',big:false,glitch:[5,5.6]}))
// x,y = panel centre as fraction of the frame. Lower 16% of frame is reserved for subtitles.
export const hud = o => ({ t0: 0, t1: 99, x: .72, y: .3, w: 620, lines: [], color: '#5ee7ff', ...o });
function drawHud(x, h, t) {
  if (t < h.t0 || t > h.t1) return; const k = ease(t, h.t0, h.t0 + .35) * (1 - ease(t, h.t1 - .25, h.t1)); if (k <= .01) return;
  const fs = h.big ? 62 : 42, tf = h.title ? (h.big ? 84 : 46) : 0, pad = 44, hh = pad * 2 + (tf ? tf + 22 : 0) + h.lines.length * (fs + 14) + (h.bar ? 56 : 0), ww = h.w;
  x.save(); x.translate(h.x * W, h.y * H + Math.sin(t * 1.6) * 5); let jx = 0; const gl = h.glitch && t > h.glitch[0] && t < h.glitch[1]; if (gl) jx = Math.sin(t * 190) * 26;
  x.transform(1, -.035, 0, 1, jx, 0); x.scale(lerp(.6, 1, k), k * (gl ? .9 + .15 * Math.sin(t * 90) : 1)); x.globalAlpha = k;
  x.fillStyle = 'rgba(8,38,62,.72)'; x.strokeStyle = gl ? '#ff5a7a' : h.color; x.shadowColor = h.color; x.shadowBlur = 28; x.lineWidth = 5;
  const a = ww / 2, b = hh / 2, c = 26; x.beginPath(); x.moveTo(-a + c, -b); x.lineTo(a - c, -b); x.lineTo(a, -b + c); x.lineTo(a, b - c); x.lineTo(a - c, b); x.lineTo(-a + c, b); x.lineTo(-a, b - c); x.lineTo(-a, -b + c); x.closePath(); x.fill(); x.stroke();
  x.lineWidth = 12; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(s * a, s * (b - 70)); x.lineTo(s * a, s * (b - c)); x.lineTo(s * (a - c), s * b); x.lineTo(s * (a - 90), s * b); x.stroke(); }
  x.shadowBlur = 12; x.textAlign = 'center'; let y = -b + pad; const mw = ww - 70;
  if (h.title) { x.fillStyle = h.color; x.font = `bold ${tf}px "Segoe UI",Arial`; x.fillText(h.title, 0, y + tf * .8, mw); y += tf + 22; }
  x.fillStyle = '#fff'; x.font = `600 ${fs}px "Segoe UI",Arial`; for (const l of h.lines) { x.fillText(typeof l === 'function' ? l(t) : l, 0, y + fs * .85, mw); y += fs + 14; }
  if (h.bar) { const v = clamp(h.bar(t)); x.lineWidth = 3; x.strokeRect(-mw / 2, y + 10, mw, 30); x.fillStyle = h.color; x.fillRect(-mw / 2 + 5, y + 15, (mw - 10) * v, 20); }
  x.restore();
}

export function servo() {
  const root = new T.Group(), body = new T.Group(); root.add(body); const Wh = '#f2f2f0', G = '#9aa1a8';
  body.add(at(rbox(.62, .26, .5, Wh, .09), 0, .24, 0), at(rbox(.5, .42, .42, Wh, .09), 0, .56, 0), at(cyl(.09, .11, .1, G, { metalness: .5 }), 0, .8, 0));
  for (const s of [-1, 1]) for (const z of [-.15, .15]) { const c = at(cyl(.1, .1, .09, '#1c1d20', { roughness: .7 }), s * .27, .1, z); c.rotation.z = Math.PI / 2; body.add(c); }
  const tray = at(group(at(rbox(.56, .03, .34, G, .012, { metalness: .6, roughness: .25 }), 0, 0, 0)), 0, .52, .36); body.add(tray);
  for (const s of [-1, 1]) { body.add(at(rbox(.14, .16, .16, Wh, .05), s * .33, .66, .02), at(rbox(.1, .1, .36, Wh, .04), s * .34, .55, .18)); }
  const bow = new T.Group(); for (const s of [-1, 1]) { const b = at(rbox(.12, .11, .05, '#d32027', .025), s * .075, 0, 0); b.rotation.z = s * .18; bow.add(b); } bow.add(ball(.038, '#b3161d')); at(bow, 0, .72, .235); body.add(bow);
  const head = new T.Group(); head.position.set(0, .84, 0); body.add(head); head.add(at(rbox(.66, .5, .46, Wh, .13), 0, .25, 0), at(rbox(.52, .36, .04, '#0b0d12', .019, { roughness: .12 }), 0, .25, .225));
  for (const s of [-1, 1]) { const e = at(cyl(.1, .1, .06, G, { metalness: .5 }), s * .345, .25, 0); e.rotation.z = Math.PI / 2; head.add(e); }
  const em = new T.MeshBasicMaterial({ color: new T.Color('#49d3ff').multiplyScalar(1.05) }), ey = [-1, 1].map(s => { const m = new T.Mesh(new T.CircleGeometry(.052, 30), em); m.position.set(s * .115, .27, .248); head.add(m); return m; });
  const mo = new T.Mesh(new T.PlaneGeometry(.12, .016), em); mo.position.set(0, .15, .248); head.add(mo);
  const c = { name: 'SERVO', root, body, head, bow, talking: false, blink: 0 };
  c.look = (y, p = 0, r = 0) => head.rotation.set(p, y, r); c.put = (x, z, ry = 0, y = 0) => { root.position.set(x, y, z); root.rotation.y = ry; return c; };
  c.draw = t => { const b = c.blink || ((t + .7) % 2.9 < .12 ? 1 : 0); ey.forEach(m => m.scale.y = b ? .12 : 1); mo.visible = c.talking; mo.scale.y = 1 + 3 * Math.abs(Math.sin(t * 23)); };
  return c;
}
// late-settling move: small wind-up, quick middle, soft landing
export const move = (t, a, b, wind = .06) => { const k = clamp((t - a) / (b - a)); if (k <= 0) return 0; if (k < .18) return -wind * Math.sin(k / .18 * Math.PI); const u = (k - .18) / .82; return 1 - Math.pow(Math.max(0, 1 - u), 3.2); };
let gl, rt, quad, qs, qc, env;
export function start() {
  gl = new T.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); gl.setPixelRatio(1); gl.setSize(W, H); gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap; gl.toneMapping = T.ACESFilmicToneMapping; gl.toneMappingExposure = 1.12;
  rt = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 }); rt.depthTexture = new T.DepthTexture(W, H);
  const M = new T.ShaderMaterial({ depthTest: false, uniforms: { c: { value: rt.texture }, d: { value: rt.depthTexture }, n: { value: .05 }, f: { value: 60 }, F: { value: 4 }, A: { value: 16 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D c,d;uniform float n,f,F,A;
float Z(vec2 p){float z=texture2D(d,p).r;return n*f/(f-z*(f-n));}
float C(float z){return clamp(abs(z-F)-.45,0.,9.)/z*A;}
void main(){float z0=Z(u),r0=min(C(z0),15.);vec3 s=texture2D(c,u).rgb;float w=1.;for(int i=1;i<72;i++){float k=float(i),r=sqrt(k/72.)*15.,a=k*2.39996;vec2 p=u+vec2(cos(a),sin(a))*r/vec2(1920.,1080.);float z=Z(p),q=min(C(z),15.);if(z>z0)q=min(q,r0*1.2);float m=smoothstep(r-1.,r+1.,q);s+=min(texture2D(c,p).rgb,vec3(6.))*m;w+=m;}gl_FragColor=vec4(s/w,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  quad = new T.Mesh(new T.PlaneGeometry(2, 2), M); quad.frustumCulled = false; qs = new T.Scene(); qs.add(quad); qc = new T.Camera();
  const es = new T.Scene(); es.background = new T.Color('#2a130a'); const card = (c, i, x, y, z, w, h) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
  card('#ffd9a8', 9, -3, 4, 4, 3, 2); card('#ff8a4a', 5, 5, 2, 1, 1.2, 3); card('#ffb070', 4, -5, 1, -2, 1, 3); card('#ff5a2a', 4, 1, 4, -4, 3, 1);
  env = new T.PMREMGenerator(gl).fromScene(es, .03).texture;
}
const out = document.createElement('canvas'); out.width = W; out.height = H; const x = out.getContext('2d'), sm = document.createElement('canvas'); sm.width = W / 8; sm.height = H / 8; const sx = sm.getContext('2d');
export const canvas = out;
// spotlight + focus keys: [[time,[x,y,z]],...] ; light leaves .35s before the key time
const along = (keys, t) => { let p = keys[0][1]; for (let i = 1; i < keys.length; i++) p = mix3(p, keys[i][1], ease(t, keys[i][0] - .35, keys[i][0] + .25)); return p; };
export function prep(S) {
  const w = world(S.world || {}); w.scene.environment = env; w.scene.environmentIntensity = .55; w.hemi.intensity *= .34; w.key.intensity *= .38;
  const sp = w.spot = new T.SpotLight('#ffe0b4', 62, 12, .3, .75, 1.5); sp.castShadow = true; sp.shadow.mapSize.set(2048, 2048); sp.shadow.bias = -.0004; sp.shadow.normalBias = .02; sp.shadow.radius = 6; w.scene.add(sp, sp.target);
  w.upd = S.setup(w); return w;
}
export function draw(S, w, t, subs) {
  for (const c of w.chars) c.talking = false; let sub = null;
  for (const l of S.lines) if (t >= l.t && t < l.t + l.d + .25) { sub = l; const c = w.chars.find(c => c.name === l.who); if (c && t < l.t + l.d) c.talking = true; }
  w.tick.forEach(g => g(t)); w.upd(t); w.chars.forEach(c => c.draw(t));
  const p = along(S.light, t); w.spot.target.position.set(...p); w.spot.position.set(p[0] - 1.3, p[1] + 2.5, p[2] + 3.6); w.cam.updateMatrixWorld();
  const f = along(S.focus || S.light, t), v = new T.Vector3(...f).applyMatrix4(new T.Matrix4().copy(w.cam.matrixWorld).invert()); quad.material.uniforms.F.value = -v.z;
  gl.setRenderTarget(rt); gl.render(w.scene, w.cam); gl.setRenderTarget(null); gl.render(qs, qc);
  x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.drawImage(gl.domElement, 0, 0);
  sx.filter = 'blur(6px) brightness(.8) contrast(1.35)'; sx.drawImage(gl.domElement, 0, 0, sm.width, sm.height); x.globalCompositeOperation = 'screen'; x.globalAlpha = .32; x.drawImage(sm, 0, 0, W, H); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
  const g = x.createRadialGradient(W / 2, H / 2, H * .5, W / 2, H / 2, H * 1.1); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(8,2,0,.6)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  w.huds.forEach(h => drawHud(x, h, t));
  if (sub && subs) { x.font = '600 50px "Segoe UI",Arial'; x.textAlign = 'center'; x.lineWidth = 10; x.lineJoin = 'round'; x.strokeStyle = 'rgba(0,0,0,.85)'; x.fillStyle = '#fff'; x.strokeText(sub.text, W / 2, H - 70, W - 160); x.fillText(sub.text, W / 2, H - 70, W - 160); }
}
