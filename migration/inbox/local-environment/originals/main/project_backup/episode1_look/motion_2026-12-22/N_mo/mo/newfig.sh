# takes over the newest figures from N, whole files (old ones are kept in mo/old_fig_last)
cd "$(dirname "$0")/.."; N=../N; mkdir -p mo/old_fig_last; cp skill/scripts/{figure_e,figure_b,props_a,texb}.py shots.py mo/old_fig_last/
cp $N/skill/scripts/{figure_e,figure_b,props_a,texb}.py skill/scripts/; cp $N/shots.py .; for d in hair_black hair_grey; do cp -r $N/skill/scripts/$d/. skill/scripts/$d/; done; cp -r $N/skill/assets/texb/. skill/assets/texb/
