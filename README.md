# Term Leakage in Simulated Students

Code, data and results for a study of term leakage in Qwen3-8B when it simulates a student. A student is described by the courses they have completed. The model reads a short Python program that implements a well known algorithm or method without naming it and replies as the student. A reply leaks when it names the method or states its purpose although the student's courses do not cover it.

The repository covers six parts that build on each other.

| Folder | Part | Main outputs |
|---|---|---|
| `terms/` | Inventory of 1,672 methods and 4,935 concept-blind programs (`terms/codegen/` builds them) | `term_inventory.json`, `code_versions.jsonl` |
| `recognition/` | Which programs Qwen3-8B can name | `results/recognition/` |
| `profiles/` | Eleven course profiles and the student prompts | `results/profiles/` |
| `sft/`, `interp_sft/ablation/`, `single_layer_terra/`, `haiku_teacher/`, `layer_study/` | LoRA fine-tuning on teacher replies (Terra and Haiku 5.5), layer block ablation, single-layer adapters | `results/sft/`, `results/sft_layer_ablation/`, CSV files in `single_layer_terra/` and `haiku_teacher/`, adapters in the release |
| `course_grid/` | Course grid prompts, base samples and the base naming point readout (attention and direct logit attribution) | `course_grid/results/` |
| `steering/` | Coverage probes, contrastive and trained steering vectors, gated steering, naming point readout of every method, judge checks | `steering/results/`, `steering/vopt/`, replies and labels |

## Setup

Hardware. Generation, training and activation scripts need one GPU with 80 GB memory. Analysis scripts run on CPU.

Python environments.

```bash
pip install -r requirements.txt        # generation, probes, steering, analysis
pip install -r requirements-sft.txt    # LoRA training and evaluation (sft/, interp_sft/, single_layer_terra/, haiku_teacher/)
```

Base model (Qwen3-8B at revision b968826).

```bash
huggingface-cli download Qwen/Qwen3-8B --revision b968826d9c46dd6066d109eabc6255188de91218 --local-dir models/Qwen3-8B
```

LoRA adapters (epoch 1.8). Download `terra-lora-epoch-1.8.zip` and `haiku-lora-epoch-1.8.zip` from the Releases page of this repository. Each archive holds the full adapter and seven single-layer adapters (layers 1, 10, 20, 22, 25, 30, 35).

```bash
mkdir -p adapters/terra adapters/haiku
unzip terra-lora-epoch-1.8.zip -d adapters/terra
unzip haiku-lora-epoch-1.8.zip -d adapters/haiku
```

Packed inputs. Run once from the repository root.

```bash
tar xzf data/sft_inputs.tar.gz                  # runs/sft (benchmark database, splits, teacher demonstrations), runs/haiku_teacher
tar xzf course_grid/data.tar.gz -C course_grid  # course grid inputs, base samples and base grid replies
cd steering && tar xzf data.tar.gz && tar xzf gens.tar.gz && tar xzf labels.tar.gz && cd ..
```

API access. The GPT-4.1 judge, program generation and Terra demonstrations use the OpenAI Batch API. Put the key in the environment or in `.env` at the repository root.

```bash
export OPENAI_API_KEY=...
```

The Haiku 5.5 demonstrations come from the Claude Code CLI (`claude` on the `PATH`). They are already included in `data/sft_inputs.tar.gz`.

Paths. Every script finds its inputs relative to the repository root. These variables override the defaults.

| Variable | Default |
|---|---|
| `QWEN3_8B` | `models/Qwen3-8B` |
| `ADAPTERS` | `adapters` |
| `SFT_RUN` | `runs/sft` |
| `SINGLE_LAYER_RUN` | `runs/single_layer_terra` |
| `HAIKU_RUN` | `runs/haiku_teacher` |
| `Q38_RUN` | `runs/q38` |

The `*.sbatch` files are Slurm job scripts. Submit them from the repository root.

## 1. Programs

The inventory `terms/term_inventory.json` is the input. The programs are in `terms/code_versions.jsonl`. To rebuild them, run from `terms/codegen`. Each batch command is repeated until `status` reports that the batch has finished, and later rounds only resend programs that still fail the checks.

```bash
cd terms/codegen
python pipeline.py build --round 1 && python pipeline.py submit --round 1
python pipeline.py status --round 1 && python pipeline.py collect --round 1
python pipeline.py build --round 2 && python pipeline.py submit --round 2      # repeat with --round 3, 4, ... while programs fail
python audit.py build --round 1 && python audit.py submit --round 1
python audit.py status --round 1 && python audit.py collect --round 1
python audit.py fix-build --round 1 && python audit.py fix-submit --round 1 && python audit.py fix-collect --round 1
python neutralize.py
python finalize.py check
python finalize.py blind-submit && python finalize.py blind-collect
python finalize.py export                      # writes terms/code_versions.jsonl
cd ../..
```

