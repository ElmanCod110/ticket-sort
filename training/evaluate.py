"""Evaluate a saved baseline only on independently human-reviewed real messages."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import torch
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader
from transformers import AutoModel, AutoTokenizer

from training.data import TEAM_LABELS, URGENCY_LABELS, load_human_evaluation
from training.model import MultiTaskClassifier
from training.train import make_loader


@torch.no_grad()
def collect_predictions(model, loader, device):
    model.eval()
    truth = {"team": [], "urgency": []}
    predictions = {"team": [], "urgency": []}
    languages = []
    for batch in loader:
        truth["team"].extend(batch.pop("team_labels").tolist())
        truth["urgency"].extend(batch.pop("urgency_labels").tolist())
        languages.extend(batch.pop("languages"))
        inputs = {key: value.to(device) for key, value in batch.items()}
        output = model(**inputs)
        predictions["team"].extend(output["team_logits"].argmax(dim=1).cpu().tolist())
        predictions["urgency"].extend(output["urgency_logits"].argmax(dim=1).cpu().tolist())
    return truth, predictions, languages


def metric_block(truth, predictions, labels):
    return {
        "macro_f1": float(f1_score(truth, predictions, labels=list(range(len(labels))), average="macro", zero_division=0)),
        "accuracy": float(accuracy_score(truth, predictions)),
        "labels": {
            label: {
                "support": int(sum(value == index for value in truth)),
                "f1": float(f1_score(truth, predictions, labels=[index], average="macro", zero_division=0)),
            }
            for index, label in enumerate(labels)
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True, help="Human-reviewed real JSONL only")
    parser.add_argument("--output", type=Path, default=Path("artifacts/human-evaluation.json"))
    parser.add_argument("--batch-size", type=int, default=8)
    args = parser.parse_args()
    rows = load_human_evaluation(args.data)
    config = json.loads((args.checkpoint / "model_config.json").read_text(encoding="utf-8"))
    if config["team_labels"] != list(TEAM_LABELS) or config["urgency_labels"] != list(URGENCY_LABELS):
        raise ValueError("Checkpoint label mapping does not match this repository.")
    tokenizer = AutoTokenizer.from_pretrained(args.checkpoint / "tokenizer")
    encoder = AutoModel.from_pretrained(args.checkpoint / "encoder")
    model = MultiTaskClassifier(encoder, len(TEAM_LABELS), len(URGENCY_LABELS), config.get("dropout", 0.1))
    heads = torch.load(args.checkpoint / "heads.pt", map_location="cpu", weights_only=True)
    model.team_head.load_state_dict(heads["team_head"])
    model.urgency_head.load_state_dict(heads["urgency_head"])
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    loader = make_loader(rows, tokenizer, args.batch_size, config["max_length"], False)
    truth, predictions, languages = collect_predictions(model, loader, device)
    report = {
        "dataset_kind": "independent_human_labeled_real_evaluation",
        "records": len(rows),
        "overall": {
            "team": metric_block(truth["team"], predictions["team"], TEAM_LABELS),
            "urgency": metric_block(truth["urgency"], predictions["urgency"], URGENCY_LABELS),
        },
        "by_language": {},
        "checkpoint_warning": config.get("warning"),
        "interpretation": "Use this report for model-quality decisions only when the evaluation set is independently collected, human-labeled, and kept out of training and model selection.",
    }
    indices_by_language = defaultdict(list)
    for index, language in enumerate(languages):
        indices_by_language[language].append(index)
    for language, indices in sorted(indices_by_language.items()):
        report["by_language"][language] = {
            "records": len(indices),
            "team": metric_block([truth["team"][i] for i in indices], [predictions["team"][i] for i in indices], TEAM_LABELS),
            "urgency": metric_block([truth["urgency"][i] for i in indices], [predictions["urgency"][i] for i in indices], URGENCY_LABELS),
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
