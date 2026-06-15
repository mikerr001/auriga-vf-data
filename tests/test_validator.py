import unittest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from detector import MarkerMeasurement
from validator import validate_marker, validate_metadata
import config


def _make_measurement(
    cx=320.0, cy=240.0,
    pixel_width=100.0, pixel_height=100.0,
    pixel_area=10000.0, tilt_angle_deg=0.0
):
    half = 50.0
    corners = np.array([
        [cx - half, cy - half],
        [cx + half, cy - half],
        [cx + half, cy + half],
        [cx - half, cy + half],
    ], dtype=np.float32)
    return MarkerMeasurement(
        corners=corners,
        marker_id=0,
        pixel_width=pixel_width,
        pixel_height=pixel_height,
        pixel_area=pixel_area,
        center_x=cx,
        center_y=cy,
        tilt_angle_deg=tilt_angle_deg,
    )


class TestMarkerValidation(unittest.TestCase):
    def test_valid_marker(self):
        m = _make_measurement()
        result = validate_marker(m, 640, 480)
        self.assertTrue(result.valid)

    def test_marker_out_of_frame_left(self):
        m = _make_measurement(cx=20.0)
        result = validate_marker(m, 640, 480)
        self.assertFalse(result.valid)
        self.assertIn("frame", result.reason.lower())

    def test_marker_out_of_frame_right(self):
        m = _make_measurement(cx=620.0)
        result = validate_marker(m, 640, 480)
        self.assertFalse(result.valid)

    def test_marker_tilt_too_large(self):
        m = _make_measurement(tilt_angle_deg=25.0)
        result = validate_marker(m, 640, 480)
        self.assertFalse(result.valid)
        self.assertIn("tilt", result.reason.lower())

    def test_marker_tilt_within_limit(self):
        m = _make_measurement(tilt_angle_deg=15.0)
        result = validate_marker(m, 640, 480)
        self.assertTrue(result.valid)

    def test_marker_too_small(self):
        m = _make_measurement(pixel_width=5.0, pixel_height=5.0)
        result = validate_marker(m, 640, 480)
        self.assertFalse(result.valid)
        self.assertIn("small", result.reason.lower())


class TestMetadataValidation(unittest.TestCase):
    def _valid(self):
        return validate_metadata("TestDevice", 1.0, 1.2, "handheld", "bright")

    def test_valid_metadata(self):
        result = self._valid()
        self.assertTrue(result.valid)

    def test_missing_device_name(self):
        result = validate_metadata("", 1.0, 1.2, "handheld", "bright")
        self.assertFalse(result.valid)
        self.assertIn("device", result.reason.lower())

    def test_invalid_distance(self):
        result = validate_metadata("Dev", 1.3, 1.2, "handheld", "bright")
        self.assertFalse(result.valid)
        self.assertIn("distance", result.reason.lower())

    def test_valid_all_distances(self):
        for d in config.DISTANCES_M:
            result = validate_metadata("Dev", d, 1.2, "handheld", "bright")
            self.assertTrue(result.valid, f"Expected valid for distance={d}")

    def test_invalid_capture_mode(self):
        result = validate_metadata("Dev", 1.0, 1.2, "drone_mounted", "bright")
        self.assertFalse(result.valid)
        self.assertIn("mode", result.reason.lower())

    def test_invalid_lighting(self):
        result = validate_metadata("Dev", 1.0, 1.2, "handheld", "ultraviolet")
        self.assertFalse(result.valid)
        self.assertIn("lighting", result.reason.lower())

    def test_camera_height_zero(self):
        result = validate_metadata("Dev", 1.0, 0.0, "handheld", "bright")
        self.assertFalse(result.valid)
        self.assertIn("height", result.reason.lower())

    def test_camera_height_too_large(self):
        result = validate_metadata("Dev", 1.0, 4.0, "handheld", "bright")
        self.assertFalse(result.valid)


if __name__ == "__main__":
    unittest.main()
