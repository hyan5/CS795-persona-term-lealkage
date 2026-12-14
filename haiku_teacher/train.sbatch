#!/bin/bash
#SBATCH --job-name=haiku-train
#SBATCH --array=0,1,10,20,22,25,30,35%7
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --cpus-per-task=4
#SBATCH --time=04:00:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false
exec python -u haiku_teacher/experiment.py train --layer "$SLURM_ARRAY_TASK_ID"
