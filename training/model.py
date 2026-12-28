"""Shared encoder with independent team and urgency classification heads."""
from __future__ import annotations

import torch
from torch import nn


class MultiTaskClassifier(nn.Module):
    def __init__(self, encoder: nn.Module, team_count: int, urgency_count: int, dropout: float = 0.1):
        super().__init__()
        self.encoder = encoder
        hidden_size = int(encoder.config.hidden_size)
        self.dropout = nn.Dropout(dropout)
        self.team_head = nn.Linear(hidden_size, team_count)
        self.urgency_head = nn.Linear(hidden_size, urgency_count)

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor):
        encoded = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        pooled = self.dropout(encoded.last_hidden_state[:, 0])
        return {
            "team_logits": self.team_head(pooled),
            "urgency_logits": self.urgency_head(pooled),
        }
