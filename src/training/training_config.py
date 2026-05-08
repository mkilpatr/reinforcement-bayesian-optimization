import os
import time
from typing import Any, Optional

from pydantic import Field, PositiveFloat, PositiveInt
from src.config.base_config import BaseConfig


class TrainingConfig(BaseConfig):
    """Training configuration settings."""

    device: Any = Field(
        default=None,
        description="Torch device; set in session if omitted.",
    )

    batch_size: PositiveInt = Field(
        default=64,
        description="Number of training examples used per batch.",
    )

    epochs: PositiveInt = Field(
        default=10,
        description="Number of full passes over the training dataset.",
    )

    learning_rate: PositiveFloat = Field(
        default=0.001,
        description="Learning rate for training.",
    )

    seed: Optional[int] = Field(
        default=None,
        description="Seed for random number generators.",
    )

    log_dir: str = Field(
        default=os.path.join("logs", time.strftime("%Y-%m-%d_%H-%M-%S")),
        description="Directory where logs are stored.",
    )

    project_name: str = Field(
        default=os.environ.get("PROJECT_NAME", "default"),
        description="Name of Weights & Biases project that contains experiments.",
    )

    run_name: str | None = Field(
        default=None,
        description="Name of Weights & Biases run (if not provided, Weights & Biases will generate a name).",
    )

    force: bool = Field(
        default=False,
        description="Ignore a dirty git working tree (proceed with caution).",
    )
