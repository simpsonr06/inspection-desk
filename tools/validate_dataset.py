"""Consolidated MVTec AD (metal_nut) dataset validator for Inspection Desk."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import sys
from typing import Any

import PIL
from PIL import Image

DEFAULT_DATASET_ROOT = Path(
    os.environ.get(
        "MVTEC_DATASET_ROOT",
        r"E:\Datasets\MVTecAD\extracted\metal_nut",
    )
)
DEFAULT_REPORT_PATH = Path(
    os.environ.get(
        "MVTEC_VALIDATION_REPORT",
        r"E:\Datasets\MVTecAD\reports\metal_nut_validation.json",
    )
)

DATASET_NAME = "MVTec AD - metal_nut"
IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"})
EXPECTED_IMAGE_SIZE = (700, 700)
MASK_BACKGROUND_VALUE = 0
MASK_FOREGROUND_VALUE = 255
ALLOWED_MASK_VALUES = frozenset({MASK_BACKGROUND_VALUE, MASK_FOREGROUND_VALUE})

EXPECTED_TOP_LEVEL_DIRS = frozenset({"train", "test", "ground_truth"})
EXPECTED_TOP_LEVEL_FILES = frozenset({"license.txt", "readme.txt"})
EXPECTED_TRAIN_COUNTS: dict[str, int] = {"good": 220}
EXPECTED_TEST_COUNTS: dict[str, int] = {
    "good": 22,
    "bent": 25,
    "color": 22,
    "flip": 23,
    "scratch": 23,
}
EXPECTED_GROUND_TRUTH_COUNTS: dict[str, int] = {
    "bent": 25,
    "color": 22,
    "flip": 23,
    "scratch": 23,
}
EXPECTED_TOTAL_IMAGES = sum(EXPECTED_TRAIN_COUNTS.values()) + sum(
    EXPECTED_TEST_COUNTS.values()
)
EXPECTED_TOTAL_MASKS = sum(EXPECTED_GROUND_TRUTH_COUNTS.values())
EXPECTED_TOTAL_FILES = EXPECTED_TOTAL_IMAGES + EXPECTED_TOTAL_MASKS


def discover_images(folder: Path) -> list[Path]:
    """Return sorted image files with supported extensions in a folder."""
    if not folder.is_dir():
        return []
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def scan_directory_entries(
    parent: Path,
    expected_subdirs: frozenset[str],
    unexpected_dirs: list[str],
    unexpected_files: list[str],
    expected_files: frozenset[str] = frozenset(),
) -> None:
    """Record unexpected subdirectories or files directly inside parent."""
    if not parent.is_dir():
        return
    for entry in sorted(parent.iterdir()):
        if entry.is_dir():
            if entry.name not in expected_subdirs:
                unexpected_dirs.append(str(entry))
        elif entry.is_file():
            if entry.name not in expected_files:
                unexpected_files.append(str(entry))
        else:
            unexpected_files.append(str(entry))


def scan_leaf_folder(
    folder: Path,
    unexpected_dirs: list[str],
    unexpected_files: list[str],
) -> None:
    """Record subdirectories or unsupported files inside a leaf category folder."""
    if not folder.is_dir():
        return
    for entry in sorted(folder.iterdir()):
        if entry.is_dir():
            unexpected_dirs.append(str(entry))
        elif entry.is_file():
            if entry.suffix.lower() not in IMAGE_EXTENSIONS:
                unexpected_files.append(str(entry))
        else:
            unexpected_files.append(str(entry))


def decode_image(
    path: Path,
    dimension_counts: Counter[str],
    format_counts: Counter[str],
    mode_counts: Counter[str],
    corrupt_files: list[dict[str, str]],
) -> tuple[tuple[int, int], list[int] | None] | None:
    """Verify and decode an image or mask with Pillow.

    Returns (size, histogram_l_or_none) on success, or None on decode failure.
    """
    try:
        with Image.open(path) as img:
            img.verify()

        with Image.open(path) as img:
            img.load()
            size = (img.width, img.height)
            dimension_counts[f"{img.width}x{img.height}"] += 1
            format_counts[str(img.format)] += 1
            mode_counts[str(img.mode)] += 1
            grayscale_hist = img.convert("L").histogram()
            return size, grayscale_hist
    except Exception as exc:
        corrupt_files.append({"file": str(path), "error": str(exc)})
        return None


def validate_dataset(root: Path) -> dict[str, Any]:
    """Run all validation checks against the MVTec AD metal_nut dataset."""
    timestamp_utc = datetime.now(timezone.utc).isoformat()

    expected_counts: dict[str, int] = {
        **{f"train/{k}": v for k, v in EXPECTED_TRAIN_COUNTS.items()},
        **{f"test/{k}": v for k, v in EXPECTED_TEST_COUNTS.items()},
        **{f"ground_truth/{k}": v for k, v in EXPECTED_GROUND_TRUTH_COUNTS.items()},
    }

    observed_counts: dict[str, int] = {}
    count_mismatches: list[dict[str, Any]] = []
    missing_directories: list[str] = []
    unexpected_dirs: list[str] = []
    unexpected_files: list[str] = []
    zero_byte_files: list[str] = []
    corrupt_files: list[dict[str, str]] = []
    dimension_mismatches: list[dict[str, Any]] = []
    missing_masks: list[dict[str, str]] = []
    orphan_masks: list[dict[str, str]] = []
    empty_masks: list[str] = []
    non_binary_masks: list[dict[str, Any]] = []

    dimension_counts: Counter[str] = Counter()
    format_counts: Counter[str] = Counter()
    mode_counts: Counter[str] = Counter()
    observed_mask_values: set[int] = set()

    root_exists = root.exists() and root.is_dir()

    if root_exists:
        train_root = root / "train"
        test_root = root / "test"
        gt_root = root / "ground_truth"

        required_dirs: list[Path] = [
            train_root,
            test_root,
            gt_root,
            *(train_root / cat for cat in EXPECTED_TRAIN_COUNTS),
            *(test_root / cat for cat in EXPECTED_TEST_COUNTS),
            *(gt_root / cat for cat in EXPECTED_GROUND_TRUTH_COUNTS),
        ]
        for req_dir in required_dirs:
            if not req_dir.is_dir():
                missing_directories.append(str(req_dir))

        scan_directory_entries(
            root,
            EXPECTED_TOP_LEVEL_DIRS,
            unexpected_dirs,
            unexpected_files,
            expected_files=EXPECTED_TOP_LEVEL_FILES,
        )
        scan_directory_entries(
            train_root,
            frozenset(EXPECTED_TRAIN_COUNTS.keys()),
            unexpected_dirs,
            unexpected_files,
        )
        scan_directory_entries(
            test_root,
            frozenset(EXPECTED_TEST_COUNTS.keys()),
            unexpected_dirs,
            unexpected_files,
        )
        scan_directory_entries(
            gt_root,
            frozenset(EXPECTED_GROUND_TRUTH_COUNTS.keys()),
            unexpected_dirs,
            unexpected_files,
        )

        train_images_by_cat: dict[str, list[Path]] = {}
        for cat in EXPECTED_TRAIN_COUNTS:
            folder = train_root / cat
            scan_leaf_folder(folder, unexpected_dirs, unexpected_files)
            files = discover_images(folder)
            train_images_by_cat[cat] = files
            observed_counts[f"train/{cat}"] = len(files)

        test_images_by_cat: dict[str, list[Path]] = {}
        for cat in EXPECTED_TEST_COUNTS:
            folder = test_root / cat
            scan_leaf_folder(folder, unexpected_dirs, unexpected_files)
            files = discover_images(folder)
            test_images_by_cat[cat] = files
            observed_counts[f"test/{cat}"] = len(files)

        gt_masks_by_cat: dict[str, list[Path]] = {}
        for cat in EXPECTED_GROUND_TRUTH_COUNTS:
            folder = gt_root / cat
            scan_leaf_folder(folder, unexpected_dirs, unexpected_files)
            files = discover_images(folder)
            gt_masks_by_cat[cat] = files
            observed_counts[f"ground_truth/{cat}"] = len(files)

        for key, exp_count in expected_counts.items():
            obs_count = observed_counts.get(key, 0)
            if obs_count != exp_count:
                count_mismatches.append(
                    {
                        "category": key,
                        "expected": exp_count,
                        "observed": obs_count,
                    }
                )

        # Zero-byte check across all files under root.
        all_root_files = sorted(p for p in root.rglob("*") if p.is_file())
        for file_path in all_root_files:
            try:
                if file_path.stat().st_size == 0:
                    zero_byte_files.append(str(file_path))
            except OSError as exc:
                corrupt_files.append({"file": str(file_path), "error": str(exc)})

        # Decode every discovered image and mask.
        all_media_files: list[Path] = [
            *(p for files in train_images_by_cat.values() for p in files),
            *(p for files in test_images_by_cat.values() for p in files),
            *(p for files in gt_masks_by_cat.values() for p in files),
        ]
        decoded: dict[Path, tuple[tuple[int, int], list[int] | None]] = {}
        for media_path in all_media_files:
            result = decode_image(
                media_path,
                dimension_counts,
                format_counts,
                mode_counts,
                corrupt_files,
            )
            if result is not None:
                decoded[media_path] = result
                size, _ = result
                if size != EXPECTED_IMAGE_SIZE:
                    dimension_mismatches.append(
                        {
                            "type": "unexpected_dimensions",
                            "file": str(media_path),
                            "expected_size": list(EXPECTED_IMAGE_SIZE),
                            "observed_size": list(size),
                        }
                    )

        # Pair anomalous test images with ground-truth masks and validate masks.
        for cat in EXPECTED_GROUND_TRUTH_COUNTS:
            test_files = test_images_by_cat.get(cat, [])
            mask_files = gt_masks_by_cat.get(cat, [])
            mask_dir = gt_root / cat

            expected_mask_names: set[str] = set()
            for image_path in test_files:
                expected_mask_name = f"{image_path.stem}_mask.png"
                expected_mask_names.add(expected_mask_name)
                mask_path = mask_dir / expected_mask_name

                if not mask_path.is_file():
                    missing_masks.append(
                        {
                            "category": cat,
                            "image": str(image_path),
                            "expected_mask": str(mask_path),
                        }
                    )
                    continue

                if image_path not in decoded or mask_path not in decoded:
                    continue

                image_size, _ = decoded[image_path]
                mask_size, _ = decoded[mask_path]
                if image_size != mask_size:
                    dimension_mismatches.append(
                        {
                            "type": "image_mask_mismatch",
                            "category": cat,
                            "image": str(image_path),
                            "image_size": list(image_size),
                            "mask": str(mask_path),
                            "mask_size": list(mask_size),
                        }
                    )

            for mask_path in mask_files:
                if mask_path.name not in expected_mask_names:
                    orphan_masks.append(
                        {
                            "category": cat,
                            "mask": str(mask_path),
                        }
                    )

                if mask_path not in decoded:
                    continue

                _, hist = decoded[mask_path]
                if hist is None:
                    continue

                present_values = [val for val, cnt in enumerate(hist) if cnt > 0]
                observed_mask_values.update(present_values)

                if hist[MASK_FOREGROUND_VALUE] == 0:
                    empty_masks.append(str(mask_path))

                unexpected_vals = [
                    val for val in present_values if val not in ALLOWED_MASK_VALUES
                ]
                if unexpected_vals:
                    non_binary_masks.append(
                        {
                            "file": str(mask_path),
                            "observed_values": present_values,
                            "unexpected_values": unexpected_vals,
                        }
                    )

        total_train_images = sum(len(v) for v in train_images_by_cat.values())
        total_test_images = sum(len(v) for v in test_images_by_cat.values())
        total_anomalous_images = sum(
            len(v) for k, v in test_images_by_cat.items() if k != "good"
        )
        total_masks = sum(len(v) for v in gt_masks_by_cat.values())
        total_decoded = len(decoded)
        total_media = len(all_media_files)
    else:
        total_train_images = 0
        total_test_images = 0
        total_anomalous_images = 0
        total_masks = 0
        total_decoded = 0
        total_media = 0

    checks = {
        "dataset_root_exists": root_exists,
        "required_directories_present": root_exists and len(missing_directories) == 0,
        "expected_counts_match": (
            root_exists
            and len(count_mismatches) == 0
            and total_media == EXPECTED_TOTAL_FILES
        ),
        "no_unexpected_entries": (
            root_exists and len(unexpected_dirs) == 0 and len(unexpected_files) == 0
        ),
        "no_zero_byte_files": root_exists and len(zero_byte_files) == 0,
        "all_files_decoded": (
            root_exists and len(corrupt_files) == 0 and total_decoded == total_media
        ),
        "expected_dimensions_match": root_exists and len(dimension_mismatches) == 0,
        "all_masks_paired": (
            root_exists and len(missing_masks) == 0 and len(orphan_masks) == 0
        ),
        "no_empty_masks": root_exists and len(empty_masks) == 0,
        "all_masks_binary": root_exists and len(non_binary_masks) == 0,
    }

    overall_status = "PASS" if all(checks.values()) else "FAIL"

    return {
        "dataset": DATASET_NAME,
        "root": str(root),
        "timestamp_utc": timestamp_utc,
        "environment": {
            "python_version": platform.python_version(),
            "pillow_version": PIL.__version__,
        },
        "expected_counts": expected_counts,
        "observed_counts": observed_counts,
        "count_mismatches": count_mismatches,
        "totals": {
            "train_images": total_train_images,
            "test_images": total_test_images,
            "anomalous_test_images": total_anomalous_images,
            "ground_truth_masks": total_masks,
            "total_images": total_train_images + total_test_images,
            "total_image_and_mask_files": total_media,
            "expected_total_files": EXPECTED_TOTAL_FILES,
            "decoded_files": total_decoded,
        },
        "image_characteristics": {
            "expected_size": list(EXPECTED_IMAGE_SIZE),
            "dimensions": dict(dimension_counts),
            "formats": dict(format_counts),
            "modes": dict(mode_counts),
            "mask_pixel_values_observed": sorted(observed_mask_values),
        },
        "missing_directories": missing_directories,
        "unexpected_entries": {
            "unexpected_directories": unexpected_dirs,
            "unexpected_files": unexpected_files,
        },
        "zero_byte_files": zero_byte_files,
        "corrupt_files": corrupt_files,
        "missing_masks": missing_masks,
        "orphan_masks": orphan_masks,
        "dimension_mismatches": dimension_mismatches,
        "empty_masks": empty_masks,
        "non_binary_masks": non_binary_masks,
        "checks": checks,
        "overall_status": overall_status,
    }


def print_summary(report: dict[str, Any], report_path: Path) -> None:
    """Print a concise human-readable validation summary."""
    print("=" * 64)
    print(f"Dataset Validation: {report['dataset']}")
    print(f"Root:      {report['root']}")
    print(f"Timestamp: {report['timestamp_utc']}")
    print(
        f"Runtime:   Python {report['environment']['python_version']} | "
        f"Pillow {report['environment']['pillow_version']}"
    )
    print("-" * 64)
    print("Category Counts (Observed / Expected):")
    for key, exp in report["expected_counts"].items():
        obs = report["observed_counts"].get(key, 0)
        mark = "OK" if obs == exp else "MISMATCH"
        print(f"  {key:<24} {obs:>4} / {exp:<4} [{mark}]")

    totals = report["totals"]
    print("-" * 64)
    print(
        f"Totals: {totals['total_images']} images + "
        f"{totals['ground_truth_masks']} masks = "
        f"{totals['total_image_and_mask_files']} / {totals['expected_total_files']} files"
    )
    print("-" * 64)
    print("Checks:")
    for name, passed in report["checks"].items():
        status = "PASS" if passed else "FAIL"
        print(f"  {name:<32} {status}")
    print("-" * 64)
    print(f"Overall Status: {report['overall_status']}")
    print(f"Report saved to: {report_path}")
    print("=" * 64)


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Validate MVTec AD metal_nut dataset integrity and structure."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_DATASET_ROOT,
        help="Path to the metal_nut dataset root directory.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT_PATH,
        help="Output path for the JSON validation report.",
    )
    return parser.parse_args()


def main() -> int:
    """Execute dataset validation, write JSON report, and return exit code."""
    args = parse_args()
    report = validate_dataset(args.root)

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print_summary(report, args.report)
    return 0 if report["overall_status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
