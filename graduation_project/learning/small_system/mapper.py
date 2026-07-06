import cv2
import numpy as np
import json

current_spot = []
parking_lot = []
click_history = []

def my_callback(evt, x, y, flags, params):
	if evt == cv2.EVENT_RBUTTONDOWN:
        click_history.append((x, y))
        current_spot.append((x, y)) 
        pritn(current_spot)


		# current_spot.append((x, y))
		# print(current_spot)
		# cv2.circle(img, (x, y), radius=2, color=(255, 0, 0), thickness= -1)
		# if len(current_spot) > 1:
		# 	cv2.line(img, current_spot[-2], current_spot[-1], thickness=1, color=(255, 0, 0), lineType=cv2.LINE_AA)
		# if len(current_spot) == 4:
		# 	parking_lot.append(current_spot.copy())
		# 	cv2.line(img, current_spot[0], current_spot[-1], thickness=1, color=(255, 0, 0), lineType=cv2.LINE_AA)
		# 	print('Parking Lot: ', parking_lot)
		# 	current_spot.clear()

img = cv2.imread('./assets/empty_parking.jpg')
window_title = 'parking_lot'
cv2.namedWindow(window_title)
cv2.setMouseCallback(window_title, my_callback)

while True:	
	cv2.imshow(window_title, img)
	if cv2.waitKey(1) & 0xFF == ord('q'):
		break



cv2.destroyAllWindows()


parking_spots = {}

for index, spot in enumerate(parking_lot):
	spot_name = f'Spot_{index + 1}'
	parking_spots[spot_name] = spot

with open('parking_spots.json', 'w') as file:
	json.dump(parking_spots, file, indent=2)

print('Data saved successfully') 








