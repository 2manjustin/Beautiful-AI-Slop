import { T, char, world, hud, at, ease, lerp, laptop, dumplings, teapot, cup, steam, confetti, photo, group } from './engine.js';
const S = Math.sin;
const crowd = (w, close = 0) => {
  const leo = w.add(char('LEO')).put(0, -4.12).sit();
  const mom = w.add(char('MOM')).put(1.4, -3.55, -.55), nai = w.add(char('NAINAI')).put(-1.3, -3.4, .6), wh = w.add(char('WHITFIELD')).put(2.35, -3.0, -.65);
  const c1 = w.add(char('COOK', { seed: 1 })).put(-2.3, -3.75, .6), c2 = w.add(char('COOK', { seed: 4 })).put(-3.1, -3.0, .8);
  const g1 = w.add(char('ANNA', { top: '#8a4a7a', hair: '#4a2a18', style: 'bun' })).put(3.3, -3.1 + .5, -.8);
  const g2 = w.add(char('BEN', { top: '#3f7f86', hair: '#2a1c14', style: 'neat', seed: 2 })).put(-3.3, -1.9, 1);
  const lap = w.add(at(laptop(), 0, .88, -3.35, Math.PI));
  return { leo, mom, nai, wh, c1, c2, g1, g2, lap, all: [mom, nai, wh, c1, c2, g1, g2] };
};
export default {
  shot01: { dur: 8, world: { tables: false }, setup(w) {
    const c = crowd(w); c.leo.eyes = 'wide'; c.leo.mouth = 'flat'; c.leo.brow = -1; c.all.forEach(p => { p.mouth = 'flat'; p.eyes = 'wide'; });
    w.huds.push(hud({ t0: 1, t1: 7.8, x: .5, y: .13, w: 560, title: 'FINAL STAGE', lines: ['DECISION DAY'] }));
    return t => {
      const k = ease(t, 0, 8); w.shot([lerp(-1.1, .25, k), lerp(2.3, 1.9, k), lerp(3.4, 1.5, k)], [0, 1.4, -3.5], 40);
      c.all.forEach((p, i) => { const l = ease(t, 1 + i * .25, 2.4 + i * .25); p.body.rotation.x = .12 * l; p.look((p.root.position.x > 0 ? -.2 : .2) * l, .12 * l); });
      c.mom.arm('L', 1.5 * ease(t, 1, 2), 1.7); c.mom.arm('R', 1.5 * ease(t, 1, 2), 1.7);
      const n = ease(t, 3, 3.4) * (1 - ease(t, 6, 6.6)); c.nai.arm('L', 1.3 * n, 1.2 * n); c.nai.look(lerp(.2, -.25, n), 0);
      c.wh.arm('R', .5, 1.2); c.leo.look(S(t * .9) * .12, .14); c.leo.arm('R', .8 + S(t * 9) * .03, .75);
    }; } },
  shot02: { dur: 8, world: { tables: false }, setup(w) {
    const leo = w.add(char('LEO')).put(0, -4.12).sit(); w.add(at(laptop(), 0, .88, -3.35, Math.PI)); leo.brow = -1; leo.mouth = 'flat'; leo.eyes = 'wide'; leo.sweat = 1;
    const l = new T.PointLight('#6fb4ff', 2.2, 4); l.position.set(0, 1.35, -3.1); w.add(l);
    return t => {
      const k = ease(t, 0, 8); w.shot([lerp(.5, .08, k), lerp(1.75, 1.7, k), lerp(-1.75, -2.35, k)], [0, 1.68, -4], 36);
      w.hemi.intensity = lerp(1.1, .45, ease(t, 1, 5)); w.key.intensity = lerp(1.5, .5, ease(t, 1, 5)); l.intensity = 2 + S(t * 5) * .25;
      const g = S(Math.PI * ease(t, 1.4, 2.2)), cl = S(Math.PI * ease(t, 3.6, 4.1)); leo.look(S(t * .7) * .06, .06 + g * .14 - ease(t, 4.3, 5) * .05, S(t * .5) * .03); leo.body.position.y = -.25 + g * .03;
      leo.arm('R', .8 + cl * .3, .75); leo.eyes = t > 4.5 ? 'closed' : 'wide'; leo.mouth = t > 4.5 ? 'flat' : t > 2.3 ? 'small' : 'flat';
      w.fade = ease(t, 7.2, 7.9) * .6;
    }; } },
  shot03: { dur: 9, world: { tables: false }, setup(w) {
    const c = crowd(w), cf = confetti(w, 130); c.leo.eyes = 'closed'; c.leo.mouth = 'flat'; c.all.forEach(p => { p.eyes = 'wide'; p.mouth = 'flat'; });
    const cu = c.wh.hold('R', group(cup()), 0, -.5, .1);
    w.huds.push(hud({ t0: 3, t1: 8.8, x: .5, y: .13, w: 760, color: '#ffd95a', title: 'ACCEPTED', lines: ['WELCOME TO YALE'] }));
    return t => {
      const z = ease(t, 1.9, 3); w.shot([lerp(.1, .9 * S((t - 2) * .25), z), lerp(1.75, 2.1, z), lerp(-1.6, 2.2, z)], [lerp(0, .1, z), lerp(1.65, 1.6, z), -3.6], 38);
      const L = c.leo; L.eyes = t < .6 ? 'closed' : t < 1.5 ? 'wide' : 'happy'; L.mouth = t < 1.3 ? 'flat' : 'grin';
      const u = ease(t, 1.9, 2.3); L.body.position.y = lerp(-.25, .12, u) + u * Math.abs(S(t * 6)) * .16; L.legL.rotation.x = L.legR.rotation.x = -1.5 * (1 - u);
      L.arm('L', lerp(.75, 2.8, u) + S(t * 12) * .12 * u, lerp(.75, .2, u), .2 * u); L.arm('R', lerp(.75, 2.8, u) - S(t * 12) * .12 * u, lerp(.75, .2, u), .2 * u); L.look(S(t * 4) * .12 * u, 0);
      c.all.forEach((p, i) => { const v = ease(t, 2.1 + i * .07, 2.5 + i * .07); if (v > .2) { p.eyes = 'happy'; p.mouth = 'grin'; } p.body.position.y = v * Math.abs(S(t * 6.5 + i)) * .12; p.look(S(t * 3 + i) * .15 * v); if (p !== c.wh) { p.arm('L', 2.6 * v + S(t * 11 + i) * .15 * v, .3); p.arm('R', 2.6 * v - S(t * 11 + i) * .15 * v, .3); } });
      const h = ease(t, 4.6, 5.4); c.mom.root.position.x = lerp(1.4, .95, h); c.mom.root.position.z = lerp(-3.55, -3.95, h); c.mom.root.rotation.y = lerp(-.55, -.9, h); if (h > .05) { c.mom.arm('R', lerp(2.6, 1.5, h), .4); c.mom.arm('L', lerp(2.6, 1.5, h), .6); c.mom.look(-.2, 0, .12 * h); }
      c.wh.arm('R', 2.1 * ease(t, 2.6, 3.4) + S(t * 2) * .06, .3); cf.update(t - 2.6); w.flash = .5 * ease(t, 1.95, 2.05) * (1 - ease(t, 2.05, 2.6));
    }; } },
  shot03b: { dur: 9, world: { tables: false }, setup(w) {
    const leo = w.add(char('LEO')).put(-.56, -4.12, .25).sit(), nai = w.add(char('NAINAI')).put(.62, -4.08, -.3, .06).sit();
    nai.mouth = 'smile'; leo.mouth = 'smile'; w.hemi.intensity = .95; w.key.intensity = 1.3;
    const p = at(photo(), .05, 1.08, -3.35); p.rotation.x = -.3; w.add(p); const back = at(new T.Mesh(new T.PlaneGeometry(.52, .4), new T.MeshStandardMaterial({ color: '#f4ead2', side: 2 })), .05, 1.08, -3.358); back.rotation.x = -.3; w.add(back);
    w.add(at(teapot(), -.68, .88, -3.2)); w.add(at(group(cup()), .62, .88, -3.1)); steam(w, .62, 1, -3.1, 4);
    w.huds.push(hud({ t0: 5.9, t1: 8.9, x: .5, y: .13, w: 680, color: '#ffd95a', title: 'HIDDEN ACHIEVEMENT', lines: ['FOUR TABLES, ONE WOK'] }));
    return t => {
      const k = ease(t, 0, 9); w.shot([lerp(.7, -.25, k), lerp(1.95, 1.8, k), lerp(-.5, -1, k)], [.05, 1.52, -3.9], 38);
      const a = ease(t, 4.2, 5.2); nai.look(lerp(-.25, -.6, ease(t, .5, 1.3)), lerp(.15, 0, a), .1 * a); leo.look(lerp(.1, .5, ease(t, 3.9, 4.7)), lerp(.25, .05, ease(t, 3.9, 4.7)), -.04 * a);
      nai.arm('R', lerp(.75, 1.25, a) + S(t * 5) * .04 * a, lerp(.75, .3, a), -.25 * a); leo.body.rotation.z = -.02 * a; nai.body.rotation.z = .03 * a;
      leo.eyes = t > 6.6 ? 'happy' : 'open'; nai.eyes = t > 7 ? 'happy' : 'open'; leo.brow = t < 5 ? -.6 : 0;
    }; } },
  shot04: { dur: 9, world: { night: true, chairsUp: true }, setup(w) {
    const leo = w.add(char('LEO')).put(1.2, -3.45, .75); const l = new T.PointLight('#ffb070', 5, 7, 1.5); l.position.set(1.6, 2.9, -2); w.add(l);
    const cy = new T.PointLight('#5ee7ff', 0, 5); cy.position.set(2.6, 1.9, -2.2); w.add(cy);
    w.huds.push(hud({ t0: 2.6, t1: 5.5, x: .75, y: .62, w: 700, title: 'MAIN QUEST COMPLETE', lines: ['GET INTO YALE - 100%'], bar: t => (t - 2.8) / 1, glitch: [4.8, 5.5] }));
    w.huds.push(hud({ t0: 5.3, t1: 9, x: .75, y: .62, w: 740, title: 'NEW QUEST UNLOCKED', lines: ['SURVIVE FRESHMAN YEAR'], color: '#ffb84a', glitch: [5.3, 5.8] }));
    return t => {
      const k = ease(t, 0, 9); w.shot([lerp(2.5, 1.9, k), lerp(2, 1.95, k), lerp(.5, -.1, k)], [1.85, 1.8, -4], 36);
      const r = ease(t, .3, 2); w.pennant.rotation.z = lerp(-.16, 0, r) + S(t * 9) * .015 * (1 - r);
      const d = ease(t, 2, 2.7); leo.root.rotation.y = lerp(1.25, .25, d); leo.arm('L', lerp(2.05 + S(t * 4) * .08, 0, d), lerp(.2, 0, d)); leo.arm('R', lerp(1.9 - S(t * 4) * .08, 0, d), lerp(.2, 0, d));
      leo.eyes = t < 2.6 ? 'open' : t < 6 ? 'closed' : 'wide'; leo.mouth = t < 6 ? 'smile' : 'flat'; leo.brow = t > 6 ? -1 : 0;
      const o = ease(t, 6, 6.4); leo.look(.45 * o, .08 * o, .1 * S(ease(t, 2.8, 5) * 3.14)); leo.body.position.y = -.05 * ease(t, 7, 7.4); cy.intensity = 1.5 * ease(t, 2.6, 3);
    }; } },
};
