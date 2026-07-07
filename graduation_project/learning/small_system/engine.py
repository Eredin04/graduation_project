from ultralytics import YOLO
import cv2
import numpy as np
import json

model = YOLO('Yolov8n-visdrone.pt')

with open('parking_spots.json', 'r') as file:
    raw_parking = json.load(file)

parking_spots = {}
total_free = 0
total_occupied = 0


car_class = 3 
cars = 0

for spot_name, spot_polygon in raw_parking.items():
    parking_spots[spot_name] = np.array(spot_polygon, dtype=np.int32)



frame = cv2.imread('./assets/occupied_parking.jpg')
if frame is None:
    raise ValueError("Image not found or unable to read")

height, width, channels = frame.shape

results = model('./assets/occupied_parking.jpg', classes=[3, 4, 5, 8], conf=0.25)

boxes = results[0].boxes

for spot_name, numpy_matrix in parking_spots.items():
    spot_canvas = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(spot_canvas, [numpy_matrix], 255)
    spot_area = cv2.countNonZero(spot_canvas)

    print(f'Size of {spot_name} is {spot_area} pixels')

    is_occupied = False

    for box in boxes:
        x1, y1, x2, y2 = [int(val) for val in box.xyxy[0].tolist()]

        classes = boxes.cls.tolist()         
        cars = classes.count(car_class)

        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 1)

        car_canvas = np.zeros((height, width), dtype=np.uint8)
        cv2.rectangle(car_canvas, (x1, y1), (x2, y2), 255, -1)

        overlap_canvas = cv2.bitwise_and(spot_canvas, car_canvas)
        overlap_area = cv2.countNonZero(overlap_canvas)

        overlap_percentage = (overlap_area / spot_area) * 100

        if overlap_percentage > 15.0:
            is_occupied = True
            print(f'Found A car Overlap: {overlap_percentage:.2f}%')
            break

    if is_occupied:
        print(f'{spot_name}: Occupied')
        color = (0, 0, 255)
        label = 'Occupied'
        total_occupied += 1
    else:
        print(f'{spot_name}: Free')
        color = (0, 255, 0)
        label = 'Free'
        total_free +=1
    
    total_parking_spots = total_free + total_occupied

    cv2.polylines(frame, [numpy_matrix], True, color, 1)
    
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (400, 200), (211, 211, 211), -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

    cv2.putText(frame, f'Number of Cars: {cars}', (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)

    cv2.putText(frame, f'Empty parking spots: {total_free}', (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)

    cv2.putText(frame, f'Occupied parking spots: {total_occupied}', (20, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)



cv2.imwrite('parking_spots.png', frame)



print(f'Total cars: {cars}')
print(f'Total parking spots: {total_parking_spots}')
print(f'Total free spots: {total_free}')
print(f'Total occupied spots: {total_occupied}')


print('\nworks well')
