import { T, char, world, hud, at, ease, lerp, group, rbox, box, cyl, panel, book, dumplings, steam, phone, card, confetti, teapot } from './engine.js';
const pencil = () => { const p = cyl(.014, .014, .26, '#f0b428'); p.rotation.x = .5; return p; };
const napkin = i => { const p = panel(.34, .34, (x, w, h) => { x.fillStyle = '#fffdf6'; x.fillRect(0, 0, w, h); x.fillStyle = '#24407a'; x.font = 'bold 130px "Segoe Print",Arial'; x.fillText(['2x+5=17', 'y=mx+b', 'x²-9=0', 'a²+b²=c²'][i % 4], 90, 330, 840); x.fillText(['x=6', 'm=3', 'x=±3', 'c=13'][i % 4], 180, 610); }); p.rotation.set(-Math.PI / 2, 0, (i * 1.7) % .8 - .4); return p; };
export default {
  shot01: {
    dur: 8, world: {}, setup(w) {
      const leo = w.add(char('LEO')).put(-.6, -2.3), cu = w.add(char('CUSTOMER', { top: '#8a6f9e', hair: '#5a3a20' })).put(.95, -2.05, -.75);
      w.add(at(rbox(1.5, 1.02, .6, '#5b3018', .04), -.6, .51, -1.55)); w.add(at(rbox(1.65, .06, .72, '#8a5232', .02), -.6, 1.04, -1.55));
      const ns = []; for (let i = 0; i < 12; i++) { const n = napkin(i); n.position.set(-1.12 + (i % 3) * .03, 1.08 + i * .016, -1.5 + (i % 2) * .04); w.add(n); ns.push(n); }
      const cur = napkin(2); cur.position.set(-.55, 1.085, -1.45); w.add(cur); leo.hold('R', pencil(), 0, -.5, .1);
      w.huds.push(hud({ t0: 4.4, x: .19, y: .2, w: 560, title: 'PRACTICE TEST', lines: ['7 / 10'], bar: t => .6 + .1 * ease(t, 5, 5.8) }));
      return t => {
        const k = ease(t, .8, 4.2); w.shot([lerp(-.75, .1, k), lerp(2.15, 2.0, k), lerp(.75, 2.4, k) + t * .02], [lerp(-.65, .1, k), lerp(1.55, 1.6, k), -2], 40);
        ns.forEach((n, i) => n.visible = t * 1.7 > i - 3); leo.brow = .5; leo.mouth = 'flat'; leo.arm('R', .95 + Math.sin(t * 17) * .05, .75, -.15 + Math.sin(t * 9) * .07); leo.arm('L', .8, .8, -.1);
        const up = ease(t, 5.6, 6); leo.look(lerp(0, .5, up), lerp(.28, 0, up)); if (t > 5.9) { leo.mouth = 'smile'; leo.brow = 0; }
        const l = ease(t, 2.4, 3.6); cu.body.rotation.x = l * .16; cu.look(-.15, l * .2); cu.eyes = t > 3.8 ? 'wide' : 'open'; cu.mouth = t > 3.8 ? 'o' : 'flat'; cu.arm('L', .2, .2);
      };
    }
  },
  shot02: {
    dur: 8.5, world: {}, setup(w) {
      const leo = w.add(char('LEO')).put(0, -4.15).sit(), nai = w.add(char('NAINAI'));
      w.add(at(book(), .1, .93, -3.3, .1)); w.add(at(teapot(), .72, .88, -3.45));
      const d = w.add(dumplings()); steam(w, -.45, .95, -3.15); const bite = at(new T.Mesh(new T.SphereGeometry(.06, 16, 12), new T.MeshStandardMaterial({ color: '#f6e6c4' })), 0, -.52, .1); leo.hold('R', bite, 0, -.52, .1);
      w.huds.push(hud({ t0: 6.3, x: .76, y: .22, w: 520, title: 'BUFF', lines: ['+10 FOCUS'], big: true }));
      return t => {
        const a = ease(t, 0, 1.9); nai.put(lerp(-3.6, -1.5, a), -2.95, lerp(1.45, 1.05, ease(t, 1.5, 2.2))); if (a < .99) nai.walk(t, 9); else { nai.body.position.y = 0; nai.legL.rotation.x = nai.legR.rotation.x = 0; }
        const s = ease(t, 1.9, 2.6); nai.arm('L', 1.25 - ease(t, 3, 3.6) * .9, .25); nai.arm('R', 1.25 - ease(t, 2.6, 3.2) * 1.1, .25);
        d.position.set(lerp(nai.root.position.x + .65, -.45, s), lerp(1.15, .88, s), lerp(-2.75, -3.15, s)); nai.look(.2, .05); nai.mouth = 'smile';
        const n = ease(t, 2, 2.5), e = ease(t, 5.4, 6.1); leo.look(lerp(0, -.6, n) * (1 - e * .7), lerp(.35, .02, n)); leo.arm('L', .85, .8); leo.arm('R', lerp(.8, 1.35, e), lerp(.7, 1.75, e), -.15 * e); bite.visible = t > 5.2 && t < 6.2; leo.mouth = t > 6.2 ? 'grin' : 'smile'; if (t > 6.3) { leo.eyes = 'happy'; } else leo.eyes = 'open';
        const k = ease(t, 0, 8.5); w.shot([lerp(-1.1, -.15, k), 1.85, lerp(1.5, .2, k)], [lerp(-.6, -.35, k), 1.35, -3.7], 38);
      };
    }
  },
  shot02b: {
    dur: 9, world: {}, setup(w) {
      const leo = w.add(char('LEO')), mom = w.add(char('MOM')); const pl = group(); for (let i = 0; i < 5; i++) pl.add(at(cyl(.24, .17, .035, '#f7f4ec'), 0, i * .04, 0)); w.add(pl);
      mom.hold('R', card('$48.60', .4, .26), 0, -.56, .2).rotation.x = 1.2;
      w.huds.push(hud({ t0: 5.1, x: .5, y: .12, w: 600, title: 'MENTAL MATH', lines: ['COMBO x3'], color: '#ffd95a' }));
      return t => {
        const a = ease(t, 0, 1.3); mom.put(lerp(1.9, .8, a), -2, -.45); leo.put(lerp(-1.6, -.75, a), -2, .45); if (a < .98) { mom.walk(t); leo.walk(t); } else for (const c of [mom, leo]) { c.body.position.y = 0; c.legL.rotation.x = c.legR.rotation.x = 0; }
        mom.arm('R', 1.5 + Math.sin(t * 3) * .06, .55, -.1); mom.look(-.25, .04); mom.brow = .5; mom.mouth = t > 5.3 ? 'smile' : 'flat';
        leo.arm('L', 1, .75, -.2); leo.arm('R', 1, .75, -.2); const th = t > 2.9 && t < 4.1; leo.look(th ? .05 : .3, th ? -.25 : .05); leo.mouth = t > 5.2 ? 'grin' : 'flat'; leo.brow = th ? .6 : 0;
        const g = ease(t, 6.3, 7); pl.position.set(leo.root.position.x + .25, 1.2 - g * .05 + Math.sin(t * 5) * .01, -1.45); pl.scale.y = 1 + g * 1.6; if (t > 7.2) leo.eyes = 'wide', leo.mouth = 'o';
        const k = ease(t, 0, 9); w.shot([lerp(-.5, .35, k), 1.8, lerp(2.9, 2.2, k)], [0, 1.72, -2], 38);
      };
    }
  },
  shot03: {
    dur: 8, world: { set: 'gym' }, setup(w) {
      const cs = ['#a34b4b', '#4b7aa3', '#6b8f4e', '#b08a3a', '#7d5a9c'], st = []; let leo;
      for (let r = 0; r < 4; r++) for (let c = -2; c <= 2; c++) { const x = c * 2, z = -1 - r * 2.2; w.desk(x, z); const me = r === 0 && c === 0, p = w.add(me ? char('LEO') : char('S', { top: cs[(r * 2 + c + 7) % 5], hair: ['#3a2618', '#1b1a1c', '#8a5a2a'][(r + c + 5) % 3], style: ['neat', 'bun', 'messy'][(r * 2 + c + 5) % 3], seed: r * 5 + c })).put(x, z - .72).sit(); p.hold('R', pencil(), 0, -.5, .1); if (me) leo = p; else st.push(p); }
      w.huds.push(hud({ t0: .6, x: .8, y: .17, w: 500, title: 'TIME REMAINING', lines: [t => '00:04:' + String(59 - Math.floor(t)).padStart(2, '0')], color: '#ff9a5a' }));
      return t => {
        leo.arm('R', .85 + Math.sin(t * 19) * .05, .75, -.12 + Math.sin(t * 8) * .08); leo.arm('L', .8, .75); leo.brow = .7; leo.mouth = 'flat'; leo.sweat = t > 2; leo.look(Math.sin(t * 1.5) * .06, t > 5.9 ? .08 : .26); if (t > 5.9) leo.eyes = 'wide';
        st.forEach((p, i) => { p.mouth = i % 3 ? 'flat' : 'sad'; p.arm('R', .85 + Math.sin(t * 10 + i) * .04, .75); p.look(Math.sin(t + i) * .08, .25); });
        if (t > 3.6 && t < 5) w.shot([0, 4.1, -6.5 - (t - 3.6) * .5], [0, 4.4, -11.8], 32); else { const k = ease(t, 0, 8); w.shot([lerp(1.5, .35, k), lerp(2.5, 1.75, k), lerp(4.4, 1.3, k)], [0, 1.3, -1.8], 38); }
      };
    }
  },
  shot04: {
    dur: 8.5, world: {}, setup(w) {
      const leo = w.add(char('LEO')), mom = w.add(char('MOM')), nai = w.add(char('NAINAI')), ph = phone(); w.add(ph); const cf = confetti(w, 80, undefined, [0, 2, -2.4]);
      w.huds.push(hud({ t0: 5.1, x: .5, y: .17, w: 900, title: 'SAT CLEARED', lines: ['+20% QUEST PROGRESS'], big: true, color: '#ffd95a' }));
      return t => {
        const j = t > 2.6, hop = j ? Math.abs(Math.sin((t - 2.6) * 5)) * .32 * (1 - ease(t, 4, 5)) : 0, h = ease(t, 4, 4.7); leo.put(0, -2, 0, hop);
        mom.put(lerp(1.0, .9, h), lerp(-2.55, -2.1, h), lerp(-.35, -.7, h)); nai.put(-1.05, -2.35, .4, j ? Math.abs(Math.sin(t * 6)) * .06 : 0);
        ph.visible = t < 5; const u = ease(t, 2.6, 2.9); ph.position.set(-.1, 1.28 + hop + u * .0, -1.36); ph.rotation.x = -.5; if (j) ph.visible = false;
        leo.arm('R', lerp(1.05, 2.8, u), lerp(.75, .1, u), lerp(-.25, .15, u)); leo.arm('L', lerp(1.05, 2.8, u) * (1 - h * .6), lerp(.75, .1, u), lerp(-.25, .15, u)); leo.look(0, j ? -.05 : .25); leo.eyes = t > 4.2 ? 'happy' : j ? 'wide' : 'open'; leo.mouth = j ? 'grin' : 'flat'; leo.brow = j ? 0 : -.5;
        mom.arm('R', lerp(.3, 1.5, h), .4 * h, -.2 * h); mom.arm('L', lerp(.3, 1.2, h), .5 * h); mom.look(-.25, j ? 0 : .12); mom.mouth = j ? 'grin' : 'flat'; if (t > 6.4) mom.eyes = 'happy';
        const cl = j ? Math.sin(t * 18) * .13 : 0; nai.arm('L', 1.4, .5, -.25 + cl); nai.arm('R', 1.4, .5, -.25 + cl); nai.look(.25, j ? -.05 : .1); nai.mouth = j ? 'grin' : 'flat';
        cf.update(t - 5); w.flash = .5 * Math.max(0, 1 - Math.abs(t - 5.1) * 5); const k = ease(t, 0, 2.5), b = ease(t, 2.1, 3.2); w.shot([Math.sin(t * .4) * .35, 1.85, lerp(lerp(2.6, 1.4, k), 3.3, b)], [0, lerp(1.55, 2.0, b), -2], 38);
      };
    }
  }
};
