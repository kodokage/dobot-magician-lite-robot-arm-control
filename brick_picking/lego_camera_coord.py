import cv2
import numpy as np
import pydobot
import time

device = pydobot.Dobot(port='COM9', verbose=False)
device.move_to(250, 0, 145, 1.00, wait=True)
time.sleep(1)  # wait for the robot to reach the position

cap = cv2.VideoCapture(1)


while True:
    ret, frame = cap.read()
    if not ret:
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # red mask
    lower1 = np.array([0, 120, 70])
    upper1 = np.array([10, 255, 255])
    lower2 = np.array([170, 120, 70])
    upper2 = np.array([180, 255, 255])

    mask = cv2.inRange(hsv, lower1, upper1) + cv2.inRange(hsv, lower2, upper2)

    # clean noise
    kernel = np.ones((5,5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        c = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(c)

        if area > 2000:
            M = cv2.moments(c)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])

                print("Pixel:", cx, cy)

                # draw
                cv2.circle(frame, (cx, cy), 5, (0,255,0), -1)

    cv2.imshow("frame", frame)
    cv2.imshow("mask", mask)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()

#C = Pixel: 403 176  x:242.15377807617188 y:100.56603240966797 z:-20.763912200927734
#F = Pixel: 262 250  x:341.5390930175781 y:98.42537689208984 z:-15.492212295532227
#A = Pixel: 221 265  x:237.7689666748047 y:-96.42161560058594 z:-15.829991340637207
#D = Pixel: 230 294  x:337.7799072265625 y:-98.8119888305664 z:-14.964723587036133


px_min, px_max = 221, 403
py_min, py_max = 176, 294

rx_min, rx_max = 242.15, 341.54  # mm
ry_min, ry_max = -98.811, 100.566

def pixel_to_robot(px, py):
    rx = rx_min + (px - px_min) * (rx_max - rx_min) / (px_max - px_min)
    ry = ry_min + (py - py_min) * (ry_max - ry_min) / (py_max - py_min)
    return rx, ry

rx, ry = pixel_to_robot(cx, cy)

print("Robot:", rx, ry)

# example movement
device.move_to(rx, ry, 50, 0, wait=True)

