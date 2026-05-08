import logging

import torch.nn as nn

LOGGER = logging.getLogger(__name__)


class Trainer:
    """Generic supervised trainer (dataloaders + optimizer loop).

    For PPO portfolio training, use ``src.training.ppo_train.train_ppo``.
    """

    def __init__(
        self,
        model,
        train_dataloader,
        val_dataloader,
        optimizer,
        criterion=None,
        config=None,
    ):
        self.model = model
        self.train_dataloader = train_dataloader
        self.val_dataloader = val_dataloader
        self.optimizer = optimizer
        self.criterion = criterion if criterion is not None else nn.CrossEntropyLoss()
        self.epochs = config.epochs
        self.device = config.device

    def run(self):
        for epoch in range(self.epochs):
            self.train_epoch(epoch)
            self.validate_epoch(epoch)

    def train_epoch(self, _epoch):
        self.model.train()

        for _batch_index, (input_tensor, targets) in enumerate(self.train_dataloader):
            input_tensor = input_tensor.to(self.device)
            targets = targets.to(self.device)

            output = self.model(input_tensor)
            loss = self.criterion(output, targets)

            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()

    def validate_epoch(self, _epoch):
        self.model.eval()
