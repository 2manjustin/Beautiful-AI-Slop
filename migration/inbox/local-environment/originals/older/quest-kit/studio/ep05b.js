import { char, world, hud, at, ease, lerp, laptop, teapot, rbox, group, cup } from './engine.js';
export default {
  shot00: { dur: 8, world: {}, setup(w) {
    const leo = w.add(char('LEO')).put(-.98, -3.0, 1.35), mom = w.add(char('MOM')).put(2.6, -2.5, -1.1);
    const lap = w.add(at(laptop((x, a, b) => { x.fillStyle = '#14295c'; x.fillRect(0, 0, a, b); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = 'bold 120px Arial'; x.fillText('DECISION', a / 2, b * .4); x.fillText('PENDING', a / 2, b * .65); }), .5, .88, -3.4, -.75));
    const cloth = leo.hold('R', rbox(.3, .05, .26, '#f2f2ea', .02), 0, -.5, .06);
    w.add(at(teapot(), .1, .88, -3.65));
    leo.mouth = 'flat'; leo.brow = -.6; leo.eyes = 'wide';
    const z2 = n => String(n).padStart(2, '0');
    w.huds.push(hud({ t0: .9, t1: 7.9, x: .5, y: .15, w: 640, title: 'DECISION IN', lines: [t => { const s = 600 - Math.floor(Math.max(0, t - 1)); return `00:${z2(Math.floor(s / 60))}:${z2(s % 60)}`; }] }));
    return t => {
      const k = ease(t, 0, 8), stop = ease(t, 4.4, 4.8) * (1 - ease(t, 6.3, 6.7)), wp = Math.sin(t * 7) * (1 - stop);
      w.shot([lerp(-.5, .35, k), lerp(1.75, 1.65, k), lerp(1.5, .35, k)], [lerp(-.1, .2, k), 1.4, -3.2], 40);
      leo.arm('R', .78 + wp * .12, .12, wp * .3); leo.arm('L', .3 + stop * .4, .3); leo.body.rotation.y = wp * .08;
      leo.look(lerp(-.1, -.35, stop), lerp(.22, .05, stop) + wp * .03); if (t > 6.5) leo.mouth = 'sad';
      const e = ease(t, .3, 2), walking = t > .3 && t < 2; mom.put(lerp(3.2, 1.6, e), -2.75, -1.0);
      if (walking) mom.walk(t); else { mom.legL.rotation.x = mom.legR.rotation.x = 0; mom.body.position.y = 0; }
      const g = ease(t, 2.1, 2.5) * (1 - ease(t, 4.3, 4.8)); mom.arm('R', .3 + g * .9 + Math.sin(t * 6) * .1 * g, .3 + g * .3); mom.arm('L', .5, 1.3); mom.look(Math.sin(t * 2) * .06 + .25, .08); mom.brow = t > 6 ? -.4 : .3;
    };
  } }
};
