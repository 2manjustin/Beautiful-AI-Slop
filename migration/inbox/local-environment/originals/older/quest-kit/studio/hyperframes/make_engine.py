# builds engine2.js from ../engine.js (the old engine is left alone)
import re
s=open('../engine.js',encoding='utf-8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
R("new T.MeshStandardMaterial({ color, roughness: .38, metalness: .02, ...o })","new T.MeshPhysicalMaterial({ color, roughness: .42, metalness: .0, clearcoat: .55, clearcoatRoughness: .28, envMapIntensity: .55, ...o })")
R("bevelSegments: 4","bevelSegments: 7")
R("  COOK: {","  GARY: { top: '#97773f', hair: '#46301f', style: 'bald', legs: '#75593a', coat: 1 },\n  COOK: {")
R("rbox(.64, .6, .58, SK, .09)","rbox(.64, .6, .58, SK, .13)")
R("  if (L.style === 'hat') {","  if (L.style === 'bald') { for (const s of [-1, 1]) hb(.07, .26, .34, s * .335, .34, -.08, .034); hb(.56, .24, .07, 0, .33, -.29, .034); }\n  else if (L.style === 'hat') {")
R("  if (L.bow) {","  if (L.coat) { body.add(at(box(.2, .3, .02, '#efe6d2'), 0, 1.46, .232)); for (const s of [-1, 1]) { const l = at(rbox(.17, .36, .05, '#86683a', .02), s * .15, 1.42, .245); l.rotation.z = s * .3; body.add(l); body.add(at(rbox(.22, .05, .03, '#86683a', .012), s * .25, 1.0, .24)); } for (let i = 0; i < 3; i++) body.add(at(ball(.026, '#5a4326'), 0, .9 + i * .14, .235)); body.add(at(rbox(.9, .42, .5, L.top, .06), 0, .74, 0)); }\n  if (L.bow) {")
# C-shaped toy hand
R("const hand = at(rbox(.19, .17, .22, SK, .06), 0, -.4, .0);","const hand = shade(new T.Mesh(new T.TorusGeometry(.078, .044, 14, 26, 4.7), mat(SK))); hand.rotation.set(Math.PI / 2, 0, -.8); hand.scale.z = 1.9; at0(hand, 0, -.42, .02);")
R("export const group =","const at0 = (m, x, y, z) => m.position.set(x, y, z);\nexport const group =")
# tired eyes
R("        else { const k = ey === 'wide'","        else if (ey === 'tired') { x.fillStyle = '#fff'; x.beginPath(); x.ellipse(cx, cy + 8, 70, 52, 0, 0, 7); x.fill(); x.fillStyle = '#1d1512'; x.beginPath(); x.arc(cx, cy + 20, 32, 0, 7); x.fill(); x.fillStyle = '#d9a982'; x.beginPath(); x.ellipse(cx, cy - 22, 80, 44, 0, 0, 7); x.fill(); x.lineWidth = 12; x.beginPath(); x.moveTo(cx - 74, cy + 4); x.lineTo(cx + 74, cy + 4); x.stroke(); x.lineWidth = 8; x.strokeStyle = 'rgba(90,50,30,.5)'; x.beginPath(); x.arc(cx, cy + 40, 62, .5, 2.6); x.stroke(); x.strokeStyle = '#1d1512'; }\n        else { const k = ey === 'wide'")
s=s[:s.index('// ---------- render loop')]
s+=r'''
export function servo() {
  const root = new T.Group(), body = new T.Group(); root.add(body); const Wh = '#f2f2f0', G = '#9aa1a8';
  body.add(at(rbox(.62, .26, .5, Wh, .09), 0, .24, 0), at(rbox(.5, .42, .42, Wh, .09), 0, .56, 0), at(cyl(.09, .11, .1, G, { metalness: .5 }), 0, .8, 0));
  for (const s of [-1, 1]) for (const z of [-.15, .15]) { const c = at(cyl(.1, .1, .09, '#1c1d20', { roughness: .7 }), s * .27, .1, z); c.rotation.z = Math.PI / 2; body.add(c); }
  const tray = at(group(at(rbox(.56, .03, .34, G, .012, { metalness: .6, roughness: .25 }), 0, 0, 0)), 0, .52, .36); body.add(tray);
  for (const s of [-1, 1]) { body.add(at(rbox(.14, .16, .16, Wh, .05), s * .33, .66, .02), at(rbox(.1, .1, .36, Wh, .04), s * .34, .55, .18)); }
  const bow = new T.Group(); for (const s of [-1, 1]) { const b = at(rbox(.12, .11, .05, '#d32027', .025), s * .075, 0, 0); b.rotation.z = s * .18; bow.add(b); } bow.add(ball(.038, '#b3161d')); at(bow, 0, .72, .235); body.add(bow);
  const head = new T.Group(); head.position.set(0, .84, 0); body.add(head); head.add(at(rbox(.66, .5, .46, Wh, .13), 0, .25, 0), at(rbox(.52, .36, .04, '#0b0d12', .019, { roughness: .12 }), 0, .25, .225));
  for (const s of [-1, 1]) { const e = at(cyl(.1, .1, .06, G, { metalness: .5 }), s * .345, .25, 0); e.rotation.z = Math.PI / 2; head.add(e); }
  const em = new T.MeshBasicMaterial({ color: new T.Color('#49d3ff').multiplyScalar(1.05) }), ey = [-1, 1].map(s => { const m = new T.Mesh(new T.CircleGeometry(.052, 30), em); m.position.set(s * .115, .27, .248); head.add(m); return m; });
  const mo = new T.Mesh(new T.PlaneGeometry(.12, .016), em); mo.position.set(0, .15, .248); head.add(mo);
  const c = { name: 'SERVO', root, body, head, bow, talking: false, blink: 0 };
  c.look = (y, p = 0, r = 0) => head.rotation.set(p, y, r); c.put = (x, z, ry = 0, y = 0) => { root.position.set(x, y, z); root.rotation.y = ry; return c; };
  c.draw = t => { const b = c.blink || ((t + .7) % 2.9 < .12 ? 1 : 0); ey.forEach(m => m.scale.y = b ? .12 : 1); mo.visible = c.talking; mo.scale.y = 1 + 3 * Math.abs(Math.sin(t * 23)); };
  return c;
}
// late-settling move: small wind-up, quick middle, soft landing
export const move = (t, a, b, wind = .06) => { const k = clamp((t - a) / (b - a)); if (k <= 0) return 0; if (k < .18) return -wind * Math.sin(k / .18 * Math.PI); const u = (k - .18) / .82; return 1 - Math.pow(Math.max(0, 1 - u), 3.2); };
let gl, rt, quad, qs, qc, env;
export function start() {
  gl = new T.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); gl.setPixelRatio(1); gl.setSize(W, H); gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap; gl.toneMapping = T.ACESFilmicToneMapping; gl.toneMappingExposure = 1.12;
  rt = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 }); rt.depthTexture = new T.DepthTexture(W, H);
  const M = new T.ShaderMaterial({ depthTest: false, uniforms: { c: { value: rt.texture }, d: { value: rt.depthTexture }, n: { value: .05 }, f: { value: 60 }, F: { value: 4 }, A: { value: 16 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D c,d;uniform float n,f,F,A;
float Z(vec2 p){float z=texture2D(d,p).r;return n*f/(f-z*(f-n));}
float C(float z){return clamp(abs(z-F)-.45,0.,9.)/z*A;}
void main(){float z0=Z(u),r0=min(C(z0),15.);vec3 s=texture2D(c,u).rgb;float w=1.;for(int i=1;i<72;i++){float k=float(i),r=sqrt(k/72.)*15.,a=k*2.39996;vec2 p=u+vec2(cos(a),sin(a))*r/vec2(1920.,1080.);float z=Z(p),q=min(C(z),15.);if(z>z0)q=min(q,r0*1.2);float m=smoothstep(r-1.,r+1.,q);s+=min(texture2D(c,p).rgb,vec3(6.))*m;w+=m;}gl_FragColor=vec4(s/w,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  quad = new T.Mesh(new T.PlaneGeometry(2, 2), M); quad.frustumCulled = false; qs = new T.Scene(); qs.add(quad); qc = new T.Camera();
  const es = new T.Scene(); es.background = new T.Color('#2a130a'); const card = (c, i, x, y, z, w, h) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); };
  card('#ffd9a8', 9, -3, 4, 4, 3, 2); card('#ff8a4a', 5, 5, 2, 1, 1.2, 3); card('#ffb070', 4, -5, 1, -2, 1, 3); card('#ff5a2a', 4, 1, 4, -4, 3, 1);
  env = new T.PMREMGenerator(gl).fromScene(es, .03).texture;
}
const out = document.createElement('canvas'); out.width = W; out.height = H; const x = out.getContext('2d'), sm = document.createElement('canvas'); sm.width = W / 8; sm.height = H / 8; const sx = sm.getContext('2d');
export const canvas = out;
// spotlight + focus keys: [[time,[x,y,z]],...] ; light leaves .35s before the key time
const along = (keys, t) => { let p = keys[0][1]; for (let i = 1; i < keys.length; i++) p = mix3(p, keys[i][1], ease(t, keys[i][0] - .35, keys[i][0] + .25)); return p; };
export function prep(S) {
  const w = world(S.world || {}); w.scene.environment = env; w.scene.environmentIntensity = .55; w.hemi.intensity *= .34; w.key.intensity *= .38;
  const sp = w.spot = new T.SpotLight('#ffe0b4', 62, 12, .3, .75, 1.5); sp.castShadow = true; sp.shadow.mapSize.set(2048, 2048); sp.shadow.bias = -.0004; sp.shadow.normalBias = .02; sp.shadow.radius = 6; w.scene.add(sp, sp.target);
  w.upd = S.setup(w); return w;
}
export function draw(S, w, t, subs) {
  for (const c of w.chars) c.talking = false; let sub = null;
  for (const l of S.lines) if (t >= l.t && t < l.t + l.d + .25) { sub = l; const c = w.chars.find(c => c.name === l.who); if (c && t < l.t + l.d) c.talking = true; }
  w.tick.forEach(g => g(t)); w.upd(t); w.chars.forEach(c => c.draw(t));
  const p = along(S.light, t); w.spot.target.position.set(...p); w.spot.position.set(p[0] - 1.3, p[1] + 2.5, p[2] + 3.6); w.cam.updateMatrixWorld();
  const f = along(S.focus || S.light, t), v = new T.Vector3(...f).applyMatrix4(new T.Matrix4().copy(w.cam.matrixWorld).invert()); quad.material.uniforms.F.value = -v.z;
  gl.setRenderTarget(rt); gl.render(w.scene, w.cam); gl.setRenderTarget(null); gl.render(qs, qc);
  x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.drawImage(gl.domElement, 0, 0);
  sx.filter = 'blur(6px) brightness(.8) contrast(1.35)'; sx.drawImage(gl.domElement, 0, 0, sm.width, sm.height); x.globalCompositeOperation = 'screen'; x.globalAlpha = .32; x.drawImage(sm, 0, 0, W, H); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
  const g = x.createRadialGradient(W / 2, H / 2, H * .5, W / 2, H / 2, H * 1.1); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(8,2,0,.6)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  w.huds.forEach(h => drawHud(x, h, t));
  if (sub && subs) { x.font = '600 50px "Segoe UI",Arial'; x.textAlign = 'center'; x.lineWidth = 10; x.lineJoin = 'round'; x.strokeStyle = 'rgba(0,0,0,.85)'; x.fillStyle = '#fff'; x.strokeText(sub.text, W / 2, H - 70, W - 160); x.fillText(sub.text, W / 2, H - 70, W - 160); }
}
'''
open('engine2.js','w',encoding='utf-8').write(s)
