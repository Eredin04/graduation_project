import cv2

current_spot = []
parking_lot = []


def my_callback(evt, x, y, flags, params):
    if evt == cv2.EVENT_RBUTTONDOWN:
        current_spot.append((x, y))
        print("current spots captures: ", current_spot)
        cv2.circle(img, (x, y), radius=1, color=(0, 0, 255), thickness=-1)
        if len(current_spot) > 1:
            cv2.line(
                img,
                current_spot[-2],
                current_spot[-1],
                thickness=1,
                color=(0, 0, 255),
                lineType=cv2.LINE_AA,
            )
        if len(current_spot) == 4:
            parking_lot.append(current_spot.copy())
            cv2.line(
                img,
                current_spot[0],
                current_spot[3],
                thickness=1,
                color=(0, 0, 255),
                lineType=cv2.LINE_AA,
            )
            print("current parking lot: ", parking_lot)
            current_spot.clear()


img = cv2.imread("assets/big_parking_lot.png")
window_title = "parking"
cv2.namedWindow(window_title)

cv2.setMouseCallback(window_title, my_callback)
while True:
    cv2.imshow(window_title, img)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# cv2.imwrite("assets/parking_slot_draw.png", img)
cv2.destroyAllWindows()
