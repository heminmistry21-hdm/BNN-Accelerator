"""Validate the row counts and widths expected by the RTL memories."""

import argparse
from pathlib import Path

EXPECTED = {
    "layer_1_weights.hex": (1024, 1024),
    "layer_2_weights.hex": (256, 1024),
    "layer_3_weights.hex": (7, 256),
    "test_image.hex": (1, 1024),
    "test_image1.hex": (1, 1024),
    "test_image2.hex": (1, 1024),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()

    for name, (expected_rows, expected_width) in EXPECTED.items():
        path = args.directory / name
        lines = path.read_text(encoding="ascii").splitlines()
        if len(lines) != expected_rows:
            raise ValueError(f"{name}: expected {expected_rows} rows, found {len(lines)}")
        for number, line in enumerate(lines, start=1):
            if len(line) != expected_width or set(line) - {"0", "1"}:
                raise ValueError(f"{name}:{number}: expected {expected_width} binary digits")
        print(f"OK  {name}: {expected_rows} x {expected_width}")


if __name__ == "__main__":
    main()
