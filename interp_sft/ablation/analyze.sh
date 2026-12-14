#!/bin/bash
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:10:00
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 PYTHONPATH="$PWD/sft"
exec python3 -u interp_sft/ablation/analyze.py "$1"
