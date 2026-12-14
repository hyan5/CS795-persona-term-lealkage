#!/bin/bash
#SBATCH --job-name=frozen-terra
#SBATCH --array=1,10,20,22,25,30,35%7
#SBATCH --gres=gpu:1
#SBATCH --mem=42G
#SBATCH --cpus-per-task=4
#SBATCH --time=04:00:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
layer=${SLURM_ARRAY_TASK_ID:?}
old=${SFT_RUN:-runs/sft}
out=${SINGLE_LAYER_RUN:-runs/single_layer_terra}
export PYTHONPATH="$PWD/sft:$PWD/layer_study"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
exec 9>"$out/layer-$layer.lock"
flock 9
echo "b56ecfc3ff1d916bbb51fe197016423dafc12e22c54c56935eea52593eb1614d  $old/train-teacher.jsonl" | sha256sum -c -
py=python
"$py" -u single_layer_terra/train.py teacher --layers "$layer" --output-root "$out"
"$py" -u single_layer_terra/evaluate_layer.py "$layer"
