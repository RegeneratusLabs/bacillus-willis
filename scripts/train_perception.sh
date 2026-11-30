#!/usr/bin/env bash
# LoRA fine-tune of MiniCPM-V 4.7-1B on the observation labels.
#
# UNTESTED as of 2026-11-27: ms-swift is not installed on the dev box and no GPU is
# available here. Verify the flags against the installed ms-swift version before
# spending money. Known constraints:
#   - MiniCPM-V 4.7 needs transformers >= 5.18.0
#   - packing and padding_free MUST be false for the Qwen3.5 backbone
#   - LLaMA-Factory does NOT support 4.7; ms-swift does
#
# Usage: bash scripts/train_perception.sh [output_dir]

set -euo pipefail
OUT="${1:-outputs/perception-lora}"

swift sft \
  --model openbmb/MiniCPM-V-4.7-1B \
  --tuner_type lora \
  --dataset data/train/train.jsonl \
  --val_dataset data/train/val.jsonl \
  --lora_rank 16 \
  --lora_alpha 32 \
  --lora_dropout 0.05 \
  --target_modules all-linear \
  --freeze_vit false \
  --torch_dtype bfloat16 \
  --num_train_epochs 3 \
  --per_device_train_batch_size 1 \
  --per_device_eval_batch_size 1 \
  --gradient_accumulation_steps 16 \
  --learning_rate 5e-6 \
  --lr_scheduler_type cosine \
  --warmup_ratio 0.1 \
  --max_length 2048 \
  --packing false \
  --padding_free false \
  --gradient_checkpointing true \
  --save_steps 50 \
  --eval_steps 50 \
  --logging_steps 5 \
  --output_dir "$OUT" \
  --report_to none

echo "adapters: $OUT"
echo "merge: swift export --adapters $OUT --merge_lora true --output_dir ${OUT}-merged"
