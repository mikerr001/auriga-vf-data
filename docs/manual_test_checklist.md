# Manual Test Checklist — auriga-vf-data

## Pre-Session Checks

- [ ] Camera is connected and accessible.
- [ ] ArUco marker is printed flat (4x4_50 dictionary, ID 0 recommended).
- [ ] Measurement tape is available.
- [ ] Capture area is clear and marker is mounted vertically.
- [ ] `dataset/bright/`, `dataset/moderate/`, `dataset/dim/` directories exist.
- [ ] `output/` directory exists.
- [ ] `requirements.txt` dependencies are installed (`pip install -r requirements.txt`).

---

## Launch Checks

- [ ] Application opens without error: `python main.py`
- [ ] Camera feed appears in preview pane.
- [ ] Detection status indicator shows red when no marker is visible.

---

## Camera Selection

- [ ] If multiple cameras: change camera index and click Switch.
- [ ] Feed updates to correct camera.

---

## Detection Checks

- [ ] Place marker in frame — indicator turns green.
- [ ] Partially obscure marker — indicator turns orange or red.
- [ ] Tilt marker beyond 20° — indicator turns orange with tilt warning.
- [ ] Marker too far (tiny in frame) — warning displayed.

---

## Capture Workflow

- [ ] Fill in all metadata fields.
- [ ] Press CAPTURE with marker detected and valid — success message shown.
- [ ] Image saved to correct `dataset/<lighting>/` directory.
- [ ] CSV row appended to `output/captures.csv`.
- [ ] Capture count increments.

---

## Validation Checks

- [ ] Leave device name blank — error shown, no save.
- [ ] Enter invalid camera height (0 or > 3) — error shown.
- [ ] Attempt capture with no marker — warning shown.
- [ ] Attempt capture with marker partially off-frame — warning shown.

---

## Session Summary

- [ ] Close application window after captures.
- [ ] `output/summary.csv` is generated.
- [ ] Summary contains correct totals by distance, lighting, and mode.

---

## Minimum Dataset Requirement

6 distances × 2 modes × 3 lighting conditions × 5 repetitions = **180 captures minimum**.

- [ ] Captures completed for all 6 distances (0.5 – 3.0 m).
- [ ] Both capture modes covered (chest_mounted, handheld).
- [ ] All 3 lighting conditions covered (bright, moderate, dim).
- [ ] Minimum 5 repetitions per combination.
