#!/bin/bash
#SBATCH --mem=4G
#SBATCH --cpus-per-task=2
#SBATCH --time=00:45:00
set -euo pipefail
export PYTHONPATH="$PWD/sft" OPENBLAS_NUM_THREADS=1
exec python3 -u interp_sft/ablation/judge.py "$@"
