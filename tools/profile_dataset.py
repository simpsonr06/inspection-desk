
from pathlib import Path
from collections import Counter
from statistics import mean, median
from PIL import Image, ImageStat
import csv
import json
import math
import os


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(
    os.environ.get(
        "MVTEC_DATASET_ROOT",
        "data/MVTecAD/extracted/metal_nut"
    )
)

REPORT_DIR = Path(
    os.environ.get(
        "MVTEC_REPORT_DIR",
        "reports"
    )
)

JSON_REPORT = REPORT_DIR / "metal_nut_dataset_profile.json"
CSV_REPORT = REPORT_DIR / "metal_nut_defect_samples.csv"

EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"
}


# ============================================================
# IMAGE AND MASK UTILITIES
# ============================================================

def image_files(folder):
    if not folder.exists():
        return []

    return sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in EXTENSIONS
    )


def summarize(values):
    if not values:
        return {
            "count": 0,
            "min": None,
            "max": None,
            "mean": None,
            "median": None
        }

    return {
        "count": len(values),
        "min": round(min(values), 6),
        "max": round(max(values), 6),
        "mean": round(mean(values), 6),
        "median": round(median(values), 6)
    }


def inspect_image(path):
    with Image.open(path) as img:
        img.load()

        grayscale = img.convert("L")
        stats = ImageStat.Stat(grayscale)

        return {
            "width": img.width,
            "height": img.height,
            "format": img.format,
            "mode": img.mode,
            "grayscale_mean": round(stats.mean[0], 4),
            "grayscale_stddev": round(math.sqrt(stats.var[0]), 4)
        }


def inspect_mask(path):
    with Image.open(path) as img:
        img.load()

        grayscale = img.convert("L")
        histogram = grayscale.histogram()

        total_pixels = grayscale.width * grayscale.height
        defective_pixels = histogram[255]
        normal_pixels = histogram[0]

        non_binary_pixels = (
            total_pixels - defective_pixels - normal_pixels
        )

        defect_percentage = (
            defective_pixels / total_pixels * 100
            if total_pixels else 0
        )

        return {
            "width": grayscale.width,
            "height": grayscale.height,
            "total_pixels": total_pixels,
            "defective_pixels": defective_pixels,
            "normal_pixels": normal_pixels,
            "non_binary_pixels": non_binary_pixels,
            "defect_percentage": round(defect_percentage, 6)
        }


# ============================================================
# MAIN DATASET PROFILING
# ============================================================

