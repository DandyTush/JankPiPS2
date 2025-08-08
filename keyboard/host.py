#!/usr/bin/python
import struct
import time
import sys
import serial

# Replace arduino_path below with whatever is connected to your machine
# I recommend using /dev/serial/by-id/ rather than say /dev/ttyACM0 because 
# by-id will be persistent across restarts.
arduino_path = '/dev/serial/by-id/usb-1a86_USB2.0-Serial-if00-port0'
arduino = serial.Serial(arduino_path, 115200, timeout=0, rtscts=True, dsrdtr=True)

# Replace infile_path with the path of your keyboard. There is probably a way to
# aggregate all keyboard events, but I never bothered because this worked fine for me.
infile_path = "/dev/input/by-id/usb-04d9_USB_Keyboard-event-kbd"

"""
FORMAT represents the format used by linux kernel input event struct
See https://github.com/torvalds/linux/blob/v5.5-rc5/include/uapi/linux/input.h#L28
Stands for: long int, long int, unsigned short, unsigned short, unsigned int
"""
FORMAT = 'llHHI'
EVENT_SIZE = struct.calcsize(FORMAT)

DEBUG=False

# Map https://www.win.tue.nl/~aeb/linux/kbd/scancodes-1.html
# To https://www.vetra.com/scancodes.html
first_ps2_codes = [
    0x00, # Error
    0x76, # Escape
    0x16, 0x1E, 0x26, 0x25, 0x2E, 0x36, 0x3D, 0x3E, 0x46, 0x45, #1-0
    0x4E, # -
    0x55, # =
    0x66, # Backspace
    0x0D, # Tab
    0x15, 0x1D, 0x24, 0x2D, 0x2C, 0x35, 0x3C, 0x43, 0x44, 0x4D, 0x54, 0x5B, #qwertyuiop[]
    0x5A, # Enter
    0x14, # L Control
    0x1C, 0x1B, 0x23, 0x2B, 0x34, 0x33, 0x3B, 0x42, 0x4B, 0x4C, 0x52, # asdfghjkl;'
    0x0E, # ~
    0x12, # L Shift
    0x5D, # \|
    0x1A, 0x22, 0x21, 0x2A, 0x32, 0x31, 0x3A, 0x41, 0x49, 0x4A, 0x59, # zxcvbnm,./ R Shift
    0x7C, # Numpad *
    0x11, 0x29, # L Alt Spacebar
    0x58, # Caps lock
    0x05, 0x06, 0x04, 0x0C, 0x03, 0x0B, 0x83, 0x0A, 0x01, 0x09, #F1-F10
    0x77, # Num lock
    0x7E, # scroll lock
    0x6C, 0x75, 0x7D, # Num7-Num9
    0x7B, # Num -
    0x6B, 0x73, 0x74, # Num4-Num6
    0x79, # Num+
    0x69, 0x72, 0x7A, # Num1-Num3
    0x70, 0x71 # Num 0, Num .
]

more_ps2_codes = {
    0x57: 0x78, # F11
    0x58: 0x07, # F12
    0x6E: 0x70, # Insert
    0x66: 0x6C, # Home
    0x68: 0x7D, # Pg Up
    0x6F: 0x71, # Del
    0x6B: 0x69, # End
    0x6D: 0x7A, # Pg Dwn
    0x62: 0x4A, # Num /
    0x60: 0x5A, # Num Enter
    0x67: 0x75, # Up
    0x6C: 0x72, # Down
    0x69: 0x6B, # Left
    0x6A: 0x74, # Right
    0x63: 0x7C, # PrintScr
    0x77: 0x7E, # Ps/Brk
}

special_control_keys = {
    0x7D: 0x1F, # Left win
    0x7E: 0x27, # Right win
    0x64: 0x11, # Right alt
    0x61: 0x14, # Right control
    0x74: 0x24, # Right menu?
}

special_ps2_codes = set([
    0x7C, #Print Screen
    0x4A, #Keypad /
    0x5A, #Keypad Enter
    0x2F, #App
    0x37, #Keyboard Power
    0x7E, #PsBreak
    0x70, #Insert (Note
    0x6C, #Home (Note
    0x7D, #Page Up
    0x71, #Delete (Note
    0x69, # End (Note
    0x7A, #Page Down
    0x74, #Right Arrow
    0x6B, #Left Arrow
    0x72, #Down Arrow
    0x75, #Up Arrow
])



while True:
    try:
        #open file in binary mode
        in_file = open(infile_path, "rb")

        event = in_file.read(EVENT_SIZE)
        while event:
            (tv_sec, tv_usec, type, code, value) = struct.unpack(FORMAT, event)

            if type == 1 and ( value == 1 or value == 0 or value == 2):
                if value == 1 or value == 2:
                        updown='D'
                elif value == 0:
                        updown='U'
                else:
                    assert False
                if DEBUG:
                    print("Event type %u, code %u, value %u at %d.%d" % \
                        (type, code, value, tv_sec, tv_usec))
                    print(f"Incoming hex {hex(code)}")
                ps2_code = 0x00
                special = 'N'
                if code < len(first_ps2_codes):
                    ps2_code = first_ps2_codes[code]
                elif code in more_ps2_codes.keys():
                    ps2_code = more_ps2_codes[code]
                elif code in special_control_keys.keys():
                    ps2_code = special_control_keys[code]
                    special = 'S'
                if ps2_code in special_ps2_codes:
                    special = 'S'
                command_to_send = f"K {updown} {special} {hex(ps2_code)}\n"
                if DEBUG:
                    print("Sending: "+command_to_send)
                arduino.write(command_to_send.encode('ascii'))
                arduino.flush()
                lines = arduino.readlines()
                if DEBUG:
                    print(lines)
                
                #print(lines)
                #while True:
                #    line = arduino.readline().decode('ascii').strip()
                #    print("Received "+line)
                #    if len(line) == 0:
                #        break


            else:
                # Events with code, type and value == 0 are "separator" events
                pass
                #print("===========================================")

            event = in_file.read(EVENT_SIZE)


    except Exception as e:
        print(e)
        time.sleep(5)
        pass

in_file.close()
