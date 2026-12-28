"""Train a two-head multilingual baseline on the prepared synthetic bootstrap set."""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader
from transformers import AutoModel, AutoTokenizer

from training.data import TEAM_LABELS, URGENCY_LABELS, grouped_train_validation_split
from training.model import MultiTaskClassifier


def read_records(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not rows:
        raise ValueError("Training dataset is empty.")
    for row in rows:
        if row.get("validation_status") != "ai_confirmed" or row.get("source") != "synthetic":
            raise ValueError("Training input must contain only ai_confirmed synthetic records.")
    return rows


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def make_loader(records, tokenizer, batch_size, max_length, shuffle):
    def collate(batch):
        encoded = tokenizer(
            [row["text"] for row in batch],
            padding=True,
            truncation=True,
            max_length=max_length,
            return_tensors="pt",
        )
        encoded["team_labels"] = torch.tensor([TEAM_LABELS.index(row["team"]) for row in batch])
        encoded["urgency_labels"] = torch.tensor([URGENCY_LABELS.index(row["urgency"]) for row in batch])
        encoded["languages"] = [row["language"] for row in batch]
        return encoded
    return DataLoader(records, batch_size=batch_size, shuffle=shuffle, collate_fn=collate)


@torch.no_grad()
def evaluate(model, loader, device):
    model.eval()
    team_true, team_pred, urgency_true, urgency_pred, languages = [], [], [], [], []
    for batch in loader:
        labels_team = batch.pop("team_labels").tolist()
        labels_urgency = batch.pop("urgency_labels").tolist()
        languages.extend(batch.pop("languages"))
        inputs = {key: value.to(device) for key, value in batch.items()}
        output = model(**inputs)
        team_true.extend(labels_team)
        urgency_true.extend(labels_urgency)
        team_pred.extend(output["team_logits"].argmax(dim=1).cpu().tolist())
        urgency_pred.extend(output["urgency_logits"].argmax(dim=1).cpu().tolist())

    def scores(y_true, y_pred, label_count):
        return {
            "macro_f1": float(f1_score(y_true, y_pred, labels=list(range(label_count)), average="macro", zero_division=0)),
            "accuracy": float(accuracy_score(y_true, y_pred)),
        }

    result = {
        "records": len(team_true),
        "team": scores(team_true, team_pred, len(TEAM_LABELS)),
        "urgency": scores(urgency_true, urgency_pred, len(URGENCY_LABELS)),
        "by_language": {},
    }
    grouped = defaultdict(list)
    for index, language in enumerate(languages):
        grouped[language].append(index)
    for language, indices in sorted(grouped.items()):
        result["by_language"][language] = {
            "records": len(indices),
            "team": scores([team_true[i] for i in indices], [team_pred[i] for i in indices], len(TEAM_LABELS)),
            "urgency": scores([urgency_true[i] for i in indices], [urgency_pred[i] for i in indices], len(URGENCY_LABELS)),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="Output of training.prepare")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/baseline"))
    parser.add_argument("--model-name", default="FacebookAI/xlm-roberta-base")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--max-length", type=int, default=192)
    parser.add_argument("--validation-fraction", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1 or args.max_length < 8:
        parser.error("epochs, batch-size, and max-length must be positive (max-length >= 8)")
    set_seed(args.seed)
    records = read_records(args.data)
    train_rows, validation_rows = grouped_train_validation_split(
        records, validation_fraction=args.validation_fraction, seed=args.seed
    )
    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    encoder = AutoModel.from_pretrained(args.model_name)
    model = MultiTaskClassifier(encoder, len(TEAM_LABELS), len(URGENCY_LABELS))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    train_loader = make_loader(train_rows, tokenizer, args.batch_size, args.max_length, True)
    validation_loader = make_loader(validation_rows, tokenizer, args.batch_size, args.max_length, False)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    team_loss = torch.nn.CrossEntropyLoss()
    urgency_loss = torch.nn.CrossEntropyLoss()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    best_score = -1.0
    history = []

    for epoch in range(1, args.epochs + 1):
        model.train()
        running_loss, batches = 0.0, 0
        for batch in train_loader:
            labels_team = batch.pop("team_labels").to(device)
            labels_urgency = batch.pop("urgency_labels").to(device)
            batch.pop("languages")
            inputs = {key: value.to(device) for key, value in batch.items()}
            optimizer.zero_grad(set_to_none=True)
            output = model(**inputs)
            loss = team_loss(output["team_logits"], labels_team) + urgency_loss(output["urgency_logits"], labels_urgency)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            running_loss += float(loss.detach().cpu())
            batches += 1

        metrics = evaluate(model, validation_loader, device)
        score = (metrics["team"]["macro_f1"] + metrics["urgency"]["macro_f1"]) / 2
        epoch_result = {
            "epoch": epoch,
            "train_loss": running_loss / max(batches, 1),
            "validation": metrics,
            "selection_score": score,
        }
        history.append(epoch_result)
        print(json.dumps(epoch_result, ensure_ascii=False))
        if score > best_score:
            best_score = score
            model.encoder.save_pretrained(args.output_dir / "encoder")
            tokenizer.save_pretrained(args.output_dir / "tokenizer")
            torch.save(
                {"team_head": model.team_head.state_dict(), "urgency_head": model.urgency_head.state_dict()},
                args.output_dir / "heads.pt",
            )
            config = {
                "model_name": args.model_name,
                "team_labels": list(TEAM_LABELS),
                "urgency_labels": list(URGENCY_LABELS),
                "max_length": args.max_length,
                "dropout": 0.1,
                "seed": args.seed,
                "training_records": len(train_rows),
                "validation_records": len(validation_rows),
                "validation_split_grouped_by": "scenario_id",
                "warning": "Validation data is synthetic and AI-screened; these metrics are development diagnostics, not real-world quality evidence.",
            }
            (args.output_dir / "model_config.json").write_text(
                json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            (args.output_dir / "best_validation_metrics.json").write_text(
                json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

    (args.output_dir / "training_history.json").write_text(
        json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Best synthetic validation mean macro-F1: {best_score:.4f}")
    print(f"Checkpoint saved to: {args.output_dir}")


if __name__ == "__main__":
    main()
