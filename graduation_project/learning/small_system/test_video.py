import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
torch.set_num_threads(1)

import cv2
import numpy as np
import json
from ultralytics import YOLO

# ==========================================
# 1. SETUP & INITIALIZATION
# ==========================================
print("Loading YOLO model (Apple Silicon optimized)...")
# Note: change 'yolov8s.pt' if you are using a different model size
model = YOLO('yolov8s.pt') 

print("Loading parking spots from JSON...")
with open('parking_spots.json', 'r') as file:
    parking_data = json.load(file)

# Convert all JSON coordinates to numpy arrays once at the start
for spot_name, spot_data in parking_data.items():
    spot_data['coordinates'] = np.array(spot_data['coordinates'], dtype=np.int32)

# Set this to your actual video path for testing
video_path = './assets/fixed_drone.mp4'
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print(f"Error: Could not open video at {video_path}")
    exit()

print("Engine starting! Press 'q' to quit, 's' to take a screenshot.")

# ==========================================
# 2. MAIN VIDEO LOOP
# ==========================================
while True:
    ret, frame = cap.read()
    if not ret:
        print("End of video stream.")
        break

    # Reset tracking variables for this frame
    total_free = 0
    total_occupied = 0
    total_vehicles = 0
    
    for spot_name, spot_data in parking_data.items():
        spot_data['occupied'] = False

    # Run YOLO inference (classes: 2=car, 3=motorcycle, 5=bus, 7=truck)
    results = model(frame, classes=[2, 3, 5, 7], verbose=False)

    # ==========================================
    # 3. THE CHECKING LOOP
    # ==========================================
    for r in results:
        boxes = r.boxes
        total_vehicles += len(boxes)
        
        for box in boxes:
            # Get bounding box coordinates and center point
            x1, y1, x2, y2 = box.xyxy[0]
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)
            
            # Check this vehicle against all parking spots
            for spot_name, spot_data in parking_data.items():
                spot_type = spot_data["type"]
                spot_polygon = spot_data["coordinates"]
                
                if spot_type == 'disable':
                    continue
                    
                # The Math: Ray-casting (Even-Odd rule)
                if cv2.pointPolygonTest(spot_polygon, (cx, cy), False) >= 0:
                    spot_data['occupied'] = True
                    break # Vehicle assigned to this spot, move to next vehicle

    # ==========================================
    # 4. THE DRAWING LOOP
    # ==========================================
    for spot_name, spot_data in parking_data.items():
        # Using your clean variables
        spot_type = spot_data["type"]
        spot_polygon = spot_data["coordinates"]
        is_occupied = spot_data['occupied']
        
        if is_occupied:
            color = (0, 0, 255) # Red
            total_occupied += 1
        else:
            # Green for free spots, Blue for disabled/admin spots
            color = (255, 0, 0) if spot_type == 'disable' else (0, 255, 0)
            if spot_type != 'disable':
                total_free += 1
            
        cv2.polylines(frame, [spot_polygon], isClosed=True, color=color, thickness=2)

    # ==========================================
    # 5. THE CLEAN HUD OVERLAY
    # ==========================================
    total_parking_spots = total_free + total_occupied
    
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (350, 140), (211, 211, 211), -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

    cv2.putText(frame, f'Total parking spots: {total_parking_spots}', (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)
    cv2.putText(frame, f'Empty parking spots: {total_free}', (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)
    cv2.putText(frame, f'Occupied parking spots: {total_occupied}', (20, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)

    # Show the final frame
    cv2.imshow('Smart Parking Engine - Live Feed', frame)
    
    # ==========================================
    # 6. KEYBOARD CONTROLS
    # ==========================================
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        cv2.imwrite('parking_spots.png', frame)
        print("📸 Screenshot saved to parking_spots.png!")

# ==========================================
# 7. CLEANUP & SUMMARY
# ==========================================
cap.release()
cv2.destroyAllWindows()

print("\n--- FINAL SUMMARY ---")
print(f'Total vehicles detected in final frame: {total_vehicles}')
print(f'Total parking spots: {total_parking_spots}')
print(f'Total free spots: {total_free}')
print(f'Total occupied spots: {total_occupied}')
