# auriga-vf-data

**Scientific calibration dataset collection tool for the Auriga Virtual Fiducial system.**

This repository is the first component of the Auriga ecosystem. It does NOT implement navigation, hazard detection, or any assistive technology. Its sole purpose is to generate controlled calibration datasets by capturing ArUco marker measurements at known distances.

The resulting datasets will be used to derive and validate the mathematical relationships underlying Auriga's Virtual Fiducial (VF) distance estimation system.

---

## Project Purpose

The Auriga VF system estimates real-world distance by measuring the apparent pixel size of a known physical marker. To build that system, we need ground-truth data: how many pixels does a marker occupy at each distance, under varying conditions?

`auriga-vf-data` automates that data collection process.

---

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.11+ |
| Computer Vision | OpenCV (contrib) |
| Numerics | NumPy |
| Data Export | Pandas, CSV |
| GUI | Tkinter + Pillow |

---

## Experimental Setup

### Physical Requirements

- **ArUco marker**: printed on A4 paper, 4x4_50 dictionary
- **Marker size**: 15 × 15 cm minimum (printed size)
- Marker must remain **flat** and **vertical** during capture

### Distances

Captures are taken at 6 distances:

```
0.5 m | 1.0 m | 1.5 m | 2.0 m | 2.5 m | 3.0 m
```

### Capture Modes

| Mode | Description |
|------|-------------|
| `chest_mounted` | Camera held at chest height (~1.1–1.3 m) |
| `handheld` | Camera held at arm/eye level (~1.4–1.7 m) |

### Lighting Conditions

| Condition | Description |
|-----------|-------------|
| `bright` | Full indoor lighting |
| `moderate` | Reduced lighting (some lights off) |
| `dim` | Minimal lighting (lamp or indirect) |

### Minimum Captures

```
6 distances × 2 modes × 3 lighting conditions × 5 repetitions = 180 captures minimum
```

---

## How to Print ArUco Markers

1. Install OpenCV: `pip install opencv-contrib-python`
2. Generate a marker image:

```python
import cv2
aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
marker_img = cv2.aruco.generateImageMarker(aruco_dict, 0, 500)
cv2.imwrite("aruco_marker_id0.png", marker_img)
```

3. Print at full A4 size, ensuring the printed marker is at least 15 × 15 cm.
4. Mount flat on a rigid surface (foam board or taped to wall).

---

## Recommended Hallway Setup

```
[Camera]----0.5m----[Marker]
[Camera]----1.0m----[Marker]
...
[Camera]----3.0m----[Marker]
```

- Place the marker at the same height for each session.
- Use tape marks on the floor at each distance.
- Ensure the marker faces the camera directly (no angle).
- Verify good contrast between marker and background.

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Running the Application

```bash
python main.py
```

---

## Capture Workflow

1. **Launch** the application.
2. **Select camera** if multiple cameras are connected (change index, click Switch).
3. **Position** the marker at the desired distance.
4. **Fill in metadata**:
   - Device name (e.g., `Lenovo_Laptop_1`)
   - Distance (select from dropdown)
   - Camera height in metres (e.g., `1.2`)
   - Capture mode (`chest_mounted` or `handheld`)
   - Lighting condition
5. **Wait** for the detection indicator to turn green (valid marker detected).
6. **Press CAPTURE**.
7. Repeat for all combinations.
8. **Close** the application — a session summary is generated automatically.

### Detection Indicator

| Colour | Meaning |
|--------|---------|
| 🔴 Red | No marker detected |
| 🟠 Orange | Marker detected but invalid (tilt, clipping, too small) |
| 🟢 Green | Marker valid — ready to capture |

---

## Directory Structure

```
auriga-vf-data/
├── main.py           # Entry point
├── gui.py            # Tkinter GUI
├── detector.py       # ArUco detection and measurement
├── validator.py      # Capture validation logic
├── exporter.py       # CSV and image export
├── config.py         # Configuration constants
├── requirements.txt
├── README.md
├── dataset/
│   ├── bright/       # Images captured under bright lighting
│   ├── moderate/     # Images captured under moderate lighting
│   └── dim/          # Images captured under dim lighting
├── output/
│   ├── captures.csv  # Full capture log
│   └── summary.csv   # End-of-session summary
├── docs/
│   └── manual_test_checklist.md
└── tests/
    ├── test_detector.py
    ├── test_exporter.py
    └── test_validator.py
```

---

## CSV Schema

Each capture appends one row to `output/captures.csv`.

| Column | Type | Description |
|--------|------|-------------|
| `timestamp` | string | ISO datetime of capture |
| `device_name` | string | Operator-supplied device identifier |
| `distance_m` | float | Distance from camera to marker (metres) |
| `camera_height_m` | float | Height of camera above floor (metres) |
| `capture_mode` | string | `chest_mounted` or `handheld` |
| `lighting_condition` | string | `bright`, `moderate`, or `dim` |
| `marker_pixel_width` | float | Average horizontal pixel span of marker |
| `marker_pixel_height` | float | Average vertical pixel span of marker |
| `marker_pixel_area` | float | Pixel area of marker polygon |
| `marker_center_x` | float | X coordinate of marker centre (pixels) |
| `marker_center_y` | float | Y coordinate of marker centre (pixels) |
| `image_filename` | string | Relative path to saved image |

---

## Running Unit Tests

```bash
python -m unittest discover -s tests -v
```

---

## Known Limitations

- Requires a physical webcam; no video file playback.
- Single marker detection only (one marker per frame).
- Tilt validation uses the top edge angle only (roll estimate, not full pose).
- No camera calibration (intrinsic matrix) — pixel measurements are raw, not undistorted.
- Tkinter preview may flicker on some systems under high CPU load.
- Not tested on macOS.

---

## Future Integration Path

The datasets produced here will be consumed by `auriga-vf-core` to:

1. Derive Virtual Fiducial scaling relationships (`pixel_width ~ f(distance)`).
2. Validate distance estimation equations.
3. Inform `HorizonSolver` experiments.
4. Produce lookup tables or regression models for real-time VF inference.

Do not modify the CSV schema without updating `auriga-vf-core` accordingly.

---

## Experimental Integrity

- Capture at least 5 repetitions per experimental combination.
- Record the actual measured distance, not an approximation.
- Use a consistent device name per physical device.
- Do not mix lighting conditions mid-session without clearly re-labelling.
- Keep the marker flat — even slight bowing affects pixel measurements.
