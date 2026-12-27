// pictures of Big Game, Small Ring. node uisp04.js (in this folder) -> scr/*.png. Bucket numbers 700x700
const {chromium}=require('playwright'),fs=require('fs');fs.mkdirSync('scr',{recursive:true});
const base=`<style>*{margin:0;box-sizing:border-box;font-family:Inter,Arial;font-weight:900}body{overflow:hidden;position:relative;text-align:center}</style>`;
const num=n=>`<body style="background:#FFC21E;color:#14161C"><div style="position:absolute;inset:22px;border:22px solid #14161C;border-radius:60px"></div><div style="font-size:150px;margin-top:70px;letter-spacing:-4px">WINGS</div><div style="font-size:400px;line-height:.9;letter-spacing:-22px">${n}</div></body>`;
const S={};for(let i=1;i<13;i++)S['n'+i]=[700,700,num(i)];
(async()=>{const b=await chromium.launch(),p=await b.newPage();for(const k in S){const [w,h,t]=S[k];await p.setViewportSize({width:w,height:h});await p.setContent(base+t);await p.screenshot({path:`scr/${k}.png`})}await b.close()})();
