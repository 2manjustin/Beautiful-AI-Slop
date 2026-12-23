import { T, char, world, hud, at, ease, lerp, laptop, photo, dumplings, paperBall, steam, confetti, chair, roundTable, cyl, box, group, panel, teapot, cup, clamp } from './engine.js';
const boss = (bar, o = {}) => hud({ x: .5, y: .12, w: 1300, title: 'BOSS: THE PERSONAL ESSAY', bar, color: '#ff4a4a', ...o });
const slump = (c, k) => { const th = 1.1 * k; c.body.rotation.x = th; c.body.position.y = .55 - .8 * Math.cos(th); c.body.position.z = -.8 * Math.sin(th); c.legL.rotation.x = c.legR.rotation.x = -1.5 - th; };
const doc = (x, w, h, words, cur) => {
  x.fillStyle = '#dfe8f5'; x.fillRect(0, 0, w, h); x.fillStyle = '#fff'; x.fillRect(130, 40, w - 260, h); x.fillStyle = '#222'; x.font = 'bold 44px Georgia'; x.textAlign = 'left'; x.fillText('Personal Essay', 190, 120);
  const txt = 'Four tables. One wok. And a lot of hope. That is how my family began, and it is how I learned to build things. Every night I refill the water, fold the napkins and watch my grandmother turn strangers into regulars. I want to make a place like that, where everyone who walks in finds a seat waiting for them.'.split(' ').slice(0, words);
  x.font = '36px Georgia'; let l = '', y = 190; for (const a of txt) { if (x.measureText(l + a).width > w - 400) { x.fillText(l, 190, y); l = ''; y += 50; } l += a + ' '; } x.fillText(l, 190, y); if (cur) x.fillRect(194 + x.measureText(l).width, y - 34, 5, 44);
  x.fillStyle = '#789'; x.font = '30px Arial'; x.fillText(`${Math.round(words * 11.4)} / 650 words`, w - 400, 120);
};
const R = (i, k) => ((Math.sin(i * 91.7 + k * 47.3) * 9871.3) % 1 + 1) % 1;
export default {
  shot01: { dur: 9, world: {}, setup(w) {
    const leo = w.add(char('LEO')).put(0, -4.15).sit(), lap = w.add(at(laptop(), 0, .88, -3.35, Math.PI));
    w.huds.push(boss(t => ease(t, 2.1, 2.9), { t0: 2 }));
    return t => {
      lap.screen.redraw((x, a, b) => doc(x, a, b, 0, t % 1 < .55));
      const ins = t < 3; leo.root.visible = !ins;
      if (ins) { lap.position.set(0, .88, -3.35); w.shot([lerp(.12, 0, t / 3), 1.5, lerp(-4.35, -4.0, t / 3)], [0, 1.2, -3.15], 42); return; }
      at(lap, -.62, .88, -3.4, Math.PI - .35); leo.eyes = t < 6.3 ? 'wide' : 'closed'; leo.mouth = 'sad'; leo.brow = -1;
      const k = ease(t, 6.4, 8); slump(leo, k); leo.arm('L', lerp(.75, .5, k), .6, .15 * k); leo.arm('R', lerp(.75, .5, k), .6, .15 * k);
      leo.look(-.25 * ease(t, 3, 3.6) * (1 - k), .08 + .25 * k, Math.sin(t * 3) * .04 * (1 - k));
      const z = ease(t, 3, 9); w.shot([lerp(.5, .1, z), lerp(1.85, 1.95, z), lerp(-.5, -1.1, z)], [0, lerp(1.75, 1.62, z) - .42 * ease(t, 6.4, 8.2), -3.8], 38);
    };
  } },
  shot02: { dur: 8, world: {}, setup(w) {
    const leo = w.add(char('LEO')).put(-.35, -4.15).sit(), mom = w.add(char('MOM'));
    const pen = at(cyl(.016, .016, .26, '#2468cf'), .16, .13, .38); pen.rotation.z = 1.1; leo.head.add(pen);
    for (const s of ['L', 'R']) { const p = mom.hold(s, dumplings(), 0, -.5, .13); p.rotation.x = Math.PI / 2; }
    for (let i = 0; i < 75; i++) { const x = -3.6 + R(i, 1) * 7, z = -2.75 + R(i, 2) * 3; w.add(at(paperBall(.07 + R(i, 3) * .06), x, .08, z, i)); }
    for (let i = 0; i < 12; i++) w.add(at(paperBall(.07), -1.1 + R(i, 4) * 1.9 + .1, .94, -3.65 + R(i, 5) * .65, i));
    w.add(at(laptop(), -.35, .88, -3.35, Math.PI)); const fly = w.add(paperBall(.09));
    w.huds.push(boss(() => 1, { title: 'BOSS HP: 100%' }));
    return t => {
      const k = ease(t, 0, 3); mom.put(lerp(-3.6, 1.45, k), -2.35, lerp(1.45, -.45, ease(t, 2.6, 3.3)));
      if (t < 3) mom.walk(t, 8); else { mom.legL.rotation.x = mom.legR.rotation.x = 0; mom.body.position.y = 0; }
      mom.arm('L', .15, 1.42, .12); mom.arm('R', .15, 1.42, .12); mom.mouth = 'flat'; mom.brow = .6; mom.look(-.55 * ease(t, 2.9, 3.5), t < 2.8 ? .4 : .1 + Math.sin(t * 5) * .03);
      const f = ease(t, .3, 1.3); leo.arm('R', .75 + 1.5 * Math.sin(f * 3.14), .75); leo.arm('L', .75, 1.1 + Math.sin(t * 2) * .05); const p = clamp((t - .7) / .9); fly.position.set(lerp(-.8, -1.9, p), 1.2 + 2.2 * p - 3.3 * p * p, lerp(-3.7, -1.5, p)); fly.rotation.set(t * 7, t * 5, 0);
      leo.mouth = t > 6 ? 'sad' : 'flat'; leo.brow = -.7; leo.eyes = t > 3.4 && t < 6 ? 'wide' : 'open'; leo.look(.5 * ease(t, 3.1, 3.6), .12 + .2 * ease(t, 6, 6.6), Math.sin(t * 4) * .03);
      const z = t / 8; w.shot([lerp(-.7, .5, z), 2.1, lerp(2.9, 1.9, z)], [.25, 1.55, -3.2], 40);
    };
  } },
  shot03: { dur: 9, world: {}, setup(w) {
    const leo = w.add(char('LEO')).put(-.35, -4.15, .15).sit(), n = w.add(char('NAINAI')).put(1.3, -3.2, -.95).sit(); w.add(at(chair(), 1.38, 0, -3.25, -.95));
    w.add(at(teapot(), -.75, .88, -3.45)); w.add(at(group(cup()), -.45, .88, -3.05)); const ph = w.add(photo()); ph.rotation.x = -Math.PI / 2;
    const gold = new T.PointLight('#ffc860', 0, 4); gold.position.set(0, 1.9, -2.7); w.add(gold);
    return t => {
      const k = ease(t, .8, 2.4); ph.position.set(lerp(.7, -.1, k), .89, -3.1); gold.intensity = 3.5 * ease(t, 2, 4);
      n.arm('R', lerp(.8, 1.15, Math.sin(k * 3.14)), .5, .2); n.arm('L', .7 + (t > 4 ? Math.sin(t * 2) * .12 : 0), .8); n.look(-.15, .1 + Math.sin(t * 1.6) * .05, .05); n.eyes = t > 6.4 ? 'happy' : 'open';
      const up = ease(t, 6, 6.8); leo.look(lerp(.1, .6, up), lerp(.38, 0, up)); leo.mouth = up > .5 ? 'smile' : 'flat'; leo.eyes = up > .3 ? 'wide' : 'open'; leo.arm('L', .8 + .15 * ease(t, 2.4, 3), .7);
      if (t > 3 && t < 5) { const z = (t - 3) / 2; w.shot([-.1, lerp(1.85, 1.6, z), -2.55], [-.1, .89, -3.07], 36); }
      else if (t < 3) w.shot([lerp(-.3, .1, t / 3), 1.8, lerp(.3, 0, t / 3)], [.45, 1.35, -3.5], 38);
      else { const z = (t - 5) / 4; w.shot([lerp(.1, -.1, z), 1.75, lerp(-.5, -1, z)], [.3, 1.5, -3.7], 38); }
    };
  } },
  shot03b: { dur: 9, world: { tables: false, pennantOn: false }, setup(w) {
    const n = w.add(char('NAINAI', { hair: '#1c1a1c', style: 'bun', top: '#a3282c', legs: '#2b2b33', scale: .92 })), wh = w.add(char('WHITFIELD', { hair: '#5a3a20' }));
    w.frame.visible = false; for (const [x, z] of [[-2.5, -2.5], [2.9, -3], [-4.2, -1], [4.6, -1.2]]) { w.add(at(roundTable(), x, 0, z)); w.add(at(chair(), x - .2, 0, z - .95)); }
    w.add(at(panel(3.4, .6, (x, a, b) => { x.fillStyle = '#b3201c'; x.fillRect(0, 0, a, b); x.fillStyle = '#f8d77a'; x.font = 'bold 108px Georgia'; x.textAlign = 'center'; x.fillText('GRAND OPENING', a / 2, b * .7); }), 0, 2.62, -4));
    const wok = n.hold('R', group(at(cyl(.27, .12, .12, '#26262a', { metalness: .7 }), 0, 0, 0), at(box(.05, .04, .3, '#5a3018'), 0, .03, -.38)), 0, -.5, .2); wok.rotation.x = Math.PI / 2;
    w.hemi.color.set('#ffd890'); w.hemi.intensity = 1.8;
    w.huds.push(hud({ t0: 1, t1: 3.6, x: .15, y: .18, w: 480, title: 'DAY ONE', lines: ['TABLES: 4', 'WOKS: 1', 'HOPE: MAX'], color: '#ffd27a' }));
    return t => {
      w.flash = .1 + .9 * (1 - ease(t, 0, .7)) + .9 * ease(t, 8.3, 9);
      const k = ease(t, .8, 3.2); wh.put(lerp(4, .95, k), -1.7, lerp(-1.45, -.65, ease(t, 2.8, 3.4))); if (t < 3.2) wh.walk(t, 8); else { wh.legL.rotation.x = wh.legR.rotation.x = 0; wh.body.position.y = 0; }
      n.put(-.75, -1.7, .55, Math.abs(Math.sin(t * 7)) * .1 * (t > 2.6 && t < 3.6 ? 1 : 0)); n.arm('R', .15, 1.4, .15); n.arm('L', t > 2.6 && t < 6 ? 2.3 : .3, .5 + Math.sin(t * 9) * .25 * (t > 2.6 && t < 6), .3); n.eyes = t > 6 ? 'happy' : t > 2 && t < 3 ? 'wide' : 'open'; n.mouth = 'grin'; n.look(.3, Math.sin(t * 2) * .04);
      wh.look(-.25, 0, Math.sin(t * 2) * .03); wh.arm('R', .5 * ease(t, 6, 6.5), .7 * ease(t, 6, 6.5) + Math.sin(t * 5) * .08); wh.arm('L', .05, .1); wh.eyes = t > 7.6 ? 'happy' : 'open';
      const z = t / 9; w.shot([lerp(-.5, .4, z), 1.75, lerp(3.2, 2, z)], [.1, 1.5, -2], 38);
    };
  } },
  shot04: { dur: 9, world: {}, setup(w) {
    const leo = w.add(char('LEO')).put(0, -4.15).sit(), lap = w.add(at(laptop(), 0, .88, -3.35, Math.PI)); w.add(at(photo(), .65, 1.08, -3.3, -.2)); w.add(at(dumplings(), -.65, .88, -3.2)); steam(w, -.65, .95, -3.2);
    const px = confetti(w, 130, ['#5ee7ff', '#baf6ff', '#ff4a4a', '#fff'], [0, 2.2, -2.9]);
    w.huds.push(boss(t => 1 - ease(t, .4, 5), { t1: 5.35, glitch: [4.8, 5.4] }), hud({ t0: 5.9, x: .5, y: .2, w: 950, big: true, title: 'BOSS DEFEATED', lines: ['+25% QUEST PROGRESS'] }));
    return t => {
      lap.screen.redraw((x, a, b) => doc(x, a, b, Math.floor(57 * clamp(t / 4.9)), 1)); px.update(t - 5.2); w.flash = t > 5.2 ? .55 * (1 - ease(t, 5.2, 5.7)) : 0;
      const ins = t > 2.4 && t < 4.2; leo.root.visible = !ins;
      const win = ease(t, 5.4, 5.9); leo.brow = win > .2 ? 0 : 1; leo.eyes = t > 6.6 ? 'happy' : win > .2 ? 'wide' : 'open'; leo.mouth = win > .2 ? 'grin' : 'flat'; leo.look(Math.sin(t * 1.4) * .08, .2 * (1 - win), Math.sin(t * 5) * .03);
      leo.arm('L', lerp(.8 + Math.sin(t * 31) * .09, 2.7 + Math.sin(t * 9) * .12, win), lerp(.75 + Math.sin(t * 27) * .12, .25, win), .35 * win); leo.arm('R', lerp(.8 + Math.cos(t * 33) * .09, 2.7 + Math.sin(t * 9) * .12, win), lerp(.75, .25, win), .35 * win); leo.root.position.y = win * Math.abs(Math.sin(t * 6)) * .06;
      if (ins) { const z = (t - 2.4) / 1.8; w.shot([lerp(-.2, .15, z), 1.5, lerp(-4.3, -4.0, z)], [0, 1.2, -3.15], 42); }
      else if (t < 2.4) w.shot([lerp(.9, .3, t / 2.4), 1.8, lerp(-1.1, -1.6, t / 2.4)], [0, 1.8, -3.9], 38);
      else { const z = ease(t, 4.2, 9); w.shot([lerp(-.4, .2, z), 1.8, lerp(-1.1, -.3, z)], [0, 1.9, -3.9], 40); }
    };
  } }
};
