// Episode 2 Scene A "Dinner Rush" : six shots, picture only
import { T, char, servo, hud, at, ease, lerp, move, group, rbox, box, cyl, panel, book, dumplings, steam, teapot, paperBall } from '../engine2.js';
const L = (who, t, d, text) => ({ who, t, d, text });
const eq = (a, b) => panel(.34, .34, (x, w, h) => { x.fillStyle = '#fffdf6'; x.fillRect(0, 0, w, h); x.strokeStyle = '#e4dcc8'; x.lineWidth = 16; x.strokeRect(40, 40, w - 80, h - 80); x.fillStyle = '#24407a'; x.font = 'bold 150px "Segoe Print",Arial'; x.textAlign = 'center'; x.fillText(a, w / 2, 400, 860); x.fillText(b, w / 2, 700, 860); });
const pencil = () => { const p = cyl(.014, .014, .26, '#f0b428'); p.rotation.x = .5; return p; };
const ticket = () => panel(.2, .3, (x, w, h) => { x.fillStyle = '#fffaf0'; x.fillRect(0, 0, w, h); x.fillStyle = '#222'; x.font = 'bold 520px Arial'; x.textAlign = 'center'; x.fillText('47', w / 2, h * .48, 900); for (let i = 0; i < 3; i++) x.fillRect(140, h * .6 + i * 150, 740, 50); });
const bag = () => group(at(rbox(.34, .42, .22, '#b98a55', .02, { roughness: .9, clearcoat: 0 }), 0, .21, 0), at(rbox(.35, .07, .23, '#a67945', .02, { roughness: .9, clearcoat: 0 }), 0, .43, 0));
const counter = w => { w.add(at(rbox(2.5, 1.02, .6, '#5b3018', .04), -.15, .51, -1.55)); w.add(at(rbox(2.65, .06, .74, '#8a5232', .02), -.15, 1.04, -1.55)); };
const plates = (w, x, z) => { for (let i = 0; i < 4; i++) w.add(at(cyl(.17, .12, .02, '#f7f4ec'), x, 1.085 + i * .022, z)); };
const still = c => { c.body.position.y = 0; c.legL.rotation.x = c.legR.rotation.x = 0; };
const sillBox = w => w.add(at(rbox(2.9, 1.16, .66, '#6b3d22', .03), -4.2, .58, -4.63));
const bigTray = () => group(at(cyl(.36, .33, .03, '#b9c0c6', { metalness: .7, roughness: .25 }), 0, 0, 0), at(dumplings(), 0, .02, 0));
export default [
  { dur: 5.5, world: { tables: false }, lines: [L('LEO', .5, 2.2, 'Carry the two... x equals six.'), L('GARY', 3.2, 2, 'My order is number forty-seven.')], light: [[0, [-.55, 1.6, -2]], [3.1, [1.5, 1.7, -1.6]]],
    setup(w) {
      const leo = w.add(char('LEO')).put(-.55, -2.3), g = w.add(char('GARY')).put(1.55, -1.75, -.55); counter(w); plates(w, -1.15, -1.6);
      for (let i = 0; i < 6; i++) { const n = eq('x²-9=0', 'x=±3'); n.rotation.set(-Math.PI / 2, 0, (i * 1.7) % .7 - .3); n.position.set(-.1 + i * .012, 1.08 + i * .006, -1.6); w.add(n); }
      const cur = eq('2x+5=17', 'x=6'); cur.rotation.x = -Math.PI / 2; at(cur, -.55, 1.083, -1.45); cur.rotation.x = -Math.PI / 2; w.add(cur); leo.hold('R', pencil(), 0, -.5, .1); const tk = ticket(); g.hold('L', tk, 0, -.5, .16); tk.rotation.x = -1.4; g.eyes = 'tired'; g.mouth = 'sad'; g.brow = -.6;
      return t => { const k = ease(t, 0, 2.6), m = move(t, 2.7, 5.2, 0);
        w.shot([lerp(lerp(.5, 0, k), 1.15, m), lerp(lerp(2.35, 2, k), 1.85, m), lerp(lerp(3.1, 1.5, k), 1.25, m)], [lerp(lerp(.3, -.35, k), 1.35, m), lerp(1.5, 1.72, m), -1.9], 38);
        const up = move(t, 2.7, 3.2); leo.brow = .5 * (1 - up); leo.mouth = 'flat'; leo.arm('R', .95 + Math.sin(t * 17) * .05 * (1 - up), .75, -.15 + Math.sin(t * 9) * .07 * (1 - up)); leo.arm('L', .8, .8, -.1); leo.look(.6 * up, lerp(.3, 0, up), Math.sin(t * 2) * .03);
        g.arm('R', .05, .1); const r = move(t, 2.9, 3.6); g.arm('L', 1.35 * r, .55 * r); g.look(lerp(-.2, .25, r), .06, Math.sin(t * 1.3) * .04); g.body.rotation.x = .05; }; } },
  { dur: 6, world: { tables: false }, lines: [L('LEO', .35, .9, 'Order up!'), L('GARY', 4.2, 1.2, 'This is math.')], light: [[0, [-.4, 1.6, -2]], [1.4, [1.45, 1.6, -1.6]]],
    setup(w) {
      const leo = w.add(char('LEO')).put(-.45, -2.3), g = w.add(char('GARY')).put(1.55, -1.75, -.55), b = w.add(bag()), n = w.add(eq('2x+5=17', 'x=6')); counter(w); plates(w, -1.15, -1.6); g.eyes = 'tired'; g.mouth = 'flat'; leo.mouth = 'grin';
      return t => { const s = move(t, .4, 1.3), p = move(t, 1.7, 2.6), q = move(t, 3.3, 4.1, .02), m = ease(t, .9, 5.4);
        w.shot([lerp(.5, 1.0, m), lerp(2.0, 1.95, m), lerp(2.1, .55, m)], [lerp(.45, 1.42, ease(t, .6, 2.4)), lerp(1.4, 1.8, ease(t, .6, 3)), -1.8], 38);
        at(b, lerp(-.35, .85, s), 1.07, -1.42, .15 * s); leo.arm('R', .9, .5); leo.arm('L', lerp(.9, 1.3, s), lerp(.7, .1, s), lerp(-.2, .55, s)); leo.look(.5, .05); leo.body.rotation.z = -.06 * s;
        n.visible = p > .02; n.position.set(lerp(.85, 1.02, p), lerp(1.3, 1.66, p), lerp(-1.42, -1.02, p)); n.rotation.set(-.08, .12, Math.sin(t * 2.2) * .04);
        g.arm('R', 1.25 * Math.max(0, p), .75 * Math.max(0, p), -.05); g.arm('L', .1, .1); g.look(lerp(lerp(-.1, -.25, p), .42, q), lerp(lerp(.25, .02, p), .03, q), q * .05); g.brow = -.6; g.mouth = t > 3.2 ? 'flat' : 'sad'; }; } },
  { dur: 5.5, world: { tables: false }, lines: [L('MOM', .7, 1.8, 'SAT pop quiz! Ubiquitous.'), L('LEO', 2.8, 2.3, 'Found everywhere! Like your opinions.')], light: [[0, [-4.2, 1.9, -4.5]], [2.7, [-2.9, 1.7, -3.3]]],
    setup(w) {
      const mom = w.add(char('MOM')), leo = w.add(char('LEO')), tr = w.add(bigTray()); sillBox(w); const cd = panel(.42, .28, (x, a, b) => { x.fillStyle = '#fffdf2'; x.fillRect(0, 0, a, b); x.strokeStyle = '#2468cf'; x.lineWidth = 30; x.strokeRect(15, 15, a - 30, b - 30); x.fillStyle = '#222'; x.font = 'bold 150px Arial'; x.textAlign = 'center'; x.fillText('UBIQUITOUS', a / 2, b * .58, 900); }); w.add(cd);
      return t => { const u = move(t, .15, .75, .04), k = ease(t, 0, 5.2); w.shot([lerp(-3.2, -3.1, k), lerp(2.0, 1.9, k), lerp(.9, -.35, k)], [lerp(-3.9, -3.35, ease(t, 2, 4)), lerp(1.7, 1.65, k), -4.2], 40);
        mom.put(-4.5, -4.72, .12, lerp(-1.35, 0, u)); mom.arm('R', 1.5 * Math.max(0, u), .45); mom.arm('L', 1.25, .9, -.1); mom.look(lerp(.15, .45, ease(t, 2.2, 2.8)), .02, Math.sin(t * 3) * .04); mom.mouth = 'smile'; mom.brow = t > 3.8 ? .7 : 0; cd.position.set(-4.82, lerp(.6, 1.93, u), -4.05); cd.rotation.set(0, .15, Math.sin(t * 5) * .05);
        const a = ease(t, .9, 4.2), go = t > .9 && t < 4.1; leo.put(lerp(-.2, -2.75, a), -3.2, lerp(-1.35, -.45, move(t, 3.9, 4.6, 0))); if (go) leo.walk(t, 12); else still(leo); leo.arm('L', 1.15, .35, -.12); leo.arm('R', 1.15, .35, -.12); leo.look(lerp(.2, -.3, ease(t, 2.4, 3)), 0); leo.mouth = 'grin';
        const y = leo.root.rotation.y; tr.position.set(leo.root.position.x + Math.sin(y) * .72, 1.17 + leo.body.position.y, -3.2 + Math.cos(y) * .72); tr.rotation.z = Math.sin(t * 11) * (go ? .06 : .02); }; } },
  { dur: 6, world: { tables: false }, lines: [L('MOM', .3, 1.5, 'Correct. Table nine!'), L('LEO', 2.4, 1.4, 'That was an insult!'), L('MOM', 4.2, 1.4, 'That was vocabulary!')], light: [[0, [-4.3, 1.9, -4.5]], [2.3, [-2.5, 1.7, -3.2]], [4.1, [-4.3, 1.9, -4.5]]],
    setup(w) {
      const mom = w.add(char('MOM')).put(-4.5, -4.72, .12), leo = w.add(char('LEO')), tr = w.add(bigTray()); sillBox(w); const cd = w.add(panel(.42, .28, (x, a, b) => { x.fillStyle = '#fffdf2'; x.fillRect(0, 0, a, b); x.fillStyle = '#b81f24'; x.font = 'bold 190px Arial'; x.textAlign = 'center'; x.fillText('+1 POINT', a / 2, b * .6, 900); }));
      return t => { const b = ease(t, 3.8, 5.8), a = ease(t, .5, 1.8), tn = move(t, 1.9, 2.5, .12); w.shot([lerp(-3.0, -3.75, b), lerp(1.95, 1.9, b), lerp(-.1, -2.1, b)], [lerp(-3.3, -4.35, b), lerp(1.62, 1.82, b), -4.3], 40);
        leo.put(lerp(-2.75, -2.0, a), -3.1, lerp(1.35, -.45, tn)); if (t > .5 && t < 1.8) leo.walk(t, 12); else still(leo); leo.arm('L', 1.15, .35, -.12); leo.arm('R', 1.15, .35, -.12); leo.look(lerp(.1, -.35, tn), 0, t > 2.3 ? Math.sin(t * 6) * .04 : 0); leo.eyes = t > 2 ? 'wide' : 'open'; leo.brow = t > 2 ? -.5 : 0; leo.mouth = t > 2 ? 'o' : 'smile';
        const y = leo.root.rotation.y; tr.position.set(leo.root.position.x + Math.sin(y) * .72, 1.17 + leo.body.position.y, -3.1 + Math.cos(y) * .72); tr.rotation.z = Math.sin(t * 13) * .12 * Math.max(0, 1 - Math.abs(t - 2.3));
        const f = move(t, 3.9, 4.5); mom.arm('R', lerp(.9, 1.6, f), .5); mom.arm('L', 1.25 + .35 * ease(t, .2, .6) * (1 - ease(t, 1.6, 2)), .9 - .5 * ease(t, .2, .6) * (1 - ease(t, 1.6, 2)), -.1); cd.visible = t > 3.9; cd.position.set(-4.82, lerp(1.3, 1.93, f), -4.05); cd.rotation.set(0, lerp(3.1, .15, f), 0); mom.look(lerp(.45, .2, f), lerp(0, -.1, f), -.05 * f); mom.mouth = 'grin'; mom.eyes = t > 5.5 ? 'happy' : 'open'; mom.brow = .4; }; } },
  { dur: 5, world: {}, lines: [L('NAINAI', 1.7, 1.5, 'Brain food. Eat.'), L('LEO', 3.5, 1.1, 'Thanks, Nai Nai.')], light: [[0, [0, 1.4, -4]], [1.6, [-1.2, 1.4, -3]], [3.4, [0, 1.4, -4]]],
    setup(w) {
      const leo = w.add(char('LEO')).put(0, -4.15).sit(), nai = w.add(char('NAINAI')); w.add(at(book(), .1, .93, -3.3, .1)); w.add(at(teapot(), .72, .88, -3.45)); const d = w.add(dumplings()); steam(w, -.45, .95, -3.15);
      return t => { const a = ease(t, 0, 1.3); nai.put(lerp(-3, -1.4, a), -2.95, lerp(1.45, .95, ease(t, 1, 1.6))); if (a < .99) nai.walk(t, 10); else still(nai); const s = move(t, 1.2, 1.9); nai.arm('L', 1.25 - ease(t, 2.4, 3) * .9, .25); nai.arm('R', 1.25 - ease(t, 2, 2.6) * 1.1, .25);
        d.position.set(lerp(nai.root.position.x + .65, -.42, Math.max(0, s)), lerp(1.12, .88, Math.max(0, s)), lerp(-2.75, -3.12, Math.max(0, s))); nai.look(.1, .05, Math.sin(t * 2) * .04); nai.mouth = 'smile';
        const n = move(t, 1.8, 2.4); leo.look(-.6 * n, lerp(.38, 0, n)); leo.arm('L', .85, .8); leo.arm('R', .8, .9); leo.mouth = t > 3 ? 'grin' : 'flat'; leo.eyes = t > 4.5 ? 'happy' : 'open'; const k = ease(t, 0, 4.8); w.shot([lerp(-.9, -.35, k), lerp(2.15, 1.75, k), lerp(.9, -.9, k)], [lerp(-.7, -.15, ease(t, 2, 4.5)), lerp(1.2, 1.35, k), -3.8], 38); }; } },
  { dur: 6.5, world: {}, lines: [L('SERVO', 1.5, 2, 'Beep. I also want a brain.'), L('NAINAI', 4.5, 1.2, 'You want batteries.')], light: [[0, [1.2, 1.1, -2.2]], [4.4, [.55, 1.25, -2.3]], [5.7, [1.2, 1.1, -2.2]]],
    setup(w) {
      const leo = w.add(char('LEO')).put(0, -4.15).sit(), nai = w.add(char('NAINAI')), r = w.add(servo()); w.add(at(book(), .1, .93, -3.3, .1)); w.add(at(dumplings(), -.42, .88, -3.12)); steam(w, -.45, .95, -3.15);
      return t => { const a = move(t, 0, 1.3, .05), p = move(t, 3.8, 4.35, .05), pat = p * Math.abs(Math.sin(Math.max(0, t - 4.2) * 7)) * .1 * (1 - ease(t, 5.3, 5.8)); r.put(lerp(2.7, 1.25, a), -2.2, lerp(-.9, -.15, a)); r.look(lerp(0, -.35, ease(t, 1.1, 1.6)) * (1 - ease(t, 5.5, 5.9)), lerp(0, -.12, ease(t, 1.1, 1.6)) + pat * .5, .2 * move(t, 2.3, 2.8) * (1 - ease(t, 5.4, 5.9))); r.body.rotation.x = .07 * Math.sin(Math.min(1, t / 1.3) * 6.28); r.bow.rotation.z = p * 6.283; r.blink = t > 5.95 && t < 6.12 ? 1 : t > 4 ? -0 : 0;
        nai.put(.35, -2.35, .75); nai.arm('L', 1.62 * Math.max(0, p) - pat, .0, .25); nai.arm('R', .25, .3); nai.look(.15, lerp(.02, .18, ease(t, .9, 1.4))); nai.mouth = 'smile'; nai.brow = -.2; leo.look(.45, .05); leo.arm('L', .85, .8); leo.arm('R', .85, .8); leo.mouth = t > 5.5 ? 'grin' : 'smile';
        const k = ease(t, 0, 4.2), e = ease(t, 5.1, 6.2); w.shot([lerp(lerp(.9, .95, k), 1.2, e), lerp(lerp(1.75, 1.5, k), 1.22, e), lerp(lerp(1.7, .75, k), -.05, e)], [lerp(lerp(.85, .85, k), 1.15, e), lerp(1.05, 1.2, e), -2.3], 38); }; } }
];
