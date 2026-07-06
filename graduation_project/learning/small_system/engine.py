from ultralytics import YOLO
import cv2
import numpy as np
import json

model = YOLO('Yolov8n-visdrone.pt')

with open('parking_spots.json', 'r') as file:
    raw_parking = json.load(file)

parking_spots = {}

for spot_name, spot_polygon in raw_parking.items():
    parking_spots[spot_name] = np.array(spot_polygon, dtype=np.int32)



frame = cv2.imread('./assets/big_parking_lot.png')
if frame is None:
    raise ValueError("Image not found or unable to read")

height, width, channels = frame.shape

results = model('./assets/big_parking_lot.png', classes=[3, 4, 5, 8], conf=0.25)

boxes = results[0].boxes

for spot_name, numpy_matrix in parking_spots.items():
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

        if overlap_percentage > 15.0:
            is_occupied = True
            print(f'Found A car Overlap: {overlap_percentage:.2f}%')
            break

    if is_occupied:
        print(f'{spot_name}: Occupied')
        color = (0, 0, 255)
        label = 'Occupied'
    else:
        print(f'{spot_name}: Free')
        color = (0, 255, 0)
        label = 'Free'

    cv2.polylines(frame, [numpy_matrix], True, color, 2)
    x_min = numpy_matrix[:,0].min()
    y_min = numpy_matrix[:,1].min()
    cv2.putText(frame, label, (x_min, y_min), cv2.FONT_ITALIC, 0.6, color, 1)

cv2.imwrite('parking_spots.png', frame)


print('\nworks well')
