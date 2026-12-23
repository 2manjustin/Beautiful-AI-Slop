import { char, world, hud, at, ease, lerp, tray, card, steam } from './engine.js';
export default { shot01b: { dur: 8, world: {}, setup(w) {
  const mom = w.add(char('MOM')).put(-.75, -1.9, .65), leo = w.add(char('LEO')).put(1.6, -1.9, -.6);
  const tr = w.add(tray()); steam(w, 1.0, 1.5, -1.3, 4);
  const cd = w.add(card('UBIQUITOUS', .62, .36));
  const g = w.add(char('GUEST', { top: '#4f6d8a' })).put(3.1, -4.15).sit(); g.eyes = 'open';
  w.huds.push(hud({ t0: 3.4, t1: 7.6, x: .85, y: .2, w: 470, title: 'COMBO x3', lines: ['VOCAB STREAK!'], bar: t => .4 + .6 * ease(t, 3.5, 4.4), color: '#ffd95a' }));
  return t => {
    const k = ease(t, 0, 8), walk = 1 - ease(t, .7, 1.3), go = ease(t, 7, 8), lx = lerp(.75, 1.9, walk) + go * .8, bob = Math.sin(t * 2.4) * .02;
    w.shot([lerp(.5, -.1, k), 1.95, lerp(2.7, 1.9, k)], [.02, 1.45, -1.9], 38);
    leo.put(lx, -1.9, lerp(-.6, .5, go));
    if (walk > .02 || go > .02) leo.walk(t); else { leo.legL.rotation.x = leo.legR.rotation.x = 0; leo.body.position.y = 0; }
    leo.arm('L', 1.5, .35, .1); leo.arm('R', t > 3.3 && t < 5.2 ? 1.1 + Math.sin(t * 9) * .12 : .2, .9, .1);
    tr.position.set(lx + .3, 1.5 + bob, -1.1); tr.rotation.z = Math.sin(t * 3) * .05;
    leo.look(-.25 + Math.sin(t * 1.3) * .06, 0, t > 3.6 && t < 5.2 ? -.1 : 0);
    leo.eyes = t > 4.9 ? 'happy' : t > 1.6 && t < 2.3 ? 'wide' : 'open'; leo.mouth = t > 4.9 ? 'grin' : 'flat'; leo.brow = t > 2.2 ? .6 : -.4;
    const up = ease(t, .1, .5) * (1 - ease(t, 5.4, 5.9));
    mom.arm('L', lerp(.3, 1.55, up), .35, .05); const pt = ease(t, 5.7, 6) * (1 - ease(t, 7.4, 7.9)); mom.arm('R', lerp(.2, 1.6, pt), lerp(1.2, .1, pt), .25 + pt * .5);
    cd.position.set(-.02, lerp(.8, 1.62, up) + bob, -1.05); cd.rotation.y = .1; cd.visible = up > .03;
    mom.look(.2 + Math.sin(t * 1.1) * .05, 0, t > 4 && t < 5.5 ? .12 : 0);
    mom.mouth = t > 5 && t < 5.6 ? 'flat' : 'smile'; mom.brow = t > 4.3 && t < 5.6 ? .7 : 0; mom.eyes = t > 4.4 && t < 5.4 ? 'wide' : 'open';
    g.look(Math.sin(t) * .25, 0); g.mouth = t > 4.5 ? 'grin' : 'smile';
  };
} } };
