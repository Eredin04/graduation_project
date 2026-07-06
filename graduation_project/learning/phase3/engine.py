import cv2
import numpy as np
from ultralytics import YOLO

model = YOLO('Yolov8n-visdrone.pt')

parking_spots = {
	"Spot_A": np.array([[537, 135], [537, 40], [606, 38], [603, 131]], dtype=np.int32),
	"Spot_B": np.array([[669, 134], [671, 38], [606, 37], [605, 132]], dtype=np.int32)
}


frame = cv2.imread('../assets/big_parking_lot.png')
height, width, channels = frame.shape

results = model('../assets/big_parking_lot.png', classes=[3, 4, 5, 8], conf=0.25)

boxes = results[0].boxes

for spot_name, spot_polygon in parking_spots.items():
	print(f'Checkcing {spot_name}...')
	
	spot_canvas = np.zeros((height, width), dtype=np.uint8)
	
	cv2.fillPoly(spot_canvas, [spot_polygon], 255)
	spot_area = cv2.countNonZero(spot_canvas)
	

	print(f"  -> Size of {spot_name} is {spot_area} pixels.")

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
			print(f' -> Found a Car Overlap: {overlap_percentage:.2f}%') 
			break

	if is_occupied:
		print(f'{spot_name}: occupied')
		color = (0, 0, 255)
		label = 'Occupied'
	else:
		print(f'{spot_name}: vacant')
		color = (0, 255, 0)
		label = 'Vacant'

	cv2.polylines(frame, [spot_polygon], True, color, 2)

	
print('\n--- Engine Shutdown ---')
