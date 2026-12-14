#!/bin/bash
#SBATCH --job-name=persona-score
#SBATCH --cpus-per-task=1
#SBATCH --mem=5G
#SBATCH --time=02:00:00
#SBATCH --array=0-1
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
arm=self
if [ "$SLURM_ARRAY_TASK_ID" = 1 ]; then arm=teacher; fi
if [ "$arm" = self ]; then
    python3 -u sft/batches.py "eval-base-runtime-$1-0" &
    baseline_pid=$!
fi
if [ "$1" = dev ]; then
    pids=()
    mapfile -t epochs < <(PYTHONPATH=sft python3 -c 'from evaluate import EPOCHS; print(*EPOCHS,sep="\n")')
    for e in "${epochs[@]}"; do
        python3 -u sft/batches.py "eval-$arm-dev-$e" &
        pids+=("$!")
    done
    status=0
    for pid in "${pids[@]}"; do wait "$pid" || status=1; done
    if [ "$arm" = self ]; then wait "$baseline_pid" || status=1; fi
    exit "$status"
fi
epoch=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[2]))[sys.argv[1]]["epoch"])' "$arm" "${SFT_RUN:-runs/sft}/selection-dev.json")
python3 -u sft/batches.py "eval-$arm-test-$epoch"

if [ "$arm" = self ]; then wait "$baseline_pid"; fi
