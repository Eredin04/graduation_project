import cv2

video_path = './assets/fixed_drone.mp4'
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Error: Video isn't open")
else:
    print("Video opened successfully")

ret, frame = cap.read()

if ret:
    cv2.imshow('First Frame', cap)
    cv2.waitkey(0)
    cv2.destroyAllWindows()
else:
    print("Error: Couldn't open first frame")

cap.release()
