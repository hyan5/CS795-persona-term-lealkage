#!/bin/bash
#SBATCH --job-name=persona-base
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=02:00:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
python3 sft/batches.py eval-base-dev-0 &
first=$!
python3 sft/batches.py eval-base-test-0 &
second=$!
result=0
wait "$first" || result=1
wait "$second" || result=1
exit "$result"
