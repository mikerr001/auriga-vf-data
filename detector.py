import cv2
import numpy as np
from dataclasses import dataclass
from typing import Optional, Tuple
import config


@dataclass
class MarkerMeasurement:
    corners: np.ndarray
    marker_id: int
    pixel_width: float
    pixel_height: float
    pixel_area: float
    center_x: float
    center_y: float
    tilt_angle_deg: float


class ArucoDetector:
    def __init__(self):
        aruco_dict = cv2.aruco.getPredefinedDictionary(config.ARUCO_DICT)
        params = cv2.aruco.DetectorParameters()
        self._detector = cv2.aruco.ArucoDetector(aruco_dict, params)

    def detect(self, frame: np.ndarray) -> Tuple[Optional[MarkerMeasurement], str]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners_list, ids, _ = self._detector.detectMarkers(gray)

        if ids is None or len(ids) == 0:
            return None, "No marker detected."

        if len(ids) > 1:
            return None, "Multiple markers detected. Only one allowed."

        corners = corners_list[0][0]
        marker_id = int(ids[0][0])
        measurement = self._compute_measurement(corners, marker_id)
        return measurement, "OK"

    def _compute_measurement(self, corners: np.ndarray, marker_id: int) -> MarkerMeasurement:
        tl, tr, br, bl = corners

        top_width = np.linalg.norm(tr - tl)
        bottom_width = np.linalg.norm(br - bl)
        left_height = np.linalg.norm(bl - tl)
        right_height = np.linalg.norm(br - tr)

        pixel_width = float((top_width + bottom_width) / 2.0)
        pixel_height = float((left_height + right_height) / 2.0)
        pixel_area = float(cv2.contourArea(corners.astype(np.float32)))

        center_x = float(np.mean(corners[:, 0]))
        center_y = float(np.mean(corners[:, 1]))

        tilt_angle_deg = self._compute_tilt(tl, tr)

        return MarkerMeasurement(
            corners=corners,
            marker_id=marker_id,
            pixel_width=pixel_width,
            pixel_height=pixel_height,
            pixel_area=pixel_area,
            center_x=center_x,
            center_y=center_y,
            tilt_angle_deg=tilt_angle_deg,
        )

    def _compute_tilt(self, tl: np.ndarray, tr: np.ndarray) -> float:
        dx = tr[0] - tl[0]
        dy = tr[1] - tl[1]
        angle_rad = np.arctan2(dy, dx)
        return float(np.degrees(angle_rad))

    def draw_detection(self, frame: np.ndarray, measurement: MarkerMeasurement) -> np.ndarray:
        annotated = frame.copy()
        corners_array = np.array([measurement.corners], dtype=np.float32)
        cv2.aruco.drawDetectedMarkers(annotated, [corners_array])

        cx, cy = int(measurement.center_x), int(measurement.center_y)
        text = (
            f"W:{measurement.pixel_width:.1f}px "
            f"H:{measurement.pixel_height:.1f}px "
            f"Tilt:{measurement.tilt_angle_deg:.1f}deg"
        )
        cv2.putText(annotated, text, (cx - 100, cy - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        return annotated
