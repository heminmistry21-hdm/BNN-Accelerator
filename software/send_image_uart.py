"""Binarize a 32 x 32 image and send it to the FPGA over USB-UART."""

import argparse
from pathlib import Path

import serial

from image_to_mem import image_bits, uart_payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", help="Serial port, for example COM3 or /dev/ttyUSB0")
    parser.add_argument("image", type=Path)
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--threshold", type=int, default=128)
    args = parser.parse_args()

    payload = uart_payload(image_bits(args.image, args.threshold))
    with serial.Serial(args.port, args.baud, timeout=2) as connection:
        connection.write(payload)
        connection.flush()
    print(f"Sent {len(payload)} bytes to {args.port} at {args.baud} baud")


if __name__ == "__main__":
    main()
