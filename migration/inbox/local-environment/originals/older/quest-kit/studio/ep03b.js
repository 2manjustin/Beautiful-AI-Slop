import { char, world, hud, ease, lerp, panel, steam, box, at } from './engine.js';
export default { shot02b: { dur: 8, world: { tables: false }, setup(w) {
  const cook = w.add(char('COOK')).put(-4.35, -4.75, .25), leo = w.add(char('LEO')).put(-2.75, -3.95, -.85);
  w.add(at(box(2.8, 1.16, .12, '#6b3d22'), -4.2, .58, -4.42));
  const pg = leo.hold('R', panel(.34, .44, (x, a, b) => { x.fillStyle = '#fffdf4'; x.fillRect(0, 0, a, b); x.fillStyle = '#334'; for (let i = 0; i < 9; i++) x.fillRect(110, 170 + i * 115, i % 3 == 2 ? 480 : 800, 26); x.strokeStyle = '#c22'; x.lineWidth = 30; x.beginPath(); x.moveTo(120, 420); x.lineTo(880, 700); x.stroke(); }), 0, -.5, .22);
  pg.rotation.x = -1.4; steam(w, -5.2, 1.35, -4.5);
  w.huds.push(hud({ t0: 4.5, t1: 7.9, x: .84, y: .13, w: 520, title: 'ATTACK MISSED', lines: ['0 DAMAGE'], color: '#ff5a5a' }));
  return t => {
    const k = ease(t, 0, 8), sag = ease(t, 4.5, 5.4), blink = ease(t, 4.3, 4.9);
    w.shot([lerp(-2.7, -3.3, k), 1.85, lerp(.4, -.7, k)], [-3.45, 1.6, -4.4], 38);
    leo.arm('R', lerp(1.25, .5, sag) + Math.sin(t * 3) * .04, .45); leo.arm('L', lerp(1.5 + Math.sin(t * 4) * .35, .1, sag), .5, lerp(.5, .05, sag));
    leo.look(lerp(.1 + Math.sin(t * 1.7) * .1, -.15, sag), lerp(.08, .25, ease(t, 7, 7.6))); leo.brow = sag > .5 ? -.8 : .5; leo.mouth = sag > .5 ? 'sad' : 'grin'; leo.eyes = t > 4.5 && t < 6 ? 'wide' : 'open';
    cook.arm('R', .9, 1.1); cook.arm('L', .9, 1.1); cook.mouth = 'flat'; cook.brow = .2; cook.eyes = t > 3 && t < 4.4 ? 'closed' : 'open';
    cook.look(.5 - .4 * Math.sin(blink * 3.14) + (t > 6 ? Math.sin(t * 6) * .12 : 0), .05, Math.sin(t) * .04);
  };
} } };
