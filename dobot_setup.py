from serial.tools import list_ports

import pydobot

available_ports = list_ports.comports()
print(f'available ports: {[x.device for x in available_ports]}')
port = available_ports[2].device

#device = pydobot.Dobot(port=port, verbose=True)
device = pydobot.Dobot(port=port, verbose=False)

(x, y, z, r, j1, j2, j3, j4) = device.pose()
print(f'x:{x} y:{y} z:{z}')

# device.move_to(x + 20, y, z, r, wait=False)
# device.move_to(x, y, z, r, wait=True)  # we wait until this movement is done before continuing

device.close()