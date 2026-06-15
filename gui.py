import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
from datetime import datetime
from typing import Optional
import threading

import config
from detector import ArucoDetector, MarkerMeasurement
from validator import validate_marker, validate_metadata
from exporter import (
    generate_image_filename,
    save_image,
    append_csv_row,
    generate_session_summary,
)


class AurigaVFApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("auriga-vf-data — Calibration Capture Tool")
        self.root.resizable(False, False)

        self.detector = ArucoDetector()
        self.cap: Optional[cv2.VideoCapture] = None
        self.current_frame: Optional[np.ndarray] = None
        self.current_measurement: Optional[MarkerMeasurement] = None
        self.frame_width = config.CAMERA_FRAME_WIDTH
        self.frame_height = config.CAMERA_FRAME_HEIGHT
        self.session_records: list = []
        self.capture_count = 0
        self._running = False
        self._camera_lock = threading.Lock()

        self._build_ui()
        self._start_camera()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=8)
        main_frame.grid(row=0, column=0, sticky="nsew")

        left_panel = ttk.Frame(main_frame)
        left_panel.grid(row=0, column=0, padx=(0, 8), sticky="n")

        self.canvas_label = ttk.Label(left_panel)
        self.canvas_label.grid(row=0, column=0)

        status_frame = ttk.LabelFrame(left_panel, text="Detection Status", padding=4)
        status_frame.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        self.detection_indicator = tk.Canvas(status_frame, width=18, height=18, bd=0, highlightthickness=0)
        self.detection_indicator.grid(row=0, column=0, padx=(0, 6))
        self._indicator_circle = self.detection_indicator.create_oval(2, 2, 16, 16, fill="red", outline="")

        self.detection_label = ttk.Label(status_frame, text="No marker", font=("TkFixedFont", 9))
        self.detection_label.grid(row=0, column=1, sticky="w")

        right_panel = ttk.Frame(main_frame)
        right_panel.grid(row=0, column=1, sticky="n")

        cam_frame = ttk.LabelFrame(right_panel, text="Camera", padding=4)
        cam_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        ttk.Label(cam_frame, text="Camera index:").grid(row=0, column=0, sticky="w")
        self.cam_index_var = tk.IntVar(value=0)
        cam_spin = ttk.Spinbox(cam_frame, from_=0, to=9, width=4, textvariable=self.cam_index_var)
        cam_spin.grid(row=0, column=1, sticky="w", padx=(4, 0))
        ttk.Button(cam_frame, text="Switch", command=self._switch_camera).grid(row=0, column=2, padx=(4, 0))

        meta_frame = ttk.LabelFrame(right_panel, text="Capture Metadata", padding=4)
        meta_frame.grid(row=1, column=0, sticky="ew", pady=(0, 6))

        ttk.Label(meta_frame, text="Device name:").grid(row=0, column=0, sticky="w", pady=2)
        self.device_name_var = tk.StringVar()
        ttk.Entry(meta_frame, textvariable=self.device_name_var, width=22).grid(row=0, column=1, sticky="ew", pady=2)

        ttk.Label(meta_frame, text="Distance (m):").grid(row=1, column=0, sticky="w", pady=2)
        self.distance_var = tk.DoubleVar(value=config.DISTANCES_M[0])
        dist_combo = ttk.Combobox(
            meta_frame,
            textvariable=self.distance_var,
            values=config.DISTANCES_M,
            width=10,
            state="readonly",
        )
        dist_combo.grid(row=1, column=1, sticky="ew", pady=2)

        ttk.Label(meta_frame, text="Camera height (m):").grid(row=2, column=0, sticky="w", pady=2)
        self.camera_height_var = tk.DoubleVar(value=1.2)
        ttk.Entry(meta_frame, textvariable=self.camera_height_var, width=10).grid(row=2, column=1, sticky="ew", pady=2)

        ttk.Label(meta_frame, text="Capture mode:").grid(row=3, column=0, sticky="w", pady=2)
        self.capture_mode_var = tk.StringVar(value=config.CAPTURE_MODES[0])
        mode_combo = ttk.Combobox(
            meta_frame,
            textvariable=self.capture_mode_var,
            values=config.CAPTURE_MODES,
            width=18,
            state="readonly",
        )
        mode_combo.grid(row=3, column=1, sticky="ew", pady=2)

        ttk.Label(meta_frame, text="Lighting:").grid(row=4, column=0, sticky="w", pady=2)
        self.lighting_var = tk.StringVar(value=config.LIGHTING_CONDITIONS[0])
        light_combo = ttk.Combobox(
            meta_frame,
            textvariable=self.lighting_var,
            values=config.LIGHTING_CONDITIONS,
            width=18,
            state="readonly",
        )
        light_combo.grid(row=4, column=1, sticky="ew", pady=2)

        self.capture_btn = ttk.Button(
            right_panel,
            text="CAPTURE",
            command=self._on_capture,
        )
        self.capture_btn.grid(row=2, column=0, sticky="ew", pady=6, ipady=8)

        count_frame = ttk.LabelFrame(right_panel, text="Session", padding=4)
        count_frame.grid(row=3, column=0, sticky="ew")

        self.count_label = ttk.Label(count_frame, text="Captures this session: 0", font=("TkFixedFont", 10))
        self.count_label.grid(row=0, column=0, sticky="w")

        self.last_status_label = ttk.Label(
            count_frame,
            text="",
            wraplength=220,
            foreground="gray",
            font=("TkFixedFont", 8),
        )
        self.last_status_label.grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.marker_info_label = ttk.Label(
            count_frame,
            text="",
            wraplength=220,
            foreground="darkblue",
            font=("TkFixedFont", 8),
        )
        self.marker_info_label.grid(row=2, column=0, sticky="w", pady=(2, 0))

    def _start_camera(self, index: int = 0):
        self._running = False
        if self.cap is not None:
            self.cap.release()

        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            self.detection_label.config(text="Camera not found")
            messagebox.showerror("Camera Error", f"Could not open camera index {index}.")
            return

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_FRAME_HEIGHT)
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self._running = True
        self._update_frame()

    def _switch_camera(self):
        idx = self.cam_index_var.get()
        self._start_camera(idx)

    def _update_frame(self):
        if not self._running:
            return

        ret, frame = self.cap.read()
        if not ret:
            self.detection_label.config(text="Camera disconnected")
            self.detection_indicator.itemconfig(self._indicator_circle, fill="red")
            self.root.after(1000, self._update_frame)
            return

        self.current_frame = frame.copy()
        measurement, msg = self.detector.detect(frame)
        self.current_measurement = measurement

        if measurement is not None:
            annotated = self.detector.draw_detection(frame, measurement)
            validation = validate_marker(measurement, self.frame_width, self.frame_height)
            if validation.valid:
                self.detection_indicator.itemconfig(self._indicator_circle, fill="green")
                self.detection_label.config(text=f"Marker #{measurement.marker_id} — VALID")
            else:
                self.detection_indicator.itemconfig(self._indicator_circle, fill="orange")
                self.detection_label.config(text=f"Invalid: {validation.reason}")
            self.marker_info_label.config(
                text=(
                    f"W:{measurement.pixel_width:.1f}px  "
                    f"H:{measurement.pixel_height:.1f}px  "
                    f"Tilt:{measurement.tilt_angle_deg:.1f}°"
                )
            )
        else:
            annotated = frame
            self.detection_indicator.itemconfig(self._indicator_circle, fill="red")
            self.detection_label.config(text=msg)
            self.marker_info_label.config(text="")

        preview = cv2.resize(annotated, (config.PREVIEW_WIDTH, config.PREVIEW_HEIGHT))
        rgb = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        photo = ImageTk.PhotoImage(image=img)
        self.canvas_label.config(image=photo)
        self.canvas_label.image = photo

        self.root.after(30, self._update_frame)

    def _on_capture(self):
        if self.current_frame is None:
            messagebox.showwarning("No Frame", "No camera frame available.")
            return

        try:
            device_name = self.device_name_var.get()
            distance_m = float(self.distance_var.get())
            camera_height_m = float(self.camera_height_var.get())
            capture_mode = self.capture_mode_var.get()
            lighting_condition = self.lighting_var.get()
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input: {e}")
            return

        meta_result = validate_metadata(
            device_name, distance_m, camera_height_m, capture_mode, lighting_condition
        )
        if not meta_result.valid:
            messagebox.showerror("Metadata Error", meta_result.reason)
            return

        if self.current_measurement is None:
            messagebox.showwarning("No Marker", "No ArUco marker detected in current frame.")
            return

        marker_result = validate_marker(
            self.current_measurement, self.frame_width, self.frame_height
        )
        if not marker_result.valid:
            messagebox.showwarning("Marker Invalid", marker_result.reason)
            return

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            filename = generate_image_filename(distance_m, capture_mode)
            saved_path = save_image(self.current_frame, lighting_condition, filename)

            append_csv_row(
                device_name=device_name,
                distance_m=distance_m,
                camera_height_m=camera_height_m,
                capture_mode=capture_mode,
                lighting_condition=lighting_condition,
                measurement=self.current_measurement,
                image_filename=saved_path,
                timestamp=timestamp,
            )

            row = [
                timestamp,
                device_name,
                distance_m,
                camera_height_m,
                capture_mode,
                lighting_condition,
                round(self.current_measurement.pixel_width, 4),
                round(self.current_measurement.pixel_height, 4),
                round(self.current_measurement.pixel_area, 4),
                round(self.current_measurement.center_x, 4),
                round(self.current_measurement.center_y, 4),
                saved_path,
            ]
            self.session_records.append(row)
            self.capture_count += 1

            self.count_label.config(text=f"Captures this session: {self.capture_count}")
            self.last_status_label.config(
                text=f"Saved: {saved_path}", foreground="green"
            )
        except Exception as e:
            self.last_status_label.config(text=f"Error: {e}", foreground="red")
            messagebox.showerror("Save Error", str(e))

    def _on_close(self):
        self._running = False
        if self.cap is not None:
            self.cap.release()

        if self.session_records:
            try:
                generate_session_summary(self.session_records)
            except Exception as e:
                print(f"Warning: could not write summary: {e}")

        self.root.destroy()
