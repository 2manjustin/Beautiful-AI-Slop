import { T, char, world, hud, at, ease, lerp, laptop, dumplings, teapot, steam } from './engine.js';
// Engine smoke test and worked example for episode files.
export default {
  shot01: {
    dur: 4, world: {}, setup(w) {
      const leo = w.add(char('LEO')).put(0, -4.15).sit(), nai = w.add(char('NAINAI')).put(-1.45, -3.3, 1.1), mom = w.add(char('MOM')).put(1.35, -3.5, -.5), wh = w.add(char('WHITFIELD')).put(2.3, -2.9, -.5);
      const lap = w.add(at(laptop(), 0, .88, -3.35, Math.PI)); w.add(at(dumplings(), -.6, .88, -3.2)); steam(w, -.6, .95, -3.2);
      w.huds.push(hud({ t0: 1, x: .76, y: .24, title: 'TEST QUEST', lines: ['LINE ONE'], bar: t => t / 4 }));
      return t => { const k = ease(t, 0, 4); w.shot([lerp(-.6, .4, k), 1.9, 1.2], [0, 1.35, -3.6], 40); mom.arm('R', 2.4, .4); nai.arm('L', 1.3, .3); leo.look(0, .15); };
    }
  }
};