def main():

    if not ROOT.exists():
        raise FileNotFoundError(
            f"Dataset root not found: {ROOT}"
        )

    test_root = ROOT / "test"
    train_folder = ROOT / "train" / "good"
    ground_truth_root = ROOT / "ground_truth"

    if not test_root.exists():
        raise FileNotFoundError(
            f"Test directory not found: {test_root}"
        )

    if not train_folder.exists():
        raise FileNotFoundError(
            f"Training directory not found: {train_folder}"
        )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "dataset": "MVTec AD - metal_nut",
        "dataset_root": str(ROOT.resolve()),

        "methodology": {
            "defect_area": (
                "White mask pixels (255) divided by total mask pixels"
            ),
            "normal_area": "Black mask pixels (0)",
            "non_binary_pixels": (
                "Pixels with values other than 0 or 255"
            ),
            "image_intensity": (
                "Grayscale mean and standard deviation"
            )
        },

        "split_counts": {},
        "category_profiles": {},
        "image_characteristics": {},
        "quality_checks": {},
        "issues": []
    }

    # --------------------------------------------------------
    # Global statistics
    # --------------------------------------------------------

    csv_rows = []

    image_means = []
    image_stddevs = []

    dimensions = Counter()
    formats = Counter()
    modes = Counter()

    # --------------------------------------------------------
    # Training: Good images
    # --------------------------------------------------------

    train_images = image_files(train_folder)

    report["split_counts"]["train_good"] = len(train_images)

    for path in train_images:
        try:
            data = inspect_image(path)

            dimensions[
                f'{data["width"]}x{data["height"]}'
            ] += 1

            formats[str(data["format"])] += 1
            modes[str(data["mode"])] += 1

            image_means.append(data["grayscale_mean"])
            image_stddevs.append(data["grayscale_stddev"])

        except Exception as exc:
            report["issues"].append({
                "file": str(path),
                "type": "image_inspection_error",
                "error": str(exc)
            })

    # --------------------------------------------------------
    # Test and ground-truth statistics
    # --------------------------------------------------------

    total_test_images = 0
    total_anomalous_test_images = 0
    total_normal_test_images = 0

    total_masks = 0
    total_masks_inspected = 0
    valid_mask_pairs = 0

    total_defective_images = 0

    all_defect_percentages = []

    non_binary_masks = 0

    # --------------------------------------------------------
    # Process each test category
    # --------------------------------------------------------

    for category_dir in sorted(test_root.iterdir()):

        if not category_dir.is_dir():
            continue

        category = category_dir.name
        test_images = image_files(category_dir)

        total_test_images += len(test_images)

        # ----------------------------------------------------
        # Normal test images
        # ----------------------------------------------------

        if category == "good":

            total_normal_test_images += len(test_images)

            report["split_counts"]["test_good"] = len(test_images)

            good_means = []
            good_stddevs = []

            for image_path in test_images:
                try:
                    image_data = inspect_image(image_path)

                    dimensions[
                        f'{image_data["width"]}x{image_data["height"]}'
                    ] += 1

                    formats[str(image_data["format"])] += 1
                    modes[str(image_data["mode"])] += 1

                    good_means.append(
                        image_data["grayscale_mean"]
                    )

                    good_stddevs.append(
                        image_data["grayscale_stddev"]
                    )

                    image_means.append(
                        image_data["grayscale_mean"]
                    )

                    image_stddevs.append(
                        image_data["grayscale_stddev"]
                    )

                except Exception as exc:
                    report["issues"].append({
                        "file": str(image_path),
                        "type": "image_inspection_error",
                        "error": str(exc)
                    })

            report["category_profiles"]["good"] = {
                "test_image_count": len(test_images),
                "ground_truth_mask_count": 0,
                "images_with_defect_pixels": 0,
                "defect_area_percentage": summarize([]),
                "image_grayscale_mean": summarize(good_means),
                "image_grayscale_stddev": summarize(good_stddevs)
            }

            continue

        # ----------------------------------------------------
        # Anomalous test categories
        # ----------------------------------------------------

        total_anomalous_test_images += len(test_images)

        mask_dir = ground_truth_root / category
        category_masks = image_files(mask_dir)

        total_masks += len(category_masks)

        report["split_counts"][f"test_{category}"] = len(test_images)

        report["split_counts"][
            f"ground_truth_{category}"
        ] = len(category_masks)

        defect_areas = []

        category_image_means = []
        category_image_stddevs = []

        category_defective_images = 0

        mask_stems = {
            path.stem for path in category_masks
        }

        expected_mask_stems = {
            path.stem + "_mask" for path in test_images
        }

        # ----------------------------------------------------
        # Inspect images and corresponding masks
        # ----------------------------------------------------

        for image_path in test_images:

            try:
                image_data = inspect_image(image_path)

                dimensions[
                    f'{image_data["width"]}x{image_data["height"]}'
                ] += 1

                formats[str(image_data["format"])] += 1
                modes[str(image_data["mode"])] += 1

                category_image_means.append(
                    image_data["grayscale_mean"]
                )

                category_image_stddevs.append(
                    image_data["grayscale_stddev"]
                )

                image_means.append(
                    image_data["grayscale_mean"]
                )

                image_stddevs.append(
                    image_data["grayscale_stddev"]
                )

            except Exception as exc:
                report["issues"].append({
                    "file": str(image_path),
                    "type": "image_inspection_error",
                    "error": str(exc)
                })

                continue

            # Expected MVTec ground-truth filename
            expected_mask = (
                mask_dir / f"{image_path.stem}_mask.png"
            )

            if not expected_mask.exists():

                report["issues"].append({
                    "file": str(image_path),
                    "type": "missing_mask"
                })

                continue

            # ------------------------------------------------
            # Inspect ground-truth mask
            # ------------------------------------------------

            try:
                mask_data = inspect_mask(expected_mask)
                total_masks_inspected += 1

            except Exception as exc:
                report["issues"].append({
                    "file": str(expected_mask),
                    "type": "mask_inspection_error",
                    "error": str(exc)
                })

                continue

            # ------------------------------------------------
            # Validate image-mask dimensions
            # ------------------------------------------------

            if (
                image_data["width"] != mask_data["width"]
                or image_data["height"] != mask_data["height"]
            ):

                report["issues"].append({
                    "file": str(image_path),
                    "mask": str(expected_mask),
                    "type": "image_mask_dimension_mismatch"
                })

                continue

            valid_mask_pairs += 1

            # ------------------------------------------------
            # Mask quality and defect statistics
            # ------------------------------------------------

            if mask_data["non_binary_pixels"] > 0:
                non_binary_masks += 1

            area = mask_data["defect_percentage"]

            defect_areas.append(area)
            all_defect_percentages.append(area)

            if mask_data["defective_pixels"] > 0:

                category_defective_images += 1
                total_defective_images += 1

            # ------------------------------------------------
            # CSV record
            # ------------------------------------------------

            csv_rows.append({
                "category": category,
                "image": image_path.name,
                "mask": expected_mask.name,
                "defective_pixels": mask_data["defective_pixels"],
                "total_pixels": mask_data["total_pixels"],
                "defect_percentage": area,
                "grayscale_mean": image_data["grayscale_mean"],
                "grayscale_stddev": image_data["grayscale_stddev"]
            })

        # ----------------------------------------------------
        # Detect unmatched masks
        # ----------------------------------------------------

        unmatched_masks = sorted(
            mask_stems - expected_mask_stems
        )

        if unmatched_masks:

            report["issues"].append({
                "category": category,
                "type": "unmatched_masks",
                "files": unmatched_masks
            })

        # ----------------------------------------------------
        # Category-level profile
        # ----------------------------------------------------

        report["category_profiles"][category] = {

            "test_image_count": len(test_images),

            "ground_truth_mask_count": len(category_masks),

            "images_with_defect_pixels": (
                category_defective_images
            ),

            "defect_area_percentage": summarize(
                defect_areas
            ),

            "image_grayscale_mean": summarize(
                category_image_means
            ),

            "image_grayscale_stddev": summarize(
                category_image_stddevs
            )
        }

    # ========================================================
    # DATASET-LEVEL COUNTS
    # ========================================================

    report["split_counts"]["total_test_images"] = (
        total_test_images
    )

    report["split_counts"]["total_anomalous_test_images"] = (
        total_anomalous_test_images
    )

    report["split_counts"]["total_ground_truth_masks"] = (
        total_masks
    )

    report["split_counts"]["total_masks_inspected"] = (
        total_masks_inspected
    )

    report["split_counts"]["valid_mask_pairs"] = (
        valid_mask_pairs
    )

    report["split_counts"]["test_images_with_defects"] = (
        total_defective_images
    )

    report["split_counts"]["test_normal_images"] = (
        total_normal_test_images
    )

    # ========================================================
    # IMAGE CHARACTERISTICS
    # ========================================================

    report["image_characteristics"] = {

        "dimensions": dict(dimensions),

        "formats": dict(formats),

        "modes": dict(modes),

        "grayscale_mean": summarize(image_means),

        "grayscale_stddev": summarize(image_stddevs)
    }

    # ========================================================
    # OVERALL DEFECT AREA
    # ========================================================

    report["overall_defect_area_percentage"] = summarize(
        all_defect_percentages
    )

    # ========================================================
    # QUALITY CHECKS
    # ========================================================

    mask_issue_types = {
        "missing_mask",
        "unmatched_masks",
        "image_mask_dimension_mismatch",
        "mask_inspection_error"
    }

    has_mask_issues = any(
        issue.get("type") in mask_issue_types
        for issue in report["issues"]
    )

    all_masks_accounted_for = (
        total_masks == total_anomalous_test_images
        and total_masks_inspected == total_anomalous_test_images
        and valid_mask_pairs == total_anomalous_test_images
        and not has_mask_issues
    )

    report["quality_checks"] = {

        "dataset_root_exists": ROOT.exists(),

        "all_test_masks_accounted_for": (
            all_masks_accounted_for
        ),

        "expected_anomalous_test_images": (
            total_anomalous_test_images
        ),

        "discovered_ground_truth_masks": (
            total_masks
        ),

        "successfully_inspected_masks": (
            total_masks_inspected
        ),

        "valid_image_mask_pairs": (
            valid_mask_pairs
        ),

        "non_binary_mask_count": (
            non_binary_masks
        ),

        "issue_count": len(report["issues"]),

        "status": (
            "PASS"
            if all_masks_accounted_for and not report["issues"]
            else "REVIEW_REQUIRED"
        )
    }

    # ========================================================
    # SAVE JSON REPORT
    # ========================================================

    with JSON_REPORT.open("w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=2
        )

    # ========================================================
    # SAVE CSV REPORT
    # ========================================================

    fieldnames = [
        "category",
        "image",
        "mask",
        "defective_pixels",
        "total_pixels",
        "defect_percentage",
        "grayscale_mean",
        "grayscale_stddev"
    ]

    with CSV_REPORT.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(csv_rows)

    # ========================================================
    # FINAL OUTPUT
    # ========================================================

    print("\n" + "=" * 65)
    print("MVTec AD - METAL NUT DATASET PROFILE")
    print("=" * 65)

    print(json.dumps(report, indent=2))

    print("\n" + "=" * 65)
    print("REPORT GENERATION COMPLETE")
    print("=" * 65)

    print(f"\nJSON report: {JSON_REPORT}")
    print(f"CSV report:  {CSV_REPORT}")

    print("\nQuality status:")
    print(report["quality_checks"]["status"])

    print("=" * 65)


if __name__ == "__main__":
    main()
