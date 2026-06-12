import torch
from torch import nn


class BiLSTMRecommender(nn.Module):
    def __init__(
        self,
        num_products: int,
        embedding_dim: int = 128,
        hidden_dim: int = 128,
        num_layers: int = 1,
        dropout: float = 0.2,
        num_contexts: int = 0,
        context_embedding_dim: int = 32,
    ):
        super().__init__()
        self.embedding = nn.Embedding(num_products + 1, embedding_dim, padding_idx=0)
        self.context_embedding = nn.Embedding(num_contexts + 1, context_embedding_dim, padding_idx=0) if num_contexts else None
        self.lstm = nn.LSTM(
            embedding_dim,
            hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(dropout)
        output_dim = hidden_dim * 2 + (context_embedding_dim if num_contexts else 0)
        self.output = nn.Linear(output_dim, num_products + 1)

    def forward(self, x: torch.Tensor, context_ids: torch.Tensor | None = None) -> torch.Tensor:
        embedded = self.embedding(x)
        _, (hidden, _) = self.lstm(embedded)
        last_hidden = torch.cat((hidden[-2], hidden[-1]), dim=1)
        if self.context_embedding is not None and context_ids is not None:
            context = self.context_embedding(context_ids)
            last_hidden = torch.cat((last_hidden, context), dim=1)
        return self.output(self.dropout(last_hidden))
