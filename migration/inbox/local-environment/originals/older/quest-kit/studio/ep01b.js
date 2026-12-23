import { char, world, hud, at, ease, lerp, cup, teapot, pitcher, dumplings, cyl, steam, card } from './engine.js';
export default { shot02b: { dur: 8, world: {}, setup(w) {
  const wh = w.add(char('WHITFIELD')).put(-.35, -4.15).sit(), leo = w.add(char('LEO')).put(3, -2.9, -1.4);
  const guest = w.add(char('GUEST', { top: '#8a6fb0', style: 'bun' })).put(3.9, -4.15).sit();
  w.add(at(cup(), .3, .92, -3.4)); w.add(at(teapot(), -.8, .88, -3.15)); w.add(at(dumplings(), -.3, .88, -3.1)); steam(w, -.3, .95, -3.1);
  w.add(at(card('TABLE 6', .3, .18), .72, .98, -3.0));
  const p = leo.hold('R', pitcher(), 0, -.5, 0), water = w.add(cyl(.014, .018, .36, '#9fdcff', { transparent: true, opacity: .75, emissive: '#3a8fc0', emissiveIntensity: .4 }));
  water.position.set(.31, 1.14, -3.4);
  w.huds.push(hud({ t0: 4.1, t1: 7.8, x: .15, y: .12, w: 500, title: 'SIDE QUEST COMPLETE', lines: ['+5 XP'] }));
  return t => {
    const a = ease(t, 0, 1.2), pour = ease(t, 1.5, 2) * (1 - ease(t, 3.3, 3.8)), up = 1.15 - .12 * pour, b = .35;
    leo.put(lerp(3, 1.25, a), -2.95, lerp(-1.4, -1.05, ease(t, 3.6, 4.2)));
    if (t < 1.2) leo.walk(t, 9); else { leo.legL.rotation.x = leo.legR.rotation.x = 0; leo.body.position.y = t > 4.1 ? Math.abs(Math.sin((t - 4.1) * 6)) * .06 * (1 - ease(t, 4.6, 5.2)) : 0; }
    leo.arm('R', up, b); p.rotation.x = up + b + pour * .95; leo.arm('L', .2 + .15 * Math.sin(t * 2), .4, .1);
    water.visible = pour > .85; leo.look(-.15, .2 * pour); leo.eyes = t > 4.2 && t < 5.4 ? 'happy' : 'open'; leo.mouth = t > 4 ? 'grin' : 'smile';
    wh.look(lerp(.15, .55, a), .12 * pour, t > 5 ? .06 * Math.sin(t * 2) : 0); wh.arm('L', .75 + .55 * ease(t, 4.8, 5.3) * (1 - ease(t, 7, 7.6)), .8); wh.arm('R', .75, .75 + .08 * Math.sin(t * 2)); wh.eyes = t > 6.8 ? 'happy' : 'open';
    guest.look(.2 * Math.sin(t)); const k = ease(t, 0, 8); w.shot([lerp(-.7, .15, k), 1.95, lerp(.9, .1, k)], [lerp(.5, .4, k), 1.38, -3.6], 40);
  };
} } };
