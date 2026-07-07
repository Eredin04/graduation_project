import cv2
import numpy as np
import json

parking_lot = []
click_history = []
current_spot_type = 'normal'


def my_callback(evt, x, y, flags, params):

    if evt == cv2.EVENT_LBUTTONDOWN:
        click_history.append([x, y])

        if len(click_history) == 2:
           x1, y1 = click_history[0]
           x2, y2 = click_history[1]

           point_1 = [x1, y1]
           point_2 = [x2, y1]
           point_3 = [x2, y2]
           point_4 = [x1, y2]

           shape = np.array([point_1, point_2, point_3, point_4], dtype=np.int32)
            
           cv2.polylines(img, [shape], isClosed=True, color=(0, 255, 0), thickness=2)
           parking_lot.append({
               'type': current_spot_type,
               'coordinates': [point_1, point_2, point_3, point_4]
               })
           print(f'parking spots: {parking_lot}')
           click_history.clear()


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

img = cv2.imread('./assets/occupied_parking2.jpg')
window_title = 'parking_lot'
cv2.namedWindow(window_title)
cv2.setMouseCallback(window_title, my_callback)

while True:
    cv2.imshow(window_title, img)
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('d'):
        current_spot_type = 'disable'
    elif key == ord('n'):
        current_spot_type = 'normal'
    elif key == ord('q'):
        break

cv2.destroyAllWindows()


parking_spots = {}

for index, spot in enumerate(parking_lot):
	spot_name = f'Spot_{index + 1}'
	parking_spots[spot_name] = spot

with open('parking_spots.json', 'w') as file:
	json.dump(parking_spots, file, indent=2)

print('Data saved successfully') 
