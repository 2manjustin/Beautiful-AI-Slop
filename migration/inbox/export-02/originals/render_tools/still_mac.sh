#!/bin/bash
# Render one still on the MacBook:  bash still_mac.sh scene.blend out.png [samples=32] [960x540]
# The .blend must have its pictures packed (bpy.ops.file.pack_all()). Output is the raw render: run grade() on it afterwards.
L=/c/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4; B=/c/Windows/System32/OpenSSH; O="-o BatchMode=yes -o ConnectTimeout=8 -o ServerAliveInterval=10"; M=<mac-user>@<mac-address> K=$L/mac.lock; id=j$$_$RANDOM; W=brick_render/stills
[ -f "$1" ] || { echo "no such file: $1"; exit 2; }
$B/scp.exe -q $O "$(cygpath -m "$1")" $M:$W/$id.blend || { echo "Mac not reachable: use ../gpu.sh instead"; exit 3; }
for i in $(seq 1 300); do if mkdir $K 2>/dev/null; then trap 'rmdir $K 2>/dev/null' EXIT INT TERM; ok=1; break; fi; [ -n "$(find $K -maxdepth 0 -mmin +5 2>/dev/null)" ] && rmdir $K 2>/dev/null; sleep 1; done; [ "$ok" ] || { echo "mac lock timeout"; exit 75; }
timeout 240 $B/ssh.exe $O $M "cd ~ && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $W/still_mac.py -- \$HOME/$W/$id.blend \$HOME/$W/$id.png ${3:-32} ${4:-960x540} 2>&1" | grep -E "STILL|Error"
rmdir $K; trap - EXIT; $B/scp.exe -q $O $M:$W/$id.png "$(cygpath -m "$2")"; k=$?; $B/ssh.exe $O $M "rm -f $W/$id.blend $W/$id.png"; exit $k
