#!/usr/bin/env bash
# Overnight pipeline: wait for dataset prep to finish, then start YOLOv8n
# training on MPS. Logs go to logs/train_n.log.

set -euo pipefail
cd "$(dirname "$0")/.."

source .venv/bin/activate

DATASET_YAML="data/processed/dataset.yaml"
TRAIN_LOG="logs/train_n.log"
PREP_LOG="logs/prepare_dataset.log"

echo "[$(date '+%H:%M:%S')] overnight pipeline started"
echo "[$(date '+%H:%M:%S')] waiting for $DATASET_YAML to appear ..."

while [ ! -f "$DATASET_YAML" ]; do
    # if prepare crashed, bail out
    if ! pgrep -f "prepare_dataset.py" > /dev/null; then
        echo "[$(date '+%H:%M:%S')] prepare_dataset.py no longer running and yaml missing"
        echo "--- prepare log tail ---"
        tail -20 "$PREP_LOG"
        exit 1
    fi
    sleep 30
done

echo "[$(date '+%H:%M:%S')] dataset.yaml is ready. starting training."
python src/train.py --size n --epochs 50 --batch 16 --device mps 2>&1 | tee "$TRAIN_LOG"

echo "[$(date '+%H:%M:%S')] training finished"
