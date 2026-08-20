"""Train the BNN, evaluate a held-out split, and export Verilog memories."""

import argparse
import json
import random
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split

from bnn_accel import CLASS_NAMES, EdgeInspectBNN, PCBDefectDataset
from bnn_accel.export import export_weights


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patches", type=Path, help="Folder containing clean/ and defect/")
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--validation-fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--batch-normalization",
        action="store_true",
        help="Experimental: current RTL does not fold BatchNorm into thresholds",
    )
    return parser.parse_args()


def accuracy(model: nn.Module, loader: DataLoader, device: torch.device) -> float:
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for inputs, labels in loader:
            predictions = model(inputs.to(device)).argmax(dim=1)
            labels = labels.to(device)
            correct += (predictions == labels).sum().item()
            total += labels.numel()
    return 100.0 * correct / max(total, 1)


def main() -> None:
    args = parse_args()
    if not 0 < args.validation_fraction < 1:
        raise ValueError("--validation-fraction must be between 0 and 1")

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    dataset = PCBDefectDataset(args.patches)
    validation_size = max(1, round(len(dataset) * args.validation_fraction))
    training_size = len(dataset) - validation_size
    if training_size < 1:
        raise ValueError("At least two patches are required for train/validation splitting")

    generator = torch.Generator().manual_seed(args.seed)
    training_set, validation_set = random_split(
        dataset, [training_size, validation_size], generator=generator
    )
    training_loader = DataLoader(
        training_set, batch_size=args.batch_size, shuffle=True, num_workers=0
    )
    validation_loader = DataLoader(
        validation_set, batch_size=args.batch_size, shuffle=False, num_workers=0
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = EdgeInspectBNN(
        num_classes=len(CLASS_NAMES), use_batch_norm=args.batch_normalization
    ).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.learning_rate)
    criterion = nn.CrossEntropyLoss()

    print(f"Training {len(training_set)} samples on {device}; validating on {len(validation_set)}")
    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        for inputs, labels in training_loader:
            inputs, labels = inputs.to(device), labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(inputs), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        validation_accuracy = accuracy(model, validation_loader, device)
        mean_loss = total_loss / max(len(training_loader), 1)
        print(
            f"Epoch {epoch:02d}/{args.epochs}: "
            f"loss={mean_loss:.4f}, validation_accuracy={validation_accuracy:.2f}%"
        )

    args.output.mkdir(parents=True, exist_ok=True)
    final_accuracy = accuracy(model, validation_loader, device)
    torch.save(model.state_dict(), args.output / "bnn_state_dict.pt")
    memory_dir = args.output / "hardware_mem"
    written = export_weights(model, memory_dir)
    metadata = {
        "architecture": [1024, 1024, 256, len(CLASS_NAMES)],
        "classes": list(CLASS_NAMES),
        "validation_accuracy_percent": final_accuracy,
        "validation_samples": len(validation_set),
        "seed": args.seed,
        "batch_normalization": args.batch_normalization,
    }
    (args.output / "training_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Exported checkpoint, metadata, and {len(written)} memories to {args.output}")


if __name__ == "__main__":
    main()
