# GPU runbook — tomorrow

**Status:** untested. There is no GPU on this machine and ms-swift was not installed here.
Every command below is the documented path as of 2026-11-27; the first rented hour is
for verifying it, not for a full run.

## What we are training

A LoRA on **MiniCPM-V 4.7-1B** that turns a three-frame strip into the observation JSON
(schema in `spec/observation.schema.json`, training targets in `data/train/`).

The 150-sample calibration set is a **pipeline test**, not a training set. One epoch on
150 records is minutes of compute and will overfit. The real run needs 5,000–10,000
auto-labelled strips; the point of tomorrow's first rental is to prove the loop end to end,
then scale the labels.

## Rent

| Provider | Card | Price | Use |
|---|---|---|---|
| RunPod | A100 40 GB | ~$2.09/h | default; 1B LoRA fits easily |
| RunPod | A6000 48 GB | ~$0.69/h | cheapest for a smoke test |
| Vast.ai | A100 80 GB | ~$1.73–2.19/h | if the 8B or 35B teacher is needed |

Budget: **$10–20** for the first session (smoke test + one short run).

## Steps

```bash
# 1. environment
python3.11 -m venv .venv && source .venv/bin/activate
pip install -U ms-swift "transformers>=5.18.0" torch --index-url https://download.pytorch.org/whl/cu124
python -c "import transformers; print(transformers.__version__)"   # must be >= 5.18.0

# 2. project + data
# copy the project directory (data/calibration and data/labels included; ~100 MB)
# or rsync it from the homelab box.

# 3. dataset
python scripts/build_training_jsonl.py
# -> data/train/train.jsonl, val.jsonl

# 4. smoke test (50 steps, then stop)
swift sft --model openbmb/MiniCPM-V-4.7-1B --tuner_type lora \
  --dataset data/train/train.jsonl --val_dataset data/train/val.jsonl \
  --lora_rank 16 --lora_alpha 32 --freeze_vit false \
  --num_train_epochs 1 --per_device_train_batch_size 1 \
  --gradient_accumulation_steps 4 --learning_rate 5e-6 \
  --max_length 2048 --packing false --padding_free false \
  --save_steps 25 --max_steps 50 --output_dir outputs/smoke

# 5. full short run
bash scripts/train_perception.sh outputs/perception-lora

# 6. merge
swift export --adapters outputs/perception-lora --merge_lora true \
  --output_dir outputs/perception-merged
```

## Verify before trusting

1. **Prompt format.** The JSONL uses `<image><image><image>` in the user content with
   `images: [...]`. Confirm that against the installed ms-swift template; a mismatch
   produces nonsense or a silent no-op.
2. **Loss is not the metric.** Evaluate on held-out samples with per-field agreement and
   the rubric scorer, not train loss. (Augury: train loss 0.068, task accuracy 8%.)
3. **Images per record.** Three images must actually be loaded. Log one batch and look.
4. **No test leakage.** The split is by `sample_id`; never move samples.

## Scaling to the full corpus

84 hours of video. At 1 observation every 3 s (3-frame strip), that is ~100,800
observations — roughly 300k images. A 1B model at ~1,500 tokens/image is ~450M prefill
tokens. On 8×H100 with vLLM that is **1–2 hours**, or **$60–120** at current rates.
A 35B-A3B teacher is ~3–5× slower and costs **$300–600**; only use it if the 1B labels
prove too weak.

Label only what you need first: 10,000 observations is ~10% of the corpus and will show
whether the task is learnable. Do not label all 84 hours before the first evaluation.

## Model choice at inference

- **Shipped:** 1B Q4 GGUF + mmproj (1.6 GB total), CPU.
- **Teacher / hard cases:** 35B-A3B on the rented GPU, same tokeniser, same prompt.
- The decision layer is model-agnostic (`spec/decision.schema.json`); the default is
  MiniCPM5-2B, and it can be swapped after evaluation.

## Known failure points

| Symptom | Cause | Fix |
|---|---|---|
| `Processor was not found` | transformers < 5.18 | upgrade |
| context/token mismatch | `max_slice_nums` / `downsample_mode` | 36 image, 1 video; pass to both template and generate |
| OOM at batch 1 | 8B QLoRA on 24 GB | use 40 GB+, or 1B |
| training runs but output is garbage | image tokens not inserted | inspect one formatted sample |
| 4.7 unsupported by LLaMA-Factory | toolchain | use ms-swift |
| `unrecognized arguments: --train_type` | flag is `--tuner_type` | use `--tuner_type lora` |
