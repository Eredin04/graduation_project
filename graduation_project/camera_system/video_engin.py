import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
torch.set_num_threads(1)

import cv2
import numpy as np 
import json
import sys
from ultralytics import YOLO



model = YOLO('yolov8n-visdrone.pt')

with open('parking_spots.json', 'r') as file:
    parking_data = json.load(file)

for spot_name, data in parking_data.items():
    data['coordinates'] = np.array(data['coordinates'], dtype=np.int32)

video_path = sys.argv[1] 
cap = cv2.VideoCapture(video_path)



if not cap.isOpened():
    print(f"Error: Couldn't open the video")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)
if fps == 0 or np.isnan(fps):
    fps = 30.0


output_path = './assets/output_stabilized.mp4'
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

anchor_frame = cv2.imread('anchor_frame.jpg', cv2.IMREAD_GRAYSCALE)

orb = cv2.ORB_create(nfeatures=1000)
kp_anchor, desc_anchor = orb.detectAndCompute(anchor_frame, None)

matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)


while True:
    ret, frame = cap.read()
    if not ret:
        print("End of the video")
        break
    
    frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    kp_live, desc_live = orb.detectAndCompute(frame_gray, None)

    H = None

    if desc_live is not None and len(desc_live) > 0:
        matches = matcher.match(desc_anchor, desc_live)

        matches = sorted(matches, key=lambda x: x.distance)
        good_matches = matches[:50]

        if len(good_matches) >= 4:
            src_pts = np.float32([kp_anchor[m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
            dst_pts = np.float32([kp_live[m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2) 

            H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)


    dynamic_polygons = {}

    for spot_name, spot_data in parking_data.items():
        original_poly = spot_data['coordinates']
        if H is not None:

            pts = np.float32(original_poly).reshape(-1, 1, 2)
            shifted_pts = cv2.perspectiveTransform(pts, H)
            dynamic_polygons[spot_name] = np.int32(shifted_pts).reshape(-1, 2)

        else:
            dynamic_polygons[spot_name] = original_poly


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
               spot_polygon = dynamic_polygons[spot_name] 

                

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
        spot_polygon = dynamic_polygons[spot_name]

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

    out.write(frame)

    cv2.imshow('Smart Parking', frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break



cap.release()
out.release()
cv2.destroyAllWindows()


print(f'Saved')
