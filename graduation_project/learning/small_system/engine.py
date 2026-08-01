import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
torch.set_num_threads(1)
from ultralytics import YOLO
import cv2
import numpy as np
import json

print('Initializing Model...')

model = YOLO('yolov8n-visdrone.pt')

with open('parking_spots.json', 'r') as file:
    raw_parking = json.load(file)

parking_spots = {}
total_free = 0
total_occupied = 0
legaly_parking_cars = set()
total_illegal_parking = 0
# car_class = 3 
cars = 0

    # base_color = (255, 0, 0) if spot_type == 'disable' else (0, 255, 0)



frame = cv2.imread('./assets/occupied_parking2.jpg')

if frame is None:
    raise ValueError("Image not found or unable to read")

height, width, channels = frame.shape

print('Running YOLO inference on Apple Silicon GPU...')
results = model('./assets/occupied_parking2.jpg', classes=[3, 4, 5, 8], conf=0.25, agnostic_nms=True)

print("Extracting boxes..")
boxes = results[0].boxes

total_vechiles = len(boxes)

for spot_name, spot_data in raw_parking.items():
    spot_type = spot_data["type"]
    spot_polygon = spot_data["coordinates"]
    numpy_matrix = np.array(spot_polygon, dtype=np.int32)

    spot_canvas = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(spot_canvas, [numpy_matrix], 255)
    spot_area = cv2.countNonZero(spot_canvas)
    
    print(f'Size of {spot_name} is {spot_area} pixels')

    is_occupied = False

    for box in boxes:
        x1, y1, x2, y2 = [int(val) for val in box.xyxy[0].tolist()]


        car_canvas = np.zeros((height, width), dtype=np.uint8)
        cv2.rectangle(car_canvas, (x1, y1), (x2, y2), 255, -1)

        overlap_canvas = cv2.bitwise_and(spot_canvas, car_canvas)
        overlap_area = cv2.countNonZero(overlap_canvas)

        overlap_percentage = (overlap_area / spot_area) * 100

        # if overlap_percentage > 15.0:
        #     is_occupied = True
        #     print(f'Found A car Overlap: {overlap_percentage:.2f}%')
        #
        #     car_detection = (x1, y1, x2, y2)
        #     legaly_parking_cars.add(car_detection)
        #     break
        #

        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)

        if 0 <= cy < height and 0 <= cx < width:
            if spot_canvas[cy, cx] == 255:
                is_occupied = True

                car_detection = (x1, y1, x2, y2)
                legaly_parking_cars.add(car_detection)
                break



    if is_occupied:
        print(f'{spot_name}: Occupied')
        color = (0, 0, 255)
        label = 'Occupied'
        total_occupied += 1
    else:
        print(f'{spot_name}: Free')
        color = (255, 0, 0) if spot_type == 'disable' else (0, 255, 0)
        label = 'Free'
        total_free +=1
        
    cv2.polylines(frame, [numpy_matrix], True, color, 1)


for box in boxes:
    x1, y1, x2, y2 = [int(val) for val in box.xyxy[0].tolist()] 
    car_detection = (x1, y1, x2, y2)


    if car_detection not in legaly_parking_cars:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 165, 255), 1)
        total_illegal_parking += 1
    else:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 1)




total_parking_spots = total_free + total_occupied

    
overlay = frame.copy()
cv2.rectangle(overlay, (10, 10), (400, 200), (211, 211, 211), -1)
cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

cv2.putText(frame, f'Number of Cars: {total_vechiles}', (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)

cv2.putText(frame, f'Empty parking spots: {total_free}', (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)

cv2.putText(frame, f'Occupied parking spots: {total_occupied}', (20, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)
cv2.putText(frame, f'Total illegal parking: {total_illegal_parking}', (20, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)
# cv2.putText(frame, f'Classes used in the code {car_class}', (20, 205), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)



cv2.imwrite('parking_spots.png', frame)



print(f'Total cars: {total_vechiles}')
print(f'Total parking spots: {total_parking_spots}')
print(f'Total free spots: {total_free}')
print(f'Total occupied spots: {total_occupied}')


print('\nworks well')
