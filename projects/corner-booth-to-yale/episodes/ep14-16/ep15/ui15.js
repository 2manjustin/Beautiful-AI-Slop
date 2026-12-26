// screens of Episode 15. node ui15.js (in this folder); needs scr/sleep_raw.png (Episode 12)
const {chromium}=require('playwright');const fs=require('fs');
const L=(b,bg)=>`<html><style>*{margin:0;box-sizing:border-box;font-family:Inter,Arial;font-weight:900}body{width:1550px;height:910px;overflow:hidden;position:relative;background:${bg};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:30px}</style>${b}</html>`;
const ex=(t,bg,sub='AP CHEM')=>L(`<div style="font-size:250px;line-height:1">${sub}</div><div style="font-size:170px;line-height:1">FINAL</div><div style="font-size:210px;line-height:1;background:#fff;color:${bg};border-radius:50px;padding:10px 60px">${t}</div>`,bg);
const start=(press)=>L(`<div style="font-size:190px;line-height:1">AP CHEM FINAL</div><div style="font-size:230px;line-height:1.02;background:${press?'#0B7A35':'#22D868'};color:#fff;border-radius:60px;padding:50px 80px;box-shadow:${press?'0 0 0 6px #fff':'0 0 90px 30px #22D868, 0 0 0 12px #fff'};transform:scale(${press?.93:1})">START<br>EXAM</div>`,'#102A66');
const G=(n)=>L(`<div style="position:absolute;inset:0;background:#fff;color:#111;font-size:150px;line-height:.98;text-align:left;word-break:break-all;padding:20px 30px;overflow:hidden">${'G'.repeat(n)}</div>`,'#fff');
const S={noon_a:ex('12:00 PM','#C01019'),noon_b:ex('12:00 PM','#7A0A10'),t1158:ex('11:58','#0F4DBA'),t1159:ex('11:59 AM','#C01019'),starta:start(0),startb:start(1),timer:ex('59:59','#0E8F45','TIME LEFT'),timer60:ex('60:00','#102A66','TIME LEFT'),
 g0:G(1),g1:G(14),g2:G(40),g3:G(72),
 sub:L(`<div style="font-size:150px;line-height:1.02;background:#C01019;border-radius:36px;padding:20px 50px">EXAM AUTO-<br>SUBMITTED</div><div style="font-size:220px;line-height:1;color:#C01019">14 PAGES</div><div style="font-size:120px;line-height:1;color:#111">GGGGGGGGGG…</div>`,'#FFF4F0')};
const b64=f=>fs.readFileSync(f).toString('base64');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1550,height:910}});const shot=async(k,h)=>{await p.setContent(h);await p.screenshot({path:`scr/${k}.png`})};
for(const k in S)await shot(k,S[k]);
await p.setViewportSize({width:820,height:1700});
await shot('sleep8',`<html><style>*{margin:0;font-family:Inter,Arial;font-weight:900}</style><div style="position:relative;width:820px;height:1700px;overflow:hidden"><img style="position:absolute;inset:0;width:820px;height:1700px;object-fit:cover" src="data:image/png;base64,${b64('scr/sleep_raw.png')}"><div style="position:absolute;left:0;right:0;top:150px;text-align:center"><span style="display:inline-block;background:#fff;color:#0F2F7A;border-radius:34px;padding:22px 46px;font-size:150px;line-height:1.02">8 HRS<br>SLEEP 😴</span></div></div></html>`);
await p.setViewportSize({width:900,height:400});
for(const [k,c] of [['clk_a','#FF3A2C'],['clk_b','#4A0E0C']])await shot(k,`<body style="margin:0;background:#140506;width:900px;height:400px;display:flex;align-items:center;justify-content:center;font-family:'Liberation Mono';font-weight:900;font-size:270px;color:${c};letter-spacing:-6px">11:45</body>`);
await p.setViewportSize({width:400,height:400});
await shot('gmark',`<body style="margin:0;background:#C9141C;width:400px;height:400px;display:flex;align-items:center;justify-content:center;font-family:Inter,Arial;font-weight:900;font-size:330px;color:#fff">G</body>`);
await p.setViewportSize({width:360,height:640});
await shot('tick15',`<body style="margin:0;background:#FBFAF4;width:360px;height:640px;font-family:Inter,Arial;font-weight:900;color:#111;text-align:center"><div style="font-size:120px;margin-top:40px">LUNCH</div><div style="font-size:190px;line-height:1.1">x40</div><div style="height:18px;background:#111;margin:26px"></div><div style="height:18px;background:#111;margin:26px"></div><div style="height:18px;background:#111;margin:26px 120px 0 26px"></div></body>`);
await b.close()})();
