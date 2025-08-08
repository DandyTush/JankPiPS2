#!/usr/bin/python
import struct
import time
import sys

import serial

# Replace arduino_path below with whatever is connected to your machine
# I recommend using /dev/serial/by-id/ rather than say /dev/ttyACM0 because by-id will be persistent across restarts.
arduino_path = '/dev/serial/by-id/usb-SparkFun_SparkFun_Pro_Micro-if00'
arduino = serial.Serial(arduino_path, 115200, timeout=0, rtscts=True, dsrdtr=True)

FORMAT = 'cbb'
EVENT_SIZE = struct.calcsize(FORMAT)

DEBUG=False

while True:
    try:
        #open file in binary mode
        in_file = open('/dev/input/mice', "rb")

        event = in_file.read(EVENT_SIZE)

        while event:
            (button_byte, x_delta, y_delta) = struct.unpack(FORMAT, event)
            left = 'L' if ord(button_byte) & 0x1 else 'l'
            right = 'R' if ord(button_byte) & 0x2 else 'r'

            command_to_send = f"M {left} {right} {x_delta} {y_delta}\n"
            if DEBUG:
                print("Sending: "+command_to_send)
            arduino.write(command_to_send.encode('ascii'))
            arduino.flush()
            lines = arduino.readlines()
            if DEBUG:
                print(lines)

            event = in_file.read(EVENT_SIZE)

    except Exception as e:
        print(e)
        time.sleep(5)
        pass

in_file.close()
