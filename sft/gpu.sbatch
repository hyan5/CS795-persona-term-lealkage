#!/bin/bash
#SBATCH --job-name=persona-lora
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=80G
#SBATCH --time=02:00:00
#SBATCH --array=0-1
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
run=${SFT_RUN:-runs/sft}
export HF_HOME="$run/hf" HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export TRITON_CACHE_DIR="$run/triton-$SLURM_ARRAY_TASK_ID" VLLM_CACHE_ROOT="$run/vllm-$SLURM_ARRAY_TASK_ID"
export OMP_NUM_THREADS=4
arm=self
if [ "$SLURM_ARRAY_TASK_ID" = 1 ]; then arm=teacher; fi
py=python
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
if [ "${1:-dev}" = dev ]; then
    flock "$run/matched.lock" bash -ec "if [ ! -f $run/training-set.json ]; then python3 sft/matched.py; fi"
    if [ ! -f "$run/$arm/TRAIN_DONE.json" ]; then
        "$py" -u sft/train.py "$arm"
    fi
    "$py" -u sft/evaluate.py "$arm" dev
else
    "$py" -u sft/evaluate.py "$arm" test
fi
