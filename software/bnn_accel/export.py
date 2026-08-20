"""Export trained binary weights in the format consumed by $readmemb."""

from pathlib import Path

import torch

from .model import EdgeInspectBNN


def export_weights(model: EdgeInspectBNN, output_dir: str | Path) -> list[Path]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for number, layer in enumerate((model.fc1, model.fc2, model.fc3), start=1):
        binary = (layer.weight.detach().cpu() > 0).to(torch.uint8)
        destination = output_path / f"layer_{number}_weights.hex"
        with destination.open("w", encoding="ascii", newline="\n") as handle:
            for row in binary:
                handle.write("".join(str(value) for value in row.tolist()) + "\n")
        written.append(destination)

    return written
