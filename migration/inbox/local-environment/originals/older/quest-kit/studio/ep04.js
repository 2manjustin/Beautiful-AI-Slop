import { T, char, world, hud, at, ease, lerp, laptop, dumplings, teapot, steam, cup, cyl, box, group, confetti } from './engine.js';
const S = Math.sin;
const pair = w => { const wh = w.add(char('WHITFIELD')).put(.75, -4.1, -.5).sit(), leo = w.add(char('LEO')).put(-.72, -4.1, .45).sit(); w.add(at(teapot(), 0, .88, -3.15)); w.add(at(group(cup()), .5, .88, -3.1)); steam(w, .5, .98, -3.1, 4); return { wh, leo }; };
export default {
  shot01: { dur: 8, setup(w) {
    const wh = w.add(char('WHITFIELD')).put(.72, -4.1).sit(), leo = w.add(char('LEO')).put(-1.5, -3.2, 1.0);
    const pot = w.add(teapot()); w.add(at(group(cup()), -.3, .88, -3.4));
    const tea = w.add(cyl(.012, .016, .3, '#b5651d', { transparent: true, opacity: .85 })), pud = w.add(cyl(.2, .2, .008, '#b5651d', { roughness: .1 }));
    w.add(at(dumplings(), .45, .88, -3.2)); steam(w, .45, .98, -3.2);
    return t => {
      const k = ease(t, 0, 8), shock = t > 4.3, p = ease(t, .6, 1.4);
      w.shot([lerp(-.3, .45, k), 1.85, lerp(1.8, 1.3, k)], [lerp(.2, .3, k), 1.62, -3.9], 36);
      leo.arm('L', 1.3 + S(t * 2) * .02, .25); leo.arm('R', .3, .6); pot.position.set(-.56, 1.17 + S(t * 2) * .01, -3.45); pot.rotation.z = -.65 * p;
      tea.visible = p > .9; tea.position.set(-.32, 1.04, -3.41);
      const s = ease(t, 4.6, 7.5); pud.position.set(-.3, .885, -3.4); pud.scale.set(.01 + s * 2, 1, .01 + s * 1.6);
      leo.look(shock ? 0 : .1, shock ? -.05 : .25); leo.eyes = shock ? 'wide' : 'open'; leo.mouth = shock ? 'o' : 'smile'; leo.root.position.x = -1.5 + (shock ? S(t * 34) * .008 : 0);
      const pt = ease(t, 1, 1.7); wh.arm('L', lerp(.75, 1.9, pt) + S(t * 9) * .05 * (pt > .9 && t < 2.8 ? 1 : 0), lerp(.75, .1, pt), .55 * pt); wh.arm('R', .75, .75);
      wh.look(lerp(.5 * ease(t, .5, 1.2), -.55, ease(t, 2, 2.6)), -.05); wh.eyes = t > 5.4 ? 'happy' : 'open';
    };
  } },
  shot02: { dur: 8, setup(w) {
    const wh = w.add(char('WHITFIELD')).put(.35, -4.1).sit(), leo = w.add(char('LEO')).put(-1.65, -3.15, .7);
    w.add(at(teapot(), .1, .88, -3.15)); w.add(at(group(cup()), .6, .88, -3.1)); steam(w, .6, .98, -3.1, 4);
    w.huds.push(hud({ t0: .7, t1: 7.8, x: .78, y: .27, w: 660, title: 'NEW PARTY MEMBER', lines: ['MR. WHITFIELD', 'ABILITY: INTERVIEW MASTER'] }));
    let sat = false;
    return t => {
      const k = ease(t, 0, 8); w.shot([lerp(.9, .1, k), 1.8, lerp(1.4, .5, k)], [.15, 1.6, -3.9], 38);
      const g = ease(t, 2.6, 3.2) * (1 - ease(t, 5, 5.6)); wh.arm('R', lerp(.75, 1.25, g), lerp(.75, .15, g), .5 * g); wh.arm('L', .75, .75); wh.look(-.5 * ease(t, 1.8, 2.5), S(t * 2) * .03); wh.eyes = t < 1.9 ? 'happy' : 'open'; wh.brow = .3;
      if (t < 5) { leo.eyes = 'wide'; leo.mouth = 'o'; leo.arm('L', .3 + S(t * 3) * .05, .5); leo.arm('R', .3, .5); leo.look(.2, 0); }
      else { if (!sat) { leo.sit(); sat = true; } leo.put(lerp(-1.6, -.75, ease(t, 5, 6)), -4.1, lerp(1, .35, ease(t, 5, 6.2))); leo.eyes = 'open'; leo.mouth = t > 6.3 ? 'grin' : 'flat'; leo.sweat = t > 6; leo.look(.2, S(t * 5) * .03); }
    };
  } },
  shot03: { dur: 9, setup(w) {
    const { wh, leo } = pair(w); w.huds.push(hud({ t0: 7, x: .78, y: .2, w: 480, lines: ['CONFIDENCE +15'] }));
    return t => {
      const a = ease(t, 2.2, 3.2), conf = t > 3.6, k = ease(t, 0, 9);
      w.shot([lerp(.5, -.25, k), 1.75, lerp(.7, -.5, k)], [lerp(.25, -.12, a), 1.62, -4], 38);
      wh.arm('L', 1.0, 1.0, -.25); wh.arm('R', 1.0, 1.0, -.25); wh.brow = conf ? 0 : .7; wh.mouth = t > 7 ? 'smile' : 'flat'; wh.look(-.3, t > 6.8 ? Math.max(0, S((t - 6.8) * 4)) * .22 : 0);
      leo.sweat = !conf; leo.brow = conf ? .4 : -.8; leo.mouth = conf ? 'smile' : 'sad'; leo.eyes = t > 2.4 && t < 3 ? 'closed' : 'open';
      const gl = ease(t, 3, 3.4) * (1 - ease(t, 3.8, 4.2)); leo.look(lerp(.25, -.7, gl), -.25 * gl + (conf ? 0 : S(t * 14) * .02)); leo.body.position.y = -.25 + ease(t, 2.4, 3) * .05;
      const ge = ease(t, 4.2, 4.8); leo.arm('L', .85 + ge * (.35 + S(t * 4) * .15), .8, 0); leo.arm('R', .85 + ge * (.3 + S(t * 4 + 2) * .15), .8, .15 * ge);
    };
  } },
  shot03b: { dur: 8.5, setup(w) {
    const { wh, leo } = pair(w), n = w.add(char('NAINAI')).put(-2.6, -2.95, 1.1); const d = w.add(dumplings()); steam(w, -.45, .98, -3.2, 5);
    w.huds.push(hud({ t0: 1.1, t1: 5.8, x: .77, y: .2, w: 620, title: 'RANDOM ENCOUNTER', lines: ['INTERVIEWER #2: NAI NAI'] }));
    return t => {
      const k = ease(t, 0, 8.5), e = ease(t, .2, 1.5); w.shot([lerp(-.1, .25, k), 1.8, lerp(1.4, .6, k)], [-.35, 1.55, -3.7], 38);
      n.put(lerp(-3.2, -1.5, e), -3.15, lerp(1.4, .85, e)); if (t < 1.5) n.walk(t, 9);
      const sl = ease(t, 1.6, 2.3); n.arm('L', 1.15, .15); n.arm('R', t > 2.6 && t < 5 ? 1.3 + S(t * 7) * .15 : .3, t > 2.6 ? 1 : .3); n.brow = .5; n.eyes = t > 6.6 ? 'happy' : 'open'; n.look(.15, 0);
      d.position.set(lerp(lerp(-2.4, -.8, e), -.45, sl), .88 + (1 - sl) * .18, -3.2);
      leo.look(lerp(.25, -.7, ease(t, 1.2, 1.8)), 0); leo.eyes = t > 1.5 && t < 6 ? 'wide' : 'open'; leo.mouth = t > 6.4 ? 'grin' : 'o'; leo.arm('L', .8, .9); leo.arm('R', .8, .9);
      wh.arm('L', .9, 1, -.2); wh.arm('R', .9 + ease(t, 5.4, 6) * .6, 1.2, -.1); wh.look(-.5, t > 5.4 ? Math.max(0, S(t * 5)) * .18 : 0); wh.eyes = t > 7.3 ? 'happy' : 'open';
    };
  } },
  shot04: { dur: 9, setup(w) {
    const leo = w.add(char('LEO')).put(0, -4.15).sit(), n = w.add(char('NAINAI')).put(-1.2, -3.5, .6), m = w.add(char('MOM')).put(1.25, -3.6, -.6);
    const scr = done => (x, W, H) => { x.fillStyle = '#eef4ff'; x.fillRect(0, 0, W, H); x.textAlign = 'center'; x.fillStyle = '#14295c'; x.font = 'bold 74px Arial'; x.fillText(done ? 'Application received' : 'Your application is ready', W / 2, 170); x.fillStyle = done ? '#2c9a58' : '#14295c'; x.fillRect(W / 2 - 290, 290, 580, 190); x.fillStyle = '#fff'; x.font = 'bold 110px Arial'; x.fillText(done ? 'SENT' : 'SUBMIT', W / 2, 425); };
    const lap = w.add(at(laptop(scr(false)), 0, .88, -3.3, Math.PI)); lap.light.intensity = .35;
    w.huds.push(hud({ t0: 5.2, x: .5, y: .17, w: 1050, big: true, title: 'APPLICATION SUBMITTED', lines: ['+25% QUEST PROGRESS'], bar: t => .5 + .25 * ease(t, 5.6, 7) }));
    const cf = confetti(w, 50, ['#5ee7ff', '#bff5ff', '#ffd95a'], [0, 1.9, -3.4]); let sent = false;
    return t => {
      if (t < 2.2) w.shot([.5, 1.62, lerp(-4.02, -3.92, t / 2.2)], [.02, 1.08, -3.12], 44); else { const k = ease(t, 2.2, 9); w.shot([lerp(-.4, .35, k), 1.95, lerp(.2, .8, k)], [0, lerp(1.6, 1.85, ease(t, 4.6, 5.4)), -3.8], 40); }
      const click = t > 4.8, j = click ? ease(t, 5, 5.5) : 0; if (click && !sent) { sent = true; lap.screen.redraw(scr(true)); }
      leo.arm('R', .95 - (t > 4.7 && t < 5 ? .12 : 0) + S(t * 6) * .02 + j * 1.6, lerp(.6, .3, j)); leo.arm('L', .8 + j * 1.6, lerp(.8, .3, j)); leo.look(0, .25 * (1 - j)); leo.eyes = click ? 'happy' : t > 4.2 ? 'closed' : 'open'; leo.mouth = click ? 'grin' : 'flat'; leo.brow = click ? 0 : -.5;
      const hug = ease(t, 5.8, 6.6); for (const [c, s, side] of [[n, -1, 'L'], [m, 1, 'R']]) { c.root.rotation.z = -s * -(.06 + hug * .06); c.root.position.x = s * (1.22 - hug * .16); c.root.position.y = click ? Math.abs(S(t * 7)) * .06 * (1 - hug) : 0; c.arm(side, .5 + j * .8, .4); c.arm(side === 'L' ? 'R' : 'L', .4 + j * 1.9 + S(t * 8) * .15 * j, .4); c.look(-s * .1, .12 * (1 - j)); c.eyes = click ? 'happy' : 'wide'; c.mouth = click ? 'grin' : 'flat'; }
      cf.update(t - 5.2);
    };
  } }
};
