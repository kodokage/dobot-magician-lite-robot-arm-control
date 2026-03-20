"""Senses red objects and picks them up with a Dobot Magician robotic arm."""


import cv2
import numpy as np
from serial.tools import list_ports
import keyboard
import time
import pydobot 

#Magician lite robot arm is connected to COM9, but you may need to change this
device = pydobot.Dobot(port='COM9', verbose=False)

#move to home position
device.move_to(250, 0, 145, 1.00, wait=True)
device.grip(False)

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

    # cv2.imshow("frame", frame)
    # cv2.imshow("mask", mask)

    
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

            print('You Pressed A Key!')
            device.move_to(270, 0, -20, 3, wait=True)
            (x, y, z, r, j1, j2, j3, j4) = device.pose()
            print(f'x:{x} y:{y} z:{z}')  
            device.grip(True)
            time.sleep(0.1)
            device.move_to(270, 0, 145, 3, wait=True)
            device.move_to(270, 110, -20, 3, wait=True)
            device.grip(False)
            time.sleep(0.1)
            device.move_to(270, 0, 145, 3, wait=True)

   
    if cv2.waitKey(1) & 0xFF == 27:
        break


    
cap.release()
cv2.destroyAllWindows()