from serial.tools import list_ports
import keyboard
import time
import pydobot 




available_ports = list_ports.comports()
print(f'available ports: {[x.device for x in available_ports]}')
port = available_ports[2].device
#device = pydobot.Dobot(port='COM9', verbose=True)
device = pydobot.Dobot(port=port)

##Set Dobot to home position
x = 240.00
y = 0.00
z = 145.00
r = 0.00
device.move_to(x, y, z , r, wait=True)
device.grip(False)

(x, y, z, r, j1, j2, j3, j4) = device.pose()
print(f'x:{x} y:{y} z:{z} j1:{j1} j2:{j2} j3:{j3} j4:{j4}')


# device.move_to(x, y, z, r, wait=True)  # we wait until this movement is done before continuing

while keyboard.is_pressed('q') == False:  # run until 'q' is pressed
    if keyboard.is_pressed('w'):  # if key 'q' is pressed 
        print('You Pressed A Key!')
        device.move_to(270, 0, -20, r, wait=True)
        (x, y, z, r, j1, j2, j3, j4) = device.pose()
        print(f'x:{x} y:{y} z:{z}')  
        device.grip(True)
        time.sleep(0.1)
        device.move_to(250, 0, 145, r, wait=True)

    time.sleep(0.1)  # wait a bit to avoid high CPU usage     

device.close()

