"""Convert a 32 x 32 image to simulation memory and UART payload formats."""

import argparse
from pathlib import Path

import cv2


def image_bits(path: Path, threshold: int = 128) -> str:
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Could not read image: {path}")
    if image.shape != (32, 32):
        raise ValueError(f"Expected 32 x 32 pixels, got {image.shape}")
    _, binary = cv2.threshold(image, threshold, 1, cv2.THRESH_BINARY)
    return "".join(str(int(value)) for value in binary.reshape(1024))


def uart_payload(bits: str) -> bytes:
    """Match the RTL buffer: first UART byte is written to bits [7:0]."""
    chunks = [bits[index : index + 8] for index in range(0, len(bits), 8)]
    return bytes(int(chunk, 2) for chunk in reversed(chunks))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--mem", type=Path, required=True, help="Output for $readmemb")
    parser.add_argument("--uart-bin", type=Path, help="Optional 128-byte board payload")
    parser.add_argument("--threshold", type=int, default=128)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    bits = image_bits(args.image, args.threshold)
    args.mem.parent.mkdir(parents=True, exist_ok=True)
    args.mem.write_text(bits + "\n", encoding="ascii")
    if args.uart_bin:
        args.uart_bin.parent.mkdir(parents=True, exist_ok=True)
        args.uart_bin.write_bytes(uart_payload(bits))
    print(f"Wrote {len(bits)} bits to {args.mem}")


if __name__ == "__main__":
    main()
