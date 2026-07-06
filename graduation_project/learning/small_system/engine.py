from torch import dtype
from ultralytics import YOLO
import cv2
import numpy as np
import json

model = YOLO('Yolov8n-visdrone.pt')

with open('parking_spots.json', 'r') as file:
    raw_parking = json.load(file)

parking_spots = {}

frame = cv2.imread('./assets/big_parking_lot.png')
height, width, channels = frame.shape

results = model('./assets/big_parking_lot.png', classes=[3, 4, 5, 8], conf=0.25)

boxes = results[0].boxes

for spot_name, spot_polygon in raw_parking.items():
    numpy_matrix = np.array(spot_polygon, dtype=np.int32)
    parking_spots[spot_name] = numpy_matrix

    spot_canvas = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(spot_canvas, [numpy_matrix], 255)
    spot_area = cv2.countNonZero(spot_canvas)

    print(f'Size of {spot_name} is {spot_area} pixels')
    
    for box in boxes:
        x1, y1, x2, y2 = [int(val) for val in box.xyxy[0].tolist()]

        car_canvas = np.zeros((height, width), dtype=np.uint8)
        cv2.rectangle(car_canvas, (x1, y1), (x2, y2), 255, -1)

        overlap_canvas = cv2.bitwise_and(spot_canvas, car_canvas)
        overlap_area = cv2.countNonZero(overlap_canvas)
        
        overlap_percentage = (overlap_area / spot_area) * 100

        print(f'overlap_area for {spot_name} is {overlap_area}')
        break

print('\nworks well')
