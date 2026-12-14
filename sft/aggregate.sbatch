#!/bin/bash
#SBATCH --job-name=persona-table
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:15:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
run=${SFT_RUN:-runs/sft}
python3 sft/report.py "$1"
cp "$run/$1-table.csv" results/sft/
if [ "$1" = dev ]; then
    cp "$run/selection-dev.json" "$run/training-set.json" results/sft/
else
    cp "$run/test-paired-ci.json" results/sft/
fi
