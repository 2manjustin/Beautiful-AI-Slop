import shots from 'SCENE'; import { start, prep, draw, canvas } from './engine2.js';
const subs = new URLSearchParams(location.search).get('subs') !== '0', total = shots.reduce((a, s) => a + s.dur, 0); document.getElementById('stage').append(canvas);
start(); const W = []; const at = T => { let t = Math.max(0, Math.min(T, total - 1e-4)), i = 0; while (t >= shots[i].dur) t -= shots[i++].dur; draw(shots[i], W[i] ||= prep(shots[i]), t, subs); };
window.drawAt = at; window.__W = W; window.sceneLength = total; at(0);
window.addEventListener('hf-seek', e => at(e.detail?.time ?? window.__hfThreeTime ?? 0));
