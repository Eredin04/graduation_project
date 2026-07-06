from ultralytics import YOLO

model = YOLO('Yolov8n-visdrone.pt')

results = model('../assets/big_parking_lot.png', classes=[3, 4, 5, 8])

for r in results:
	for box in r.boxes:
		detect_tensor = box.xyxy[0]
		detector = [int(val) for val in detect_tensor.tolist()]

		print(f'Detected : {detector}')
	r.save(filename='../assets/test.png')

