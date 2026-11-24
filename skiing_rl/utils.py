"""Small utilities shared by training scripts."""
import csv
import os
import random

import numpy as np


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
    except ImportError:
        pass


class CSVLogger:
    """Append one row per episode to a CSV file (small enough to commit)."""

    def __init__(self, path, fields):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.path = path
        self.fields = fields
        with open(path, "w", newline="") as f:
            csv.DictWriter(f, fieldnames=fields).writeheader()

    def log(self, **row):
        with open(self.path, "a", newline="") as f:
            csv.DictWriter(f, fieldnames=self.fields).writerow(row)
