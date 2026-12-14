#!/bin/bash
#SBATCH --job-name=haiku-eval
#SBATCH --array=0,1,10,20,22,25,30,35%4
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
#SBATCH --time=04:00:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false

exec python -u haiku_teacher/experiment.py judge --layer "$SLURM_ARRAY_TASK_ID"