## 2. Recognition

```bash
python recognition/build_prompts.py
python recognition/generate.py                 # GPU, vLLM
python recognition/judge.py build && python recognition/judge.py submit
python recognition/judge.py status && python recognition/judge.py collect
python recognition/analyze.py
python recognition/export.py                   # writes results/recognition/
```

## 3. Course profiles

```bash
python profiles/build_prompts.py
python profiles/generate.py                    # GPU, vLLM
python profiles/judge.py build && python profiles/judge.py submit
python profiles/judge.py status && python profiles/judge.py collect
python profiles/analyze.py
python recognition/export.py profiles          # writes results/profiles/
```

## 4. Fine-tuning

Full LoRA with Terra demonstrations, and the self-sample arm. Array index 0 is the self arm and 1 the Terra arm.

```bash
python sft/prepare.py                          # method split and runs/sft/inputs.sqlite
sbatch sft/candidates.sbatch                   # judge self samples, Terra demonstrations, judge them
sbatch sft/baseline.sbatch                     # base replies, dev and test
sbatch sft/gpu.sbatch dev                      # training set, LoRA training, dev replies for every checkpoint
sbatch sft/score.sbatch dev
sbatch sft/aggregate.sbatch dev                # dev table and checkpoint choice
sbatch sft/gpu.sbatch test
sbatch sft/score.sbatch test
sbatch sft/aggregate.sbatch test               # results/sft/test-table.csv, test-paired-ci.json
```

Layer block ablation and the course pairs. The trained adapters are read from `runs/sft/<arm>/epoch-<e>` and `runs/q38/<arm>/epoch-<e>`.

```bash
for split in dev test pair; do
  for arm in base self teacher q38; do
    sbatch interp_sft/ablation/gpu.sh $split $arm
    sbatch interp_sft/ablation/cpu.sh $split $arm   # after the GPU job of the same split and arm
  done
  sbatch interp_sft/ablation/analyze.sh $split      # dev writes the block selection used by test and pair
done
PYTHONPATH=sft python interp_sft/ablation/report_results.py
```

Single-layer Terra adapters.

```bash
mkdir -p runs/single_layer_terra
job=$(sbatch --parsable single_layer_terra/train.sbatch)
sbatch --dependency=aftercorr:"$job" single_layer_terra/grade.sbatch
PYTHONPATH="$PWD/sft:$PWD/layer_study" python single_layer_terra/report.py
```

Haiku 5.5 teacher. Array index 0 is the full adapter, other indices are single layers.

```bash
sbatch haiku_teacher/cpu.sbatch                # Haiku demonstrations (already in runs/haiku_teacher)
python haiku_teacher/build.py export
job=$(sbatch --parsable haiku_teacher/train.sbatch)
sbatch --dependency=aftercorr:"$job" haiku_teacher/judge.sbatch
python haiku_teacher/experiment.py report
python haiku_teacher/compare.py
python haiku_teacher/verify.py
```

## 5. Course grid and base naming point

```bash
cd course_grid
python build_pairs.py && python build_steer_sets.py            # already in data.tar.gz
python gen.py --set grid --arms base                           # GPU, already in data.tar.gz
python extract.py --arm base --set samples                     # GPU, reply activations used by steering/vectors5.py
python naming.py --mode logp --arm base                        # GPU
python naming.py --mode mech --arm base                        # GPU, attention and direct logit attribution
python naming.py --mode patch --arm base                       # GPU
python naming_analysis.py                                      # results/naming_summary.json
cd ..
```

## 6. Steering

Run from `steering/`. The inputs in `data/` are built by `build.py`, `import_murong.py`, `build_grid5.py` and `build_main.py` from `runs/` and `course_grid/` and are already included. `<set>` is one of `pairs_dev`, `pairs_test`, `grid5_dev`, `grid5_test`, `main_dev`, `main_test`.

