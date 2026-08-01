from ultralytics import solutions 
import cv2
import torch
torch.set_num_threads(1)
import json

cap = cv2.VideoCapture("./assets/fixed_drone.mp4")
assert cap.isOpened(), "Error reading video file"

w, h, fps = (int(cap.get(x)) for x in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT, cv2.CAP_PROP_FPS))
video_writer = cv2.VideoWriter("parking managemnet.avi", cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

parkingmanager = solutions.ParkingManagement(
        model='yolov8n-visdrone.pt',
        json_file="bounding_boxes.json",
        )

while cap.isOpened():
    ret, im0 = cap.read()
    if not ret:
        break

    results = parkingmanager(im0)

    video_writer.write(results.plot_im)

cap.release()
video_writer.release()
cv2.destroyAllWindows()
