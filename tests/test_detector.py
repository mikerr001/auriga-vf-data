import unittest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from detector import ArucoDetector, MarkerMeasurement


def _make_square_corners(cx, cy, size):
    half = size / 2
    return np.array([
        [cx - half, cy - half],
        [cx + half, cy - half],
        [cx + half, cy + half],
        [cx - half, cy + half],
    ], dtype=np.float32)


class TestMarkerDimensions(unittest.TestCase):
    def setUp(self):
        self.detector = ArucoDetector()

    def test_pixel_width_square(self):
        corners = _make_square_corners(320, 240, 100)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.pixel_width, 100.0, places=1)

    def test_pixel_height_square(self):
        corners = _make_square_corners(320, 240, 100)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.pixel_height, 100.0, places=1)

    def test_pixel_area_square(self):
        corners = _make_square_corners(320, 240, 100)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.pixel_area, 10000.0, delta=1.0)

    def test_center_x(self):
        corners = _make_square_corners(400, 300, 80)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.center_x, 400.0, places=1)

    def test_center_y(self):
        corners = _make_square_corners(400, 300, 80)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.center_y, 300.0, places=1)

    def test_tilt_zero_for_axis_aligned(self):
        corners = _make_square_corners(320, 240, 100)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.tilt_angle_deg, 0.0, places=1)

    def test_marker_id_preserved(self):
        corners = _make_square_corners(320, 240, 100)
        measurement = self.detector._compute_measurement(corners, marker_id=7)
        self.assertEqual(measurement.marker_id, 7)

    def test_smaller_marker_dimensions(self):
        corners = _make_square_corners(160, 120, 40)
        measurement = self.detector._compute_measurement(corners, marker_id=0)
        self.assertAlmostEqual(measurement.pixel_width, 40.0, places=1)
        self.assertAlmostEqual(measurement.pixel_height, 40.0, places=1)


class TestTiltComputation(unittest.TestCase):
    def setUp(self):
        self.detector = ArucoDetector()

    def test_positive_tilt(self):
        tl = np.array([100.0, 100.0])
        tr = np.array([200.0, 120.0])
        angle = self.detector._compute_tilt(tl, tr)
        expected = np.degrees(np.arctan2(20, 100))
        self.assertAlmostEqual(angle, expected, places=3)

    def test_zero_tilt(self):
        tl = np.array([100.0, 100.0])
        tr = np.array([200.0, 100.0])
        angle = self.detector._compute_tilt(tl, tr)
        self.assertAlmostEqual(angle, 0.0, places=3)


if __name__ == "__main__":
    unittest.main()
