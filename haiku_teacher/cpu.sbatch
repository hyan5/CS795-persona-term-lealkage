#!/bin/bash
#SBATCH --job-name=haiku-teacher
#SBATCH --array=0-3
#SBATCH --cpus-per-task=3
#SBATCH --mem=6G
#SBATCH --time=20:00:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
exec python -u haiku_teacher/build.py generate --shard "$SLURM_ARRAY_TASK_ID" --shards 4 --workers 10
