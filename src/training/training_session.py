import logging
import os
import random

import numpy as np
import pandas as pd
import torch
import wandb
from src.datasets.feature_sets import build_feature_tensor
from src.training.trainer import Trainer
from src.training.training_config import TrainingConfig
from src.utils.helpers import df_to_ohlc_dict


LOGGER = logging.getLogger(__name__)


class TrainingSession:
    """TrainingSession is responsible for model training setup and configuration."""

    def __init__(self, config):
        self.config = config

    def start_experiment(self):
        self.seed_generators()
        self.configure_logging()
        self.create_directories()
        self.create_datasets()
        self.create_dataloaders()
        self.create_model()
        self.configure_device()
        self.create_optimizer()
        self.create_trainer()

    def seed_generators(self):
        if self.config.seed is not None:
            random.seed(self.config.seed)
            np.random.seed(self.config.seed)
            torch.manual_seed(self.config.seed)
            torch.cuda.manual_seed_all(self.config.seed)

    def configure_logging(self):
        if os.getenv("WANDB_API_KEY") is not None:
            # Only log to wandb if env var is set.
            wandb.login(key=os.getenv("WANDB_API_KEY"))
            self.wandb_run = wandb.init(
                project=self.config.project_name,
                name=self.config.run_name,
            )
            self.wandb_run.log(vars(self.config))
        else:
            print("\033[91mWANDB_API_KEY is not set, not tracking this experiment in Weights & Biases.\033[0m")
            self.wandb_run = None

    def create_directories(self):
        os.makedirs(self.config.log_dir, exist_ok=True)

    def create_datasets(self):
        # Load data:

        df_ohlc=pd.read_pickle("chip_stocks_3yr_ohlc.pkl")
        df_market=pd.read_pickle("spx_vix_3y.pkl")

        ohlc_dict, tickers = df_to_ohlc_dict(df_ohlc)


        ticker_tensor, macro_tensor, latent_tensor, dates, tickers = build_feature_tensor(ohlc_dict, df_market)
        # Split data into train and test:

        df_close = df_ohlc.xs('Close', level=1, axis=1)

        returns = df_close.pct_change().dropna()

        vol_daily = returns.std()
        vol_annual = vol_daily * np.sqrt(252)

        vol_annual.sort_values(ascending=False)

        split = int(len(returns) * 0.8)

        returns_train = returns.iloc[:split]
        returns_test  = returns.iloc[split:]
        self.dataset = None

    def create_dataloaders(self):
        self.train_dataloader = None
        self.val_dataloader = None

    def create_model(self):
        self.model = None

    def configure_device(self):
        self.config.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )
        # self.model.to(self.device)

    def create_optimizer(self):
        # self.optimizer = AdamW(self.model.parameters(), lr=self.config.learning_rate)
        self.optimizer = None

    def create_trainer(self):
        self.trainer = Trainer(
            model=self.model,
            train_dataloader=self.train_dataloader,
            val_dataloader=self.val_dataloader,
            optimizer=self.optimizer,
            config=self.config,
        )


def main():
    config = TrainingConfig.parse_args()
    session = TrainingSession(config)
    session.start_experiment()


if __name__ == "__main__":
    main()
