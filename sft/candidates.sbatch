#!/bin/bash
#SBATCH --job-name=persona-candidates
#SBATCH --array=0-1
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
set -eu
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
if [ "$SLURM_ARRAY_TASK_ID" = 0 ]; then
    python3 -u sft/batches.py judge-self
else
    python3 -u sft/batches.py teacher
    python3 -u sft/batches.py judge-teacher
fi
