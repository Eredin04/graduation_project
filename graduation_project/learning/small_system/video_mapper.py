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

            pt1 = [x1, y1]
            pt2 = [x2, y1]
            pt3 = [x2, y2]
            pt4 = [x1, y2]

            shape = np.array([pt1, pt2, pt3, pt4], dtype=np.int32)
            cv2.polylines(frame, [shape], isClosed=True, color=(0, 255, 0), thickness=2)

            parking_lot.append({
                'type': current_spot_type,
                'coordinates': [pt1, pt2, pt3, pt4]
                })
            print(f'parking spots: {parking_lot}')
            click_history.clear()



video_path = './assets/fixed_drone.mp4'
cap = cv2.VideoCapture(video_path)
window_title = 'first_frame'
cv2.namedWindow(window_title)
cv2.setMouseCallback(window_title, my_callback)

if not cap.isOpened():
    print("Error: Couldn't open the video")
else:
    print("Video opened successfully")

ret, frame = cap.read()
cap.release()

clean_frame = frame.copy()

while ret: 

    cv2.imshow(window_title, frame)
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

cv2.imwrite('anchor_frame.jpg', clean_frame)

print('Data saved successfully')
