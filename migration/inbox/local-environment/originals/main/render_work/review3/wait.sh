cd "D:/AI slop for claude/render_work/swarm/look4/E2_v3/finals"; M="D:/AI slop for claude/render_work/review3/mark"
until [ -n "$(find . -maxdepth 2 -name check.json -newer "$M")" ]; do sleep 10; done; find . -maxdepth 2 -name check.json -newer "$M"
