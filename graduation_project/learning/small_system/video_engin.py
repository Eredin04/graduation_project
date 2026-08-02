import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
torch.set_num_threads(1)

import cv2
import numpy as np 
import json
from ultralytics import YOLO



model = YOLO('yolov8n-visdrone.pt')

with open('parking_spots.json', 'r') as file:
    parking_data = json.load(file)

for spot_name, data in parking_data.items():
    data['coordinates'] = np.array(data['coordinates'], dtype=np.int32)

video_path = './assets/fixed_drone.mp4'
cap = cv2.VideoCapture(video_path)
   
if not cap.isOpened():
    print(f"Error: Couldn't open the video")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("End of the video")
        break

    total_free = 0
    total_occupied = 0 
    total_vehicles = 0



    for spot_name, spot_data in parking_data.items():
        spot_data['occupied'] = False

    results = model(frame,classes=[3, 4, 5, 8], verbose=False)

        
    for r in results:
        boxes = r.boxes


        for box in boxes:
            
            x1, y1, x2, y2 = box.xyxy[0]

            cx = int((x1 + x2)/2)
            cy = int((y1 + y2)/2)

            for spot_name, spot_data in parking_data.items():
                spot_type = spot_data['type']
                spot_polygon = spot_data['coordinates']

                

                if cv2.pointPolygonTest(spot_polygon, (cx, cy), False) >= 0:
                    spot_data['occupied'] = True
                    break


# boxes = results[0].boxes 
# for box in boxes:
#     x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
#
#     cx = int((x1 + x2)/2)
#     cy = int((y1 + y2)/2)
#
#     cv2.circle(frame, (cx, cy), 5, (255, 255, 255), -1)
#
#     for spot_name, data in parking_data.items():
#
#         spot_type = data['type']
#         spot_polygon = data['coordinates']
#
#         if spot_type == 'disable':
#             continue
#
#         if cv2.pointPolygonTest(spot_polygon, (cx, cy), False) >= 0:
#             data['occupied'] = True
#
#             car_detection = (int(x1), int(y1), int(x2), int(y2))
#             legaly_parking_cars.add(car_detection)
#             break
#

    for spot_name, spot_data in parking_data.items():
        spot_type = spot_data['type']
        spot_polygon = spot_data['coordinates']

        is_occupied = spot_data['occupied']

        if is_occupied:
            color = (0, 0, 255)
            total_occupied += 1
        else:
            color = (255, 0, 0) if spot_type == 'disable' else (0, 255, 0)
            label = 'Free'
            total_free += 1
        
        cv2.polylines(frame, [spot_polygon], isClosed=True, color=color, thickness=2)

  

    

# for spot_name, data in parking_data.items():
#
#     spot_type = data['type']
#     spot_polygon = data['coordinates']
#     is_occupied = data['occupied']
#
#     if is_occupied:
#         color = (0, 0, 255)
#         label = 'Occupied'
#         total_occupied +=1
#     else:
#         color = (255, 0, 0) if spot_type == 'disable' else (0, 255, 0)
#         label = 'Free'
#         total_free += 1
#
#     cv2.polylines(frame, [spot_polygon], isClosed=True, color=color, thickness=2)
#


    total_parking_spots = total_occupied + total_free

    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (350, 140), (211, 211, 211), -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

    cv2.putText(frame, f'Total parking spots: {total_parking_spots}', (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)
    cv2.putText(frame, f'Empty parking spots: {total_free}', (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)
    cv2.putText(frame, f'Occupied parking spots: {total_occupied}', (20, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (30, 30, 30), 2)



    cv2.imshow('Smart Parking', frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        cv2.imwrite('parking_spots.png', frame)

cap.release()
cv2.destroyAllWindows()
