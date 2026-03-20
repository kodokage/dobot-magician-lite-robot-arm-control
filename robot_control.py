import cv2
import numpy as np
import time
import pydobot
from pydobot.message import Message

print("Connecting directly to Magician Lite...")
device = pydobot.Dobot(port='USB\ROOT_HUB30\5&2D8E40BD&0&0', verbose=False)
print("Connected!\n")

CAMERA_INDEX = 1
blue_calibrated = []
yellow_calibrated = []
z_pick = -15
z_hover = 120    
home_pos = [240, 0, 145, 0]


def scan_blocks():
    blue_list = []
    yellow_list = []
    red_list = []
    
    cap = cv2.VideoCapture(CAMERA_INDEX) 
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return blue_list, yellow_list
    
    for _ in range(10):
        ret, frame = cap.read()
        time.sleep(0.1)

    ret, frame = cap.read()
    if not ret:
        print("Error: Failed to grab a frame.")
        cap.release()
        return blue_list, yellow_list

    print("Taking snapshot and scanning for blocks...")
    hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower_blue = np.array([100, 150, 50])
    upper_blue = np.array([140, 255, 255])
    blue_mask = cv2.inRange(hsv_frame, lower_blue, upper_blue)
    
    blue_contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in blue_contours:
        area = cv2.contourArea(contour)
        if area > 500:  
            x, y, w, h = cv2.boundingRect(contour)
            centre_x = int(x + (w / 2))
            centre_y = int(y + (h / 2))
            blue_list.append((centre_x, centre_y))
            
    lower_yellow = np.array([20, 100, 100]) 
    upper_yellow = np.array([40, 255, 255])
    yellow_mask = cv2.inRange(hsv_frame, lower_yellow, upper_yellow)
    
    yellow_contours, _ = cv2.findContours(yellow_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in yellow_contours:
        area = cv2.contourArea(contour)
        if area > 500:  
            x, y, w, h = cv2.boundingRect(contour)
            centre_x = int(x + (w / 2))
            centre_y = int(y + (h / 2))
            
            yellow_list.append((centre_x, centre_y))
            
    lower_red1 = np.array([0, 120, 70])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([160, 120, 70])
    upper_red2 = np.array([180, 255, 255])
    mask_red1 = cv2.inRange(hsv_frame, lower_red1, upper_red1)
    mask_red2 = cv2.inRange(hsv_frame, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask_red1, mask_red2)
    
    red_contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in red_contours:
        area = cv2.contourArea(contour)
        if area > 500:  
            x, y, w, h = cv2.boundingRect(contour)
            centre_x = int(x + (w / 2))
            centre_y = int(y + (h / 2))
            
            red_list.append((centre_x, centre_y))
        
    cap.release()
    
    return blue_list, yellow_list, red_list

def calibration(list):
    
    if len(list) != 4:
        print(f"Calibration Error: Expected 4 red blocks, but found {len(list)}.")
        return None
    
    print("Calibrating camera coordinates using the red blocks...")
    
    sorted_blocks = sorted(list, key=lambda pt: (pt[1], pt[0]), reverse=True)  
    
    camera_pixels = np.float32(sorted_blocks)

    robot_mms = np.float32([
        [240, -100],   # Point 1: Robot coords for Top-Left
        [240, 100],    # Point 2: Robot coords for Top-Right
        [340, -100],   # Point 3: Robot coords for Bottom-Left
        [340, 100]     # Point 4: Robot coords for Bottom-Right
    ])

    transformation_matrix = cv2.getPerspectiveTransform(camera_pixels, robot_mms)
    
    print("Calibration finished.")
    
    return transformation_matrix

def pixel_to_robot(pixel_x, pixel_y, matrix):
    pts = np.float32([[[pixel_x, pixel_y]]])
    robot_coords = cv2.perspectiveTransform(pts, matrix)
    real_x = float(robot_coords[0][0][0])
    real_y = float(robot_coords[0][0][1])
    return real_x, real_y

def pap(list):
    z_stack = z_pick + 15
    place = list[0]
    device.move_to(home_pos[0], home_pos[1], home_pos[2], home_pos[3], wait=True)
    for block in list[1:]:
        device.move_to(block[0], block[1], z_hover, home_pos[3], wait=True)
        device.grip(False)
        time.sleep(1)
        device.move_to(block[0], block[1], z_pick, home_pos[3], wait=True)
        device.grip(True)
        time.sleep(1)
        device.move_to(block[0], block[1], z_hover, home_pos[3], wait=True)
        device.move_to(place[0], place[1], z_hover, home_pos[3], wait=True)
        device.move_to(place[0], place[1], z_stack, home_pos[3], wait=True)
        device.grip(False)
        time.sleep(1)
        device.move_to(place[0], place[1], z_hover, home_pos[3], wait=True)
        z_stack += 15
    device.move_to(home_pos[0], home_pos[1], home_pos[2], home_pos[3], wait=True)
    
def shutdown():
    msg = Message()
    msg.id = 63
    msg.ctrl = 0x03
    msg.params = bytearray([0, 0]) 
    device._send_command(msg)
    print("Bye bye.")

if __name__ == "__main__":
    blocks = scan_blocks()
    matrix = calibration(blocks[2])
    
    for block in blocks[0]:
        blue_calibrated.append(pixel_to_robot(block[0], block[1], matrix))
    for block in blocks[1]:
        yellow_calibrated.append(pixel_to_robot(block[0], block[1], matrix))
    
    print("Sorting blue blocks...")            
    pap(blue_calibrated)
    print("Sorting yellow blocks...") 
    pap(yellow_calibrated)
    
    print("Finished. Shutting down...") 
    shutdown()