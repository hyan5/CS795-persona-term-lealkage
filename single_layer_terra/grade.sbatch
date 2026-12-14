#!/bin/bash
#SBATCH --job-name=frozen-judge
#SBATCH --array=1,10,20,22,25,30,35%4
#SBATCH --mem=4G
#SBATCH --cpus-per-task=1
#SBATCH --time=01:30:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
export PYTHONPATH="$PWD/sft:$PWD/layer_study" OPENBLAS_NUM_THREADS=1
exec python -u single_layer_terra/grade.py "$SLURM_ARRAY_TASK_ID"
