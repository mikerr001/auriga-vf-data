import csv
import cv2
import os
import numpy as np
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Dict

import config
from detector import MarkerMeasurement


def generate_image_filename(distance_m: float, capture_mode: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dist_str = str(distance_m).replace(".", "p")
    return f"{ts}_{dist_str}m_{capture_mode}.jpg"


def save_image(
    frame: np.ndarray,
    lighting_condition: str,
    filename: str,
) -> str:
    directory = Path(config.DATASET_DIR) / lighting_condition
    directory.mkdir(parents=True, exist_ok=True)

    filepath = directory / filename

    if filepath.exists():
        stem = filepath.stem
        suffix = filepath.suffix
        counter = 1
        while filepath.exists():
            filepath = directory / f"{stem}_{counter}{suffix}"
            counter += 1

    success = cv2.imwrite(str(filepath), frame)
    if not success:
        raise IOError(f"Failed to write image to {filepath}")

    return str(filepath)


def append_csv_row(
    device_name: str,
    distance_m: float,
    camera_height_m: float,
    capture_mode: str,
    lighting_condition: str,
    measurement: MarkerMeasurement,
    image_filename: str,
    timestamp: str,
) -> None:
    csv_path = Path(config.CSV_FILENAME)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    write_header = not csv_path.exists()

    try:
        with open(csv_path, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=config.CSV_COLUMNS)
            if write_header:
                writer.writeheader()
            writer.writerow(
                {
                    "timestamp": timestamp,
                    "device_name": device_name,
                    "distance_m": distance_m,
                    "camera_height_m": camera_height_m,
                    "capture_mode": capture_mode,
                    "lighting_condition": lighting_condition,
                    "marker_pixel_width": round(measurement.pixel_width, 4),
                    "marker_pixel_height": round(measurement.pixel_height, 4),
                    "marker_pixel_area": round(measurement.pixel_area, 4),
                    "marker_center_x": round(measurement.center_x, 4),
                    "marker_center_y": round(measurement.center_y, 4),
                    "image_filename": image_filename,
                }
            )
    except OSError as e:
        raise IOError(f"CSV write failed: {e}") from e


def generate_session_summary(session_records: list) -> None:
    if not session_records:
        return

    summary_path = Path(config.SUMMARY_FILENAME)
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(session_records, columns=config.CSV_COLUMNS)

    total = len(df)
    by_distance = df.groupby("distance_m").size().reset_index(name="count")
    by_lighting = df.groupby("lighting_condition").size().reset_index(name="count")
    by_mode = df.groupby("capture_mode").size().reset_index(name="count")

    rows = []
    rows.append({"category": "total_captures", "value": "", "count": total})
    for _, row in by_distance.iterrows():
        rows.append(
            {"category": "distance_m", "value": row["distance_m"], "count": row["count"]}
        )
    for _, row in by_lighting.iterrows():
        rows.append(
            {
                "category": "lighting_condition",
                "value": row["lighting_condition"],
                "count": row["count"],
            }
        )
    for _, row in by_mode.iterrows():
        rows.append(
            {"category": "capture_mode", "value": row["capture_mode"], "count": row["count"]}
        )

    summary_df = pd.DataFrame(rows)
    summary_df.to_csv(summary_path, index=False)