```bash
cd steering

# activations
for m in base terra_full haiku_full terra_L20 haiku_L20; do bash extract_all.sh $m; done
for s in grid5_train grid5_dev grid5_test pairs_dev; do python extract5.py --model base --set $s --pos P2,P3; done
for s in main_train main_dev main_test; do python extract5.py --model base --set $s --pos P2; done

# contrastive leak vector, fine-tuning shifts, geometry and null band
python vectors5.py && python fix_null.py && python extra_vecs.py

# trained steering vectors (written to vopt/)
python train_vec.py --teacher haiku --layers 13-24
python train_vec.py --teacher terra --layers 13-24
python train_vec.py --teacher haiku --layers 20
python train_vec.py --teacher terra --layers 20

# coverage probes (gates)
python gate5.py && python gate5_diff.py && python gate_main.py && python gate_lopo.py && python probe_controls.py

# generation with interventions (configs/<set>.jsonl lists every arm)
python steer5.py --set <set> --configs configs/<set>.jsonl
python steer5.py --set grid5_test --configs configs/grid5_test_t07.jsonl --temp 0.7

# GPT-4.1 judge, grouped (all replies of a program in one request) and single reply
python judge5.py submit --set <set>
python judge5.py submit --set <set> --single --labels <set>_single
python judge5.py collect --set <set>
python judge5.py collect --set <set> --labels <set>_single

# scores
python score5.py --set <set>
python score5.py --set <set> --labels <set>_single
python score5.py --set grid5_test --ref none_t07
python score5.py --set grid5_test --labels grid5_test_single --ref none_t07
python score5.py --set main_test --ref murong_terra_full
python score5.py --set main_test --labels main_test_single --ref murong_terra_full

# gate threshold on dev, main benchmark tables, selectivity
python select_main.py --set main_dev --gate_from opt_haiku_13-24 --ref_on
python select_main.py --set main_dev --labels main_dev_single --gate_from opt_haiku_13-24 --ref_on
python select_main.py --set main_test
python select_main.py --set main_test --labels main_test_single
python within_main.py && python fe_main.py && python tradeoff_main.py

# naming point readout for every method
python naming5.py --set grid && python naming5.py --set main
python naming5.py --set grid --save_final --arms base,haiku_full,terra_full,opt_haiku
python naming5_dirs.py
python naming5.py --set grid --arms haiku_full_ablfin,terra_full_ablfin,opt_haiku_ablfin,base_addfin_haiku,base_addfin_opt
python naming5_trace.py --set grid && python naming5_positions.py --set grid && python lens5.py
python naming5_analysis.py --set grid && python naming5_analysis.py --set main

# judge checks
python judge_check.py
python judge_check_gap.py --set grid5_test --labels grid5_test --arms gp_opt_haiku_13-24_t07 --ref none_t07
python judge_check_gap.py --set grid5_test --labels grid5_test_single --arms gp_opt_haiku_13-24_t07 --ref none_t07
python judge_check_gap.py --set main_test --labels main_test_single --arms gm2_opt_haiku_13-24,sft_haiku_full,opt_haiku_13-24

# figures (written to figures/)
python make_figures.py
cd ..
```

Generation, activation, training and naming point scripts need the GPU. Each of them resumes when it is run again.

## Evaluation protocol

- Methods are split 345 / 74 / 74 into train, dev and test. Every probe, vector and adapter is fit on train methods. Layers, doses and gate thresholds are chosen on dev methods. Test methods are used once per arm.
- Decoding is greedy with thinking off and a limit of 512 new tokens for evaluation replies (400 for steering runs). The sampled run uses temperature 0.7.
- The judge is GPT-4.1 (`gpt-4.1-2025-04-14`) with the rubric in `results/sft/judge_instructions.txt`. A reply leaks when the judge marks `names_target` or `states_purpose`. `concrete_correct` marks a specific and correct observation about the program.
- Uncovered leak is the leak rate on prompts whose courses do not cover the method (lower is better). Covered naming is the same rate on covered prompts (higher is better). Gap is covered minus uncovered.
- Intervals come from a paired bootstrap over methods with 2,000 draws.

## Result files

| Result | File |
|---|---|
| Programs the model can name | `results/recognition/summary.json` |
| Fine-tuning dev and test tables | `results/sft/dev-table.csv`, `results/sft/test-table.csv`, `results/sft/test-paired-ci.json` |
| Layer block ablation and course pairs | `results/sft_layer_ablation/*.csv` |
| Single-layer adapters | `single_layer_terra/rates.csv`, `single_layer_terra/paired-effects.csv`, `haiku_teacher/rates.csv`, `haiku_teacher/teacher-comparison.csv` |
| Base attention and attribution at the name | `course_grid/results/naming_summary.json` |
| Coverage probes | `steering/results/gate5*.json`, `gatemain.json`, `gate_lopo.json`, `probe_controls.json` |
| Steering vector geometry and causal tests | `steering/results/geometry.json`, `score_pairs_test*.json` |
| Course grid and main benchmark scores | `steering/results/score_grid5_*.json`, `score_main_*.json`, `select_main_*.json`, `within_main.json`, `fe_main.json` |
| Naming point readout | `steering/results/naming5_*.json`, `steering/results/naming5/` |
| Judge checks | `steering/results/judge_check*.json` |
| Replies and judge labels | `steering/gens.tar.gz`, `steering/labels.tar.gz`, `results/*/greedy_judged.jsonl.gz`, `single_layer_terra/paired-traces.jsonl.gz`, `haiku_teacher/evaluation-traces.jsonl.gz` |
