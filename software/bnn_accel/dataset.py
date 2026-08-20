"""Dataset loader for preprocessed 32 x 32 PCB patches."""

from pathlib import Path

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset

CLASS_NAMES = (
    "clean",
    "missing_hole",
    "mouse_bite",
    "open_circuit",
    "short",
    "spur",
    "spurious_copper",
)


class PCBDefectDataset(Dataset):
    """Load ``clean/*.png`` and ``defect/<class>_<id>.png`` patches."""

    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)
        self.class_to_index = {name: index for index, name in enumerate(CLASS_NAMES)}
        self.samples: list[tuple[Path, int]] = []

        self.samples.extend((path, 0) for path in sorted((self.data_dir / "clean").glob("*.png")))
        for path in sorted((self.data_dir / "defect").glob("*.png")):
            stem = path.stem.lower()
            label_name = next(
                (name for name in CLASS_NAMES[1:] if stem.startswith(f"{name}_")),
                None,
            )
            if label_name is not None:
                self.samples.append((path, self.class_to_index[label_name]))

        if not self.samples:
            raise FileNotFoundError(
                f"No PNG patches found below {self.data_dir}. Run preprocess_dataset.py first."
            )

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        path, label = self.samples[index]
        image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError(f"Could not read image: {path}")
        if image.shape != (32, 32):
            raise ValueError(f"Expected a 32 x 32 patch, got {image.shape}: {path}")

        normalized = (image.astype(np.float32) / 127.5) - 1.0
        return torch.from_numpy(normalized.reshape(1024)), torch.tensor(label, dtype=torch.long)
