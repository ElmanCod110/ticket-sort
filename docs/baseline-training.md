# Baseline model training

This stage adds a reproducible experimental baseline. It does not declare the model production-ready.

## Data policy

The bootstrap training set is generated from the original Gemini pilot plus its independent AI review file. The preparation step calls the repository's conservative importer and retains only records marked `ai_confirmed`: the review must say `confirm`, both proposed labels must exactly match the original labels, and confidence must be at least 0.95.

Corrections, rejections, uncertain decisions, and low-confidence confirmations are excluded. The source JSONL and review JSONL are never rewritten.

This is still synthetic data screened by AI. It may be used for a first engineering experiment, but it is not ground truth and cannot support real-world quality claims.

## Run in Google Colab

A ready-to-run notebook is available at [notebooks/ticket_sort_baseline_training.ipynb](../notebooks/ticket_sort_baseline_training.ipynb). Open it in Google Colab, choose a GPU runtime, and run the cells from top to bottom. The notebook packages the checkpoint for download.


Use a GPU runtime if available. Clone the repository and install the separate training dependencies:

```bash
!git clone https://github.com/ElmanCod110/ticket-sort.git
%cd ticket-sort
!pip install -r requirements-colab.txt
```

Prepare the bootstrap dataset:

```bash
!python -m training.prepare \
  --source data/incoming/gemini/ticket_sort_gemini_pilot_001.jsonl \
  --decisions data/incoming/gemini/ticket_sort_pilot_001_ai_review.jsonl \
  --output /content/ticket_sort_train.jsonl \
  --manifest /content/ticket_sort_train_manifest.json
```

Train the shared multilingual encoder with two independent output heads:

```bash
!python -m training.train \
  --data /content/ticket_sort_train.jsonl \
  --output-dir /content/ticket-sort-baseline \
  --model-name FacebookAI/xlm-roberta-base \
  --epochs 3 \
  --batch-size 8 \
  --max-length 192 \
  --seed 42
```

The training loop selects the checkpoint using the mean of Team Macro F1 and Urgency Macro F1 on a scenario-disjoint synthetic validation split. It also reports metrics by language. These values are development diagnostics only.

## Independent evaluation

The final evaluation command deliberately rejects synthetic or AI-confirmed records. Its input must be a separate dataset whose records have `source: "real"` and `validation_status: "human_reviewed"`. Keep this dataset out of training, prompt generation, hyperparameter selection, and checkpoint selection.

```bash
!python -m training.evaluate \
  --checkpoint /content/ticket-sort-baseline \
  --data /content/human_eval.jsonl \
  --output /content/human-evaluation.json
```

The report contains Team and Urgency Macro F1, accuracy, per-label support/F1, and separate Persian, English, Arabic, and mixed-language sections where examples exist.

## Acceptance gate

Do not promote or describe the model as production-quality until an adequately sized, independently collected and human-labeled evaluation set demonstrates:

- Team Macro F1 >= 0.90
- Urgency Macro F1 >= 0.85
- Per-language results with sufficient support
- Reliable constrained JSON output in the eventual inference wrapper
- Offline CPU inference

If the independent evaluation misses the targets, stop release work and improve the dataset/model based on the error analysis. No final evaluation dataset is included in this pilot.

## Reproducibility and scope

The preparation manifest records hashes of the raw source and review files, counts, and class/language distributions. Splits are grouped by `scenario_id` to avoid placing related scenario variants in both training and validation. Training dependencies are separate from development/test dependencies; they are not required by the offline inference runtime.
