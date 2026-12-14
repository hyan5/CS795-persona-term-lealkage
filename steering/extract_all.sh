#!/bin/bash
# one model, all sets it needs. base also reads the teacher texts, the dev pairs and the full sample set.
M=$1
set -e
python -u extract5.py --model $M --set pairs_test
python -u extract5.py --model $M --set samples_sub --pos R,RA,P3,PM
if [ "$M" = base ]; then
  python -u extract5.py --model base --set samples --pos RA
  for t in terra self haiku; do python -u extract5.py --model base --set teach_$t --pos R,RA,P3,PM; done
fi
