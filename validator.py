import numpy as np
from detector import MarkerMeasurement
import config


class ValidationResult:
    def __init__(self, valid: bool, reason: str = ""):
        self.valid = valid
        self.reason = reason


def validate_marker(
    measurement: MarkerMeasurement,
    frame_width: int,
    frame_height: int,
) -> ValidationResult:
    result = _check_within_frame(measurement, frame_width, frame_height)
    if not result.valid:
        return result

    result = _check_tilt(measurement)
    if not result.valid:
        return result

    result = _check_minimum_size(measurement)
    if not result.valid:
        return result

    return ValidationResult(True)


def _check_within_frame(
    measurement: MarkerMeasurement,
    frame_width: int,
    frame_height: int,
) -> ValidationResult:
    margin = 5
    for corner in measurement.corners:
        x, y = corner
        if x < margin or x > (frame_width - margin):
            return ValidationResult(False, "Marker partially outside frame (horizontal).")
        if y < margin or y > (frame_height - margin):
            return ValidationResult(False, "Marker partially outside frame (vertical).")
    return ValidationResult(True)


def _check_tilt(measurement: MarkerMeasurement) -> ValidationResult:
    tilt = abs(measurement.tilt_angle_deg)
    if tilt > config.MAX_TILT_ANGLE_DEG:
        return ValidationResult(
            False,
            f"Marker tilt too large: {tilt:.1f}° (max {config.MAX_TILT_ANGLE_DEG}°).",
        )
    return ValidationResult(True)


def _check_minimum_size(measurement: MarkerMeasurement) -> ValidationResult:
    if measurement.pixel_width < 10 or measurement.pixel_height < 10:
        return ValidationResult(False, "Marker too small in frame — move closer or check focus.")
    return ValidationResult(True)


def validate_metadata(
    device_name: str,
    distance_m: float,
    camera_height_m: float,
    capture_mode: str,
    lighting_condition: str,
) -> ValidationResult:
    if not device_name or not device_name.strip():
        return ValidationResult(False, "Device name is required.")

    if distance_m not in config.DISTANCES_M:
        return ValidationResult(
            False,
            f"Distance must be one of {config.DISTANCES_M}. Got {distance_m}.",
        )

    if camera_height_m <= 0 or camera_height_m > 3.0:
        return ValidationResult(
            False,
            "Camera height must be between 0 and 3.0 metres.",
        )

    if capture_mode not in config.CAPTURE_MODES:
        return ValidationResult(
            False,
            f"Capture mode must be one of {config.CAPTURE_MODES}. Got '{capture_mode}'.",
        )

    if lighting_condition not in config.LIGHTING_CONDITIONS:
        return ValidationResult(
            False,
            f"Lighting must be one of {config.LIGHTING_CONDITIONS}. Got '{lighting_condition}'.",
        )

    return ValidationResult(True)
