#!/bin/bash
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=84G
#SBATCH --time=00:35:00
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"  # repository root
export CUBLAS_WORKSPACE_CONFIG=:4096:8
export PYTHONPATH="$PWD/sft" OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1
py=python
read -r uuid device_kind < <("$py" - <<'PYTHON'
import os
import torch

device = torch.cuda.get_device_properties(0)
allocation = os.environ.get("SLURM_TRES_PER_NODE", "").lower()
mig = "MIG" in device.name or any(profile in allocation for profile in ("1g.", "2g.", "3g.", "4g.", "7g."))
if mig:
    # Slurm assigns an individual compute instance. Physical UUID process lists
    # can include siblings. CUDA reports free memory on our visible instance.
    free, total = torch.cuda.mem_get_info(0)
    if free < 0.95 * total:
        raise RuntimeError(f"Allocated MIG instance busy: {free}/{total} bytes free")
print(device.uuid, "mig" if mig else "gpu")
PYTHON
)
if [[ "$device_kind" == gpu ]]; then
    apps=$(nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader)
    if grep -Fiq "${uuid#GPU-}" <<< "$apps"; then echo 'Allocated device occupied'; exit 1; fi
fi
exec "$py" -u interp_sft/ablation/run.py "$@"
