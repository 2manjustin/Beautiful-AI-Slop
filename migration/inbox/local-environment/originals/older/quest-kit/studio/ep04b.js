import { char, world, hud, at, ease, lerp, dumplings, teapot, cup, group, steam } from './engine.js';
export default {
  shot02b: {
    dur: 8, world: {}, setup(w) {
      const leo = w.add(char('LEO')).put(-.42, -4.1, .1).sit(), wh = w.add(char('WHITFIELD')).put(.62, -4.1, -.1).sit();
      const nai = w.add(char('NAINAI')).put(-3, -3, 1.2);
      w.add(at(teapot(), .05, .88, -3.5)); w.add(at(group(cup()), .85, .88, -3.45));
      const plate = w.add(dumplings()); steam(w, .42, 1, -3.1);
      w.huds.push(hud({ t0: 5.3, t1: 7.8, x: .23, y: .17, w: 560, title: 'PARTY BOND +10', bar: t => lerp(.3, .8, ease(t, 5.6, 6.6)) }));
      return t => {
        const k = ease(t, 0, 8), inn = ease(t, 0, 1.1), sl = ease(t, 1.3, 2.2), z = ease(t, 3.1, 4);
        w.shot([lerp(-.7, .35, k), lerp(1.95, 1.8, k), lerp(1.1, .1, k)], [lerp(-.35, .05, z), 1.35, -3.7], 38);
        nai.put(lerp(-3, -1.5, inn), -3.05, lerp(1.5, .95, inn)); if (inn < 1) nai.walk(t, 10); else { nai.legL.rotation.x = nai.legR.rotation.x = 0; nai.body.position.y = 0; }
        const reach = lerp(1.1, 1.45, sl) * (1 - ease(t, 2.4, 3)); nai.arm('L', reach, .15); nai.arm('R', t > 3 ? .5 : reach * .9, t > 3 ? 1.3 : .15);
        nai.look(.15, .05 + Math.sin(t * 5) * .03); nai.eyes = t > 5.9 ? 'happy' : 'open'; nai.mouth = t > 5.9 ? 'grin' : 'smile';
        plate.position.set(lerp(lerp(-2.35, -.85, inn), .42, sl), lerp(1.05, .885, ease(t, .9, 1.3)), -3.1);
        wh.look(lerp(-.45, 0, ease(t, 5.8, 6.4)), t > 1.6 && t < 3.2 ? .22 : .02); wh.eyes = t > 1.6 && t < 3 ? 'wide' : t > 6 ? 'happy' : 'open';
        const g = ease(t, 3.3, 3.8) * (1 - ease(t, 5.8, 6.3)); wh.arm('R', .75 + g * .5 + Math.sin(t * 6) * .1 * g, .75 + g * .6, .1);
        leo.look(t < 3.2 ? -.45 : t < 6 ? .45 : 0, 0, Math.sin(t * 3) * .03); leo.mouth = t < 3 ? 'flat' : 'grin'; leo.eyes = t > 1.4 && t < 3 ? 'wide' : 'open';
        const d = ease(t, 6, 6.35); leo.arm('R', lerp(.75, 2.5, d), lerp(.75, .3, d), .1);
      };
    }
  }
};
