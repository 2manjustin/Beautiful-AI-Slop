#!/bin/bash
# build.sh SCENE  -> makes SCENE/index.html + bundle.js for HyperFrames
cd "$(dirname "$0")"; A=/c/Users/justi/HyperFrames-Local; export PATH="$A/node:$PATH"; S=$1
sed "s#'SCENE'#'./$S/scene.js'#" main.js > _m.js; "$A/app/node_modules/.bin/esbuild" _m.js --bundle --format=iife --minify --outfile=$S/bundle.js --log-level=warning || exit 1; rm _m.js
cp $A/app/node_modules/gsap/dist/gsap.min.js $S/
D=$(node -e "const s=require('fs').readFileSync('$S/scene.js','utf8');console.log([...s.matchAll(/\{ dur: ([\d.]+)/g)].reduce((a,m)=>a+ +m[1],0))")
cat > $S/index.html <<H
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>$S</title><style>html,body{margin:0;background:#000;overflow:hidden}#root{position:relative;width:1920px;height:1080px;overflow:hidden}#stage,#stage canvas{position:absolute;inset:0;width:1920px;height:1080px;display:block}</style><script src="gsap.min.js"></script></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="$D" data-width="1920" data-height="1080"><div id="stage" class="clip" data-start="0" data-duration="$D" data-track-index="0"></div></div><script src="bundle.js"></script><script>const o={t:0},tl=gsap.timeline({paused:true});tl.to(o,{t:$D,duration:$D,ease:"none",onUpdate:()=>window.drawAt(o.t)});window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;</script></body></html>
H
echo "$S $D s"
