import { T, char, world, hud, at, ease, lerp, laptop, dumplings, teapot, steam, tray, card, pitcher, roundTable, cup, box } from './engine.js';
const S = Math.sin;
export default {
  shot02: { dur: 8, world: { tables: false }, setup(w) {
    const mom = w.add(char('MOM')).put(-4.0, -4.7, .25, .1), leo = w.add(char('LEO')).put(-1.75, -2.5, 2.6);
    w.add(at(roundTable(false), -.65, 0, -2.2)); const p = w.add(at(pitcher(), -.85, .83, -1.95));
    const held = pitcher(); held.visible = false; leo.hold('L', held, .17, -.43, -.17); held.rotation.x = 1.65;
    w.add(at(box(2.9, 1.16, .5, '#5b3018'), -4.2, .58, -4.52)); for (const q of [p, held]) q.traverse(m => m.material && (m.material.metalness = .3));
    steam(w, -4.8, 1.3, -4.4, 8); steam(w, -3.3, 1.3, -4.4, 6);
    w.huds.push(hud({ t0: 4.9, t1: 7.9, x: .79, y: .2, w: 560, title: 'SIDE QUEST', lines: ['REFILL TABLE 6'] }));
    return t => {
      const lean = ease(t, .2, .8); mom.root.rotation.x = .16 * lean; mom.eyes = 'open'; mom.arm('R', lerp(.4, 2.5, lean), .5 + S(t * 9) * .25 * (t < 3 ? 1 : 0), .25); mom.arm('L', .8, .7); mom.look(.3, .05);
      const sp = ease(t, 2.5, 3.2), tn = ease(t, 4.1, 4.7);
      leo.root.rotation.y = lerp(lerp(2.6, -.75, sp), .75, tn); leo.body.position.y = S(Math.PI * ease(t, 2.5, 3.1)) * .14;
      leo.eyes = t > 2.5 && t < 3.6 ? 'wide' : 'open'; leo.mouth = t > 3.6 ? 'grin' : 'flat'; leo.brow = t > 3.6 ? .5 : 0;
      const g = ease(t, 4.2, 4.8); leo.arm('L', lerp(.1, 1.15, g) + S(t * 3) * .03, .5 * g); leo.arm('R', .15 + sp * .25, .4 * sp);
      const got = t > 4.8; held.visible = got; p.visible = !got; held.rotation.x = 1.65;
      const k = ease(t, 2.4, 5.2); w.shot([lerp(-3.5, -1.9, k), 1.75, lerp(.2, 1.1, k)], [lerp(-3.6, -1.9, k), 1.45, -3.4], 42);
    };
  } },
  shot03: { dur: 8, setup(w) {
    const leo = w.add(char('LEO')), a = w.add(char('GUEST1', { top: '#8a3f5c', hair: '#4a2a18', style: 'bun' })).put(-3.3, -2.35).sit(), b = w.add(char('GUEST2', { top: '#3f6f7a', hair: '#222' , seed: 1 })).put(3.7, -2.05).sit();
    const tr = at(tray(), .6, 1.52, .72); leo.body.add(tr); const cd = at(card('UBIQUITOUS', .42, .26), -.42, 1.6, .78); cd.rotation.x = -.15; leo.body.add(cd);
    return t => {
      const k = ease(t, -1.5, 9.5), x = lerp(-3.7, 3.2, k), z = .75 + S(t * 1.3) * .4; leo.put(x, z, .8 - Math.cos(t * 1.3) * .35); leo.walk(t, 7);
      leo.arm('L', 1.35, .35, .15); leo.arm('R', 1.25, .45, -.05); tr.rotation.z = S(t * 3.5) * .1; tr.position.y = 1.52 + S(t * 7) * .02;
      leo.look(-.25, t % 2.6 < 1.7 ? .12 : -.12); leo.eyes = t > 5.6 ? 'happy' : 'open'; leo.mouth = 'flat'; leo.brow = .4;
      for (const g of [a, b]) { g.look(Math.atan2(x - g.root.position.x, z - g.root.position.z) * .8, -.05); g.eyes = 'happy'; g.mouth = 'grin'; }
      w.shot([x + .7, 1.75 + S(t) * .04, 4.6], [x + .15, 1.35, 0], 38);
    };
  } },
  shot03b: { dur: 9, setup(w) {
    const leo = w.add(char('LEO')).put(2.15, -1.75, .9), mia = w.add(char('MIA', { top: '#f0a63a', hair: '#2a1a14', style: 'bun', scale: .78 })).put(3.7, -2.05, -.2, .16).sit();
    const tr = at(tray(), .5, 1.2, .62); leo.body.add(tr);
    const cd = at(card('TENACIOUS', .46, .28), -.28, 1.18, .68); mia.body.add(cd);
    w.huds.push(hud({ t0: 5.1, t1: 8.9, x: .81, y: .16, w: 560, title: 'VOCAB COMBO x3', lines: ['+5 MULTITASKING'] }));
    return t => {
      const slip = ease(t, 2.5, 3) * (1 - ease(t, 3.3, 3.8)), ok = t > 4.9;
      tr.rotation.z = -slip * .55 + S(t * 4) * .02; tr.position.y = 1.2 - slip * .25; leo.root.rotation.z = -slip * .14;
      leo.arm('L', 1.2 - slip * .3, .35); leo.arm('R', .35 + slip * 1.1, .4, slip * .3);
      leo.eyes = slip > .15 ? 'wide' : ok ? 'happy' : 'open'; leo.mouth = slip > .15 ? 'o' : ok ? 'grin' : 'smile'; leo.brow = slip > .15 ? -.7 : .3; leo.sweat = t > 2.6 && t < 4.8; leo.look(.15, .08);
      mia.arm('R', 1.35, .5); mia.arm('L', ok ? 2.5 + S(t * 12) * .25 : 1.2, ok ? .2 : .6); mia.look(-.45, -.12, S(t * 2) * .06); mia.eyes = ok ? 'happy' : slip > .3 ? 'wide' : 'open'; mia.mouth = ok ? 'grin' : 'smile';
      const k = ease(t, 0, 9); w.shot([lerp(2.3, 3.2, k), 1.95, lerp(2.6, 1.7, k)], [2.95, 1.3, -1.9], 38);
    };
  } },
  shot04: { dur: 9, world: { night: true, chairsUp: true }, setup(w) {
    const leo = w.add(char('LEO')).put(0, -4.15).sit(), lap = w.add(at(laptop(), 0, .88, -3.35, Math.PI)); lap.light.intensity = .45;
    w.add(at(teapot(), .65, .88, -3.2)); w.add(at(cup(), -.6, .92, -3.15));
    w.huds.push(hud({ t0: 5.2, t1: 9, x: .77, y: .3, w: 640, title: 'QUEST LOG UPDATED', lines: ['1. ACE THE SAT', '2. WRITE THE ESSAY', '3. GET RECRUITED'] }));
    return t => {
      const cr = ease(t, 1, 1.5) * (1 - ease(t, 2.7, 3.2)), hit = Math.abs(S(t * 8)) * cr * .12, see = ease(t, 5.1, 5.6);
      leo.arm('L', .75 + cr * .65 + hit, .75, -.45 * cr); leo.arm('R', .75 + cr * .65 + hit, .75, -.45 * cr);
      leo.look(see * .4 + S(t * .8) * .03, lerp(.18, -.06, see), cr * S(t * 4) * .08); leo.eyes = t > 5.2 && t < 6.2 ? 'wide' : cr > .5 ? 'closed' : 'open'; leo.brow = .5; leo.mouth = t > 6 ? 'grin' : 'flat';
      const k = ease(t, 0, 6); w.shot([lerp(-2.4, .25, k), lerp(2.4, 1.75, k), lerp(3.4, -.3, k)], [lerp(-.4, .35, k), 1.35, -3.9], 40);
    };
  } }
};
