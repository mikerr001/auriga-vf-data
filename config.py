ARUCO_DICT = 0

DISTANCES_M = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]

CAPTURE_MODES = ["chest_mounted", "handheld"]

LIGHTING_CONDITIONS = ["bright", "moderate", "dim"]

DATASET_DIR = "dataset"
OUTPUT_DIR = "output"

CSV_FILENAME = "output/captures.csv"
SUMMARY_FILENAME = "output/summary.csv"

CSV_COLUMNS = [
    "timestamp",
    "device_name",
    "distance_m",
    "camera_height_m",
    "capture_mode",
    "lighting_condition",
    "marker_pixel_width",
    "marker_pixel_height",
    "marker_pixel_area",
    "marker_center_x",
    "marker_center_y",
    "image_filename",
]

MAX_TILT_ANGLE_DEG = 20.0

CAMERA_FRAME_WIDTH = 1280
CAMERA_FRAME_HEIGHT = 720

PREVIEW_WIDTH = 640
PREVIEW_HEIGHT = 480

MIN_CAPTURES_PER_COMBINATION = 5
