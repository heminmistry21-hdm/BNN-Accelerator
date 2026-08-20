"""Cut annotated PCB images into 32 x 32 clean and defect patches."""

import argparse
import random
import re
import xml.etree.ElementTree as element_tree
from pathlib import Path

import cv2


def normalized_label(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_dataset", type=Path, help="Folder containing images/ and Annotations/")
    parser.add_argument("output", type=Path, help="Destination for clean/ and defect/ patches")
    parser.add_argument("--patch-size", type=int, default=32)
    parser.add_argument("--stride", type=int, default=32)
    parser.add_argument("--clean-keep", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    random.seed(args.seed)
    image_dir = args.raw_dataset / "images"
    annotation_dir = args.raw_dataset / "Annotations"
    clean_dir = args.output / "clean"
    defect_dir = args.output / "defect"
    clean_dir.mkdir(parents=True, exist_ok=True)
    defect_dir.mkdir(parents=True, exist_ok=True)

    clean_count = 0
    defect_count = 0
    xml_files = sorted(annotation_dir.rglob("*.xml"))
    if not xml_files:
        raise FileNotFoundError(f"No XML annotations found in {annotation_dir}")

    for xml_path in xml_files:
        root = element_tree.parse(xml_path).getroot()
        boxes = []
        for obj in root.findall("object"):
            bounds = obj.find("bndbox")
            if bounds is None:
                continue
            boxes.append(
                (
                    normalized_label(obj.findtext("name", "unknown")),
                    int(bounds.findtext("xmin", "0")),
                    int(bounds.findtext("ymin", "0")),
                    int(bounds.findtext("xmax", "0")),
                    int(bounds.findtext("ymax", "0")),
                )
            )

        candidates = list(image_dir.rglob(f"{xml_path.stem}.jpg"))
        if not candidates:
            candidates = list(image_dir.rglob(f"{xml_path.stem}.JPG"))
        if not candidates:
            continue
        image = cv2.imread(str(candidates[0]), cv2.IMREAD_GRAYSCALE)
        if image is None:
            continue

        height, width = image.shape
        size = args.patch_size
        for y in range(0, height - size + 1, args.stride):
            for x in range(0, width - size + 1, args.stride):
                label = next(
                    (
                        name
                        for name, xmin, ymin, xmax, ymax in boxes
                        if not (x + size <= xmin or x >= xmax or y + size <= ymin or y >= ymax)
                    ),
                    None,
                )
                patch = image[y : y + size, x : x + size]
                if label is not None:
                    cv2.imwrite(str(defect_dir / f"{label}_{defect_count}.png"), patch)
                    defect_count += 1
                elif random.random() < args.clean_keep:
                    cv2.imwrite(str(clean_dir / f"clean_{clean_count}.png"), patch)
                    clean_count += 1

    print(f"Saved {defect_count} defect and {clean_count} clean patches to {args.output}")


if __name__ == "__main__":
    main()
