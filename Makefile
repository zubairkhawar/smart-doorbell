# Smart Doorbell — one-word run commands.
# Usage: `make <target>`   (see `make help` for the full list)

PY := .venv/bin/python
STREAMLIT := .venv/bin/streamlit

.PHONY: help venv install prepare train train-all bench bias live video dash \
        init-bias fmt lint clean push

help:
	@echo "Smart Doorbell — targets:"
	@echo "  make venv         Create .venv virtualenv"
	@echo "  make install      Install requirements.txt into .venv"
	@echo "  make prepare      Download / prepare merged person+package dataset"
	@echo "  make init-bias    Scaffold data/bias_test/strata.csv template"
	@echo "  make train        Train YOLOv8n (50 epochs)"
	@echo "  make train-all    Train YOLOv8n + s + m"
	@echo "  make bench        Run benchmark suite -> results/benchmark_results.csv"
	@echo "  make bias         Run stratified bias evaluation"
	@echo "  make live         Launch webcam live-detection demo"
	@echo "  make video        Play detection over a recorded video (VIDEO=path.mp4)"
	@echo "  make dash         Launch Streamlit dashboard"
	@echo "  make fmt          Format code with ruff"
	@echo "  make lint         Lint with ruff"
	@echo "  make clean        Remove __pycache__ / .DS_Store / caches"
	@echo "  make push         git add -A && commit + push (MSG='...')"

venv:
	python3 -m venv .venv
	@echo "activate with: source .venv/bin/activate"

install:
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

prepare:
	$(PY) src/prepare_dataset.py

init-bias:
	$(PY) src/init_bias_test.py

train:
	$(PY) src/train.py --size n --epochs 50

train-all:
	$(PY) src/train.py --size all --epochs 50

bench:
	$(PY) src/benchmark.py

bias:
	$(PY) src/evaluate_bias.py

live:
	$(PY) src/detect_live.py

video:
	$(PY) src/detect_video.py --video $(VIDEO)

dash:
	$(STREAMLIT) run src/dashboard.py

fmt:
	$(PY) -m ruff format src notebooks

lint:
	$(PY) -m ruff check src

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '.DS_Store' -delete 2>/dev/null || true
	rm -rf .ruff_cache .pytest_cache

push:
	git add -A
	git commit -m "$(MSG)" || true
	git push
