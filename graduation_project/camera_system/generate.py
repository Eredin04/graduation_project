import os
import cv2
import numpy as np
from pathlib import Path

# 1. Setup output directory and load image
os.makedirs("./results/phd_figures", exist_ok=True)
img_path = "./assets/occupied_parking2.jpg" if Path("./assets/occupied_parking2.jpg").exists() else "occupied_parking2.jpg"

frame = cv2.imread(img_path)
if frame is None:
    raise FileNotFoundError(f"Could not load {img_path}. Run inside camera_system/")
height, width, _ = frame.shape

# 2. Define the Target Spot (White Car Bay) and Two Vehicles
# Green Spot Polygon
spot_poly = np.array([[1038, 332], [1124, 332], [1124, 376], [1038, 376]], dtype=np.int32)

# Car A: Legally parked white car (overlaps spot)
legal_x1, legal_y1, legal_x2, legal_y2 = 1031, 334, 1121, 378
legal_cx, legal_cy = int((legal_x1 + legal_x2) / 2), int((legal_y1 + legal_y2) / 2)

# Car B: Simulated illegally parked car in the driving lane to the right
illegal_x1, illegal_y1, illegal_x2, illegal_y2 = 1145, 330, 1225, 385
illegal_cx, illegal_cy = int((illegal_x1 + illegal_x2) / 2), int((illegal_y1 + illegal_y2) / 2)

# 3. Generate the Single Spot Canvas
spot_canvas = np.zeros((height, width), dtype=np.uint8)
cv2.fillPoly(spot_canvas, [spot_poly], 255)

# 4. Generate Zoomed-In Panels (Crop Window capturing both cars)
pad_x, pad_y = 60, 60
crop_x1, crop_y1 = max(0, 1038 - pad_x), max(0, 332 - pad_y)
crop_x2, crop_y2 = min(width, 1225 + pad_x), min(height, 385 + pad_y)

def make_panel(img_crop, title, subtitle1, subtitle2):
    panel_w, panel_h = 520, 340
    resized = cv2.resize(img_crop, (panel_w, panel_h), interpolation=cv2.INTER_NEAREST)
    header = np.zeros((95, panel_w, 3), dtype=np.uint8)
    header[:] = (30, 30, 30)
    cv2.putText(header, title, (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)
    cv2.putText(header, subtitle1, (15, 58), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (220, 220, 220), 1)
    cv2.putText(header, subtitle2, (15, 82), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (150, 255, 150), 1)

    bordered = cv2.vconcat([header, resized])
    cv2.rectangle(bordered, (0, 0), (panel_w - 1, 95 + panel_h - 1), (100, 100, 100), 2)
    return bordered

# PANEL 1: Raw Input with Bounding Boxes
p1_img = frame.copy()
cv2.polylines(p1_img, [spot_poly], True, (0, 255, 0), 2)
cv2.rectangle(p1_img, (legal_x1, legal_y1), (legal_x2, legal_y2), (255, 255, 0), 2) # Cyan
cv2.rectangle(p1_img, (illegal_x1, illegal_y1), (illegal_x2, illegal_y2), (0, 165, 255), 2) # Orange
p1 = make_panel(
    p1_img[crop_y1:crop_y2, crop_x1:crop_x2],
    "1. Input: ROI + YOLO Detections",
    "Green: Mapped Parking Spot | Cyan: Car A",
    "Orange: Car B (Parked in driving lane)"
)

# PANEL 2: The Binary Spot Canvas
p2_img = cv2.cvtColor(spot_canvas, cv2.COLOR_GRAY2BGR)
p2 = make_panel(
    p2_img[crop_y1:crop_y2, crop_x1:crop_x2],
    "2. Memory Layer: Binary Mask (spot_canvas)",
    "Black (0) = Driving Lane / Background",
    "White (255) = Legal Parking Area"
)

# PANEL 3: Legal Car Centroid Check
p3_img = cv2.cvtColor(spot_canvas, cv2.COLOR_GRAY2BGR)
cv2.rectangle(p3_img, (legal_x1, legal_y1), (legal_x2, legal_y2), (255, 255, 0), 2)
# Draw Green Target
cv2.circle(p3_img, (legal_cx, legal_cy), 5, (0, 255, 0), -1)
cv2.line(p3_img, (legal_cx - 15, legal_cy), (legal_cx + 15, legal_cy), (0, 255, 0), 2)
cv2.line(p3_img, (legal_cx, legal_cy - 15), (legal_cx, legal_cy + 15), (0, 255, 0), 2)
val_legal = spot_canvas[legal_cy, legal_cx]
p3 = make_panel(
    p3_img[crop_y1:crop_y2, crop_x1:crop_x2],
    "3. Centroid Check: Car A (Legal)",
    f"Center Coordinates: ({legal_cx}, {legal_cy})",
    f"Lookup: spot_canvas[{legal_cy}, {legal_cx}] == {val_legal} -> OCCUPIED"
)

# PANEL 4: Illegal Car Centroid Check
p4_img = cv2.cvtColor(spot_canvas, cv2.COLOR_GRAY2BGR)
cv2.rectangle(p4_img, (illegal_x1, illegal_y1), (illegal_x2, illegal_y2), (0, 165, 255), 2)
# Draw Red Target
cv2.circle(p4_img, (illegal_cx, illegal_cy), 5, (0, 0, 255), -1)
cv2.line(p4_img, (illegal_cx - 15, illegal_cy), (illegal_cx + 15, illegal_cy), (0, 0, 255), 2)
cv2.line(p4_img, (illegal_cx, illegal_cy - 15), (illegal_cx, illegal_cy + 15), (0, 0, 255), 2)
val_illegal = spot_canvas[illegal_cy, illegal_cx]
p4 = make_panel(
    p4_img[crop_y1:crop_y2, crop_x1:crop_x2],
    "4. Centroid Check: Car B (Illegal)",
    f"Center Coordinates: ({illegal_cx}, {illegal_cy})",
    f"Lookup: spot_canvas[{illegal_cy}, {illegal_cx}] == {val_illegal} -> ILLEGAL"
)

# Stitch 2x2 Master Grid
row1 = cv2.hconcat([p1, p2])
row2 = cv2.hconcat([p3, p4])
master_grid = cv2.vconcat([row1, row2])

cv2.imwrite("./results/phd_figures/phd_centroid_diagram.png", master_grid)
print("✅ Centroid diagram generated: ./results/phd_figures/phd_centroid_diagram.png")
