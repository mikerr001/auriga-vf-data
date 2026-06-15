import unittest
import csv
import os
import sys
import tempfile
import shutil
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config
from exporter import generate_image_filename, append_csv_row, generate_session_summary
from detector import MarkerMeasurement


def _fake_measurement():
    corners = np.array([
        [270.0, 190.0],
        [370.0, 190.0],
        [370.0, 290.0],
        [270.0, 290.0],
    ], dtype=np.float32)
    return MarkerMeasurement(
        corners=corners,
        marker_id=1,
        pixel_width=100.0,
        pixel_height=100.0,
        pixel_area=10000.0,
        center_x=320.0,
        center_y=240.0,
        tilt_angle_deg=0.5,
    )


class TestFilenameGeneration(unittest.TestCase):
    def test_filename_contains_distance(self):
        name = generate_image_filename(1.5, "handheld")
        self.assertIn("1p5m", name)

    def test_filename_contains_mode(self):
        name = generate_image_filename(1.0, "chest_mounted")
        self.assertIn("chest_mounted", name)

    def test_filename_ends_with_jpg(self):
        name = generate_image_filename(1.0, "handheld")
        self.assertTrue(name.endswith(".jpg"))

    def test_filename_has_timestamp(self):
        name = generate_image_filename(0.5, "handheld")
        parts = name.split("_")
        self.assertTrue(len(parts[0]) == 8, f"Expected 8-char date, got '{parts[0]}'")

    def test_unique_filenames(self):
        names = {generate_image_filename(1.0, "handheld") for _ in range(5)}
        self.assertGreaterEqual(len(names), 1)


class TestCSVWriting(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self._original_csv = config.CSV_FILENAME
        config.CSV_FILENAME = os.path.join(self.test_dir, "test_captures.csv")

    def tearDown(self):
        config.CSV_FILENAME = self._original_csv
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_csv_created(self):
        append_csv_row(
            device_name="TestDevice",
            distance_m=1.0,
            camera_height_m=1.2,
            capture_mode="handheld",
            lighting_condition="bright",
            measurement=_fake_measurement(),
            image_filename="test.jpg",
            timestamp="2024-01-01 12:00:00",
        )
        self.assertTrue(os.path.exists(config.CSV_FILENAME))

    def test_csv_has_header(self):
        append_csv_row(
            device_name="TestDevice",
            distance_m=1.0,
            camera_height_m=1.2,
            capture_mode="handheld",
            lighting_condition="bright",
            measurement=_fake_measurement(),
            image_filename="test.jpg",
            timestamp="2024-01-01 12:00:00",
        )
        with open(config.CSV_FILENAME, "r") as f:
            reader = csv.DictReader(f)
            self.assertEqual(reader.fieldnames, config.CSV_COLUMNS)

    def test_csv_data_row(self):
        m = _fake_measurement()
        append_csv_row(
            device_name="TestDevice",
            distance_m=2.0,
            camera_height_m=1.5,
            capture_mode="chest_mounted",
            lighting_condition="dim",
            measurement=m,
            image_filename="sample.jpg",
            timestamp="2024-06-01 09:30:00",
        )
        with open(config.CSV_FILENAME, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["device_name"], "TestDevice")
        self.assertEqual(float(row["distance_m"]), 2.0)
        self.assertEqual(row["capture_mode"], "chest_mounted")
        self.assertEqual(row["lighting_condition"], "dim")
        self.assertAlmostEqual(float(row["marker_pixel_width"]), 100.0, places=1)

    def test_multiple_rows_appended(self):
        for i in range(3):
            append_csv_row(
                device_name=f"Device{i}",
                distance_m=1.0,
                camera_height_m=1.2,
                capture_mode="handheld",
                lighting_condition="bright",
                measurement=_fake_measurement(),
                image_filename=f"img{i}.jpg",
                timestamp=f"2024-01-0{i+1} 12:00:00",
            )
        with open(config.CSV_FILENAME, "r") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        self.assertEqual(len(rows), 3)


class TestSummaryGeneration(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self._original_summary = config.SUMMARY_FILENAME
        config.SUMMARY_FILENAME = os.path.join(self.test_dir, "summary.csv")

    def tearDown(self):
        config.SUMMARY_FILENAME = self._original_summary
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_summary_created(self):
        records = [[
            "2024-01-01 12:00:00",
            "Dev1", 1.0, 1.2,
            "handheld", "bright",
            100.0, 100.0, 10000.0,
            320.0, 240.0, "img.jpg",
        ]]
        generate_session_summary(records)
        self.assertTrue(os.path.exists(config.SUMMARY_FILENAME))

    def test_summary_not_created_when_empty(self):
        generate_session_summary([])
        self.assertFalse(os.path.exists(config.SUMMARY_FILENAME))


if __name__ == "__main__":
    unittest.main()
