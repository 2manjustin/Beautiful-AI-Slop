# d1: the door swung through the teacher in pictures 1-4: start on her step out (5-8, each shown twice)
cd /tmp/e16/film/d1/graded; for k in 5 6 7 8; do cp 000$k.png /tmp/w/dd$k.png; done
i=1; for k in 5 5 6 6 7 7 8 8; do cp /tmp/w/dd$k.png 000$i.png; i=$((i+1)); done
