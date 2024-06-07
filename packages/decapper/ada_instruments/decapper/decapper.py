import time
import serial
import crcmod
import logging
from multiprocessing import Process
from enum import Enum


class ModCommands(Enum):
    initialize = b"\x01\x06\x01\x00\x00\x01\x49\xF6"
    reinitialize = b"\x01\x06\x01\x00\x00\xA5\x48\x4D"
    set_gripper_position = b"\x01\x06\x01\x03"
    read_gripper_position = b"\x01\x03\x02\x02\x00\x01\x75\xF6"
    set_gripper_speed = b"\x01\x06\x01\x04"
    read_gripper_speed = b"\x01\x03\x01\x04\x00\x01\xC4\x37"
    set_gripper_force = b"\x01\x06\x01\x01"
    read_gripper_force = b"\x01\x03\x01\x01\x00\x01\xD4\x36"
    set_rotation_angle = b"\x01\x06\x01\x05"
    read_rotation_angle = b"\x01\x03\x01\x05\x00\x01\x95\xF7"
    set_rotation_speed = b"\x01\x06\x01\x07"
    read_rotation_speed = b"\x01\x03\x01\x07\x00\x01\x34\x37"
    set_rotation_force = b"\x01\x06\x01\x08"
    read_rotation_force = b"\x01\x03\x01\x07\x00\x01\x34\x37"
    read_initialization_state = b"\x01\x03\x02\x00\x00\x01\x85\xB2"
    read_gripper_state = b"\x01\x03\x02\x01\x00\x01\xD4\x72"
    current_gripper_position = b"\x01\x03\x02\x02\x00\x01\x24\x72"
    current_rotation_angle = b"\x01\x03\x02\x08\x00\x01\x04\x70"
    rotating_initialization_feedback = b"\x01\x03\x02\x0A\x00\x01\xA5\xB0"
    rotating_state_feedback = b"\x01\x03\x02\x08\x00\x01\xF4\x70"
    set_slave_address = b"\x01\x06\x03\x02\x00\x01\xE9\x8E"
    set_baud_rate = b"\x01\x06\x03\x03\x00\x00\x79\x8E"
    set_stop_bits = b"\x01\x06\x03\x04\x00\x00\xC8\x4F"
    set_parity = b"\x01\x06\x03\x05\x00\x00\x99\x8F"
    get_warnings = hexv = b"\x01\x03\x02\x05\x00\x01\x95\xB3"


logger = logging.getLogger(__name__)


class Decapper:
    def __init__(self):
        self.logger = logger
        self.device = serial.Serial(port="COM3", baudrate=115200, parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_TWO,
                                    bytesize=serial.EIGHTBITS)
        self.initialize()
        self.speed(10)
        self.logger.info(f"speed (dec) = {int(self.read_speed(), 16)}")

    def dec_to_hex(self, dec_val):
        if dec_val < 0 or dec_val > 1000:
            self.logger.warning("Value must be between 1-1000.")
            return
        hex_val = hex(dec_val)
        if len(hex_val) == 3:
            hex_string = b'\x00' + bytes.fromhex(hex_val[0] + hex_val[2])
            return hex_string
        elif len(hex_val) == 4:
            hex_string = b'\x00' + bytes.fromhex(hex_val[2] + hex_val[3])
            return hex_string
        else:
            hex_string = bytes.fromhex(hex_val[0] + hex_val[2] + hex_val[3] + hex_val[4])
            return hex_string

    def calculate_CRC16_modbus(self, hex_data):
        crc16_modbus = crcmod.predefined.mkPredefinedCrcFun('modbus')
        checksum = hex(crc16_modbus(hex_data))
        if len(checksum) == 5:
            crc16_string = bytes.fromhex(checksum[3] + checksum[4] + '0' + checksum[2])
        else:
            crc16_string = bytes.fromhex(checksum[4] + checksum[5] + checksum[2] + checksum[3])
        # crc16String = crc16String.encode('latin-1')
        # crc16String = crc16String.replace(b'\\\', b'\\')
        return crc16_string

    # -----------------------------------------------------------------
    def device_info(self):
        hexv = b"\x01\x06\x03\x02\x00\x01\xE9\x8E"
        self.device.write(hexv)
        s = (self.device.read(8))
        device_id = s.hex()[9] + s.hex()[10] + s.hex()[11]
        self.logger.info(f"Device ID is {device_id}")
        self.logger.info("Default is 1")

        # Baud Rate
        hexv = b"\x01\x06\x03\x03\x00\x00\x79\x8E"
        self.device.write(hexv)
        s = (self.device.read(8))
        self.logger.info("Baud Rate is")
        if s.hex()[11] == '0':
            self.logger.info("115200")
        elif s.hex()[11] == '1':
            self.logger.info("57600")
        elif s.hex()[11] == '2':
            self.logger.info("38400")
        elif s.hex()[11] == '3':
            self.logger.info("19200")
        elif s.hex()[11] == '4':
            self.logger.info("9600")
        elif s.hex()[11] == '5':
            self.logger.info("4800")
        else:
            self.logger.warning("code not recognized")

        # Stop bits
        hexv = b"\x01\x06\x03\x04\x00\x00\xC8\x4F"
        self.device.write(hexv)
        s = (self.device.read(8))
        self.logger.info("Stop Bits are")
        if s.hex()[11] == '0':
            self.logger.info("1 stop bit")
        elif s.hex()[11] == '1':
            self.logger.info("2 stop bits")

        # Checksum bits
        hexv = b"\x01\x06\x03\x05\x00\x00\x99\x8F"
        self.device.write(hexv)
        s = (self.device.read(8))
        self.logger.info("Checksum bits :")
        if s.hex()[11] == '0':
            self.logger.info("No parity")
        elif s.hex()[11] == '1':
            self.logger.info("Odd parity")
        elif s.hex()[11] == '1':
            self.logger.info("Even parity ")
        return s

    def initialize(self):
        self.send_init(b"\x01\x06\x01\x00\x00\x01\x49\xF6")

    def reinitialize(self):
        self.send_init(b"\x01\x06\x01\x00\x00\xA5\x48\x4D")

    def send_init(self, message):
        self.device.write(message)
        s = (self.device.read(8))
        self.logger.info(f"The Return Value is {s.hex()}")
        return s

    # POSITION
    def set_position(self, position):
        position = b"\x01\x06\x01\x03" + self.dec_to_hex(position)
        hex_val = position + self.calculate_CRC16_modbus(position)
        self.logger.info(f"position set is {hex_val}")
        self.device.write(hex_val)
        s = (self.device.read(8))
        self.logger.info(f"The Return Value is {s.hex()}")
        return s

    def read_position(self):
        hexv = b"\x01\x03\x02\x02\x00\x01\x24\x72"
        self.device.write(hexv)
        s = (self.device.read(7))
        position = s.hex()[6] + s.hex()[7] + s.hex()[8] + s.hex()[9]
        self.logger.info(f"Gripper Teeth Position: {int(position, 16)} %")

        return position

    # SPEED
    def speed(self, speed_val):
        speed = b"\x01\x06\x01\x04" + self.dec_to_hex(speed_val)
        # print(speed)
        hex_val = speed + self.calculate_CRC16_modbus(speed)
        self.logger.info(f"speed is: {hex_val.hex()}")
        self.device.write(hex_val)
        s = (self.device.read(8))
        self.logger.info(f"The Return Value is {s.hex()}")
        return

    def read_speed(self):
        hexv = b"\x01\x03\x01\x04\x00\x01\xC4\x37"
        self.device.write(hexv)
        s = (self.device.read(7))
        self.logger.info(f"The Read speed is {s.hex()}")
        return s

    # FORCE
    def set_closing_force(self, force_val):
        force = b"\x01\x06\x01\x01" + self.dec_to_hex(force_val)
        hex_val = force + self.calculate_CRC16_modbus(force)
        self.logger.info(f"Set Force is {hex_val}")
        self.device.write(hex_val)
        s = (self.device.read(8))
        self.logger.info(f"The Return Value is {s.hex()}")
        return s

    def force_rotation(self, force_val):
        force = b"\x01\x06\x01\x08" + self.dec_to_hex(force_val)
        hex_val = force + self.calculate_CRC16_modbus(force)
        self.logger.info(f"Set Rotation Force is: {hex_val}")
        self.device.write(hex_val)
        s = (self.device.read(8))
        self.logger.info(f"The Return Value is", s.hex())
        return s

    # ROTATION
    def ABS_rotation_angle(self, ang_val):
        angle = b"\x01\x06\x01\x05" + self.dec_to_hex(ang_val)
        hex_val = angle + self.calculate_CRC16_modbus(angle)
        self.device.write(hex_val)
        s = (self.device.read(8))
        self.logger.info(f"The Return Value is {s.hex()}")
        return s

    def rotation_status(self):
        hexv = b"\x01\x03\x02\x0B\x00\x01\xF4\x70"
        self.device.write(hexv)
        s = (self.device.read(7))
        if s.hex()[9] == '0':
            self.logger.info("The gripper is in motion.")
        elif s.hex()[9] == '1':
            self.logger.info("The gripper has reached the position")
        elif s.hex()[9] == '2':
            self.logger.info("The gripper rotation is blocked")
        else:
            self.logger.warning("Error with Rotation Status")
        return s

    def read_rotation_angle(self):
        hexv = b"\x01\x03\x02\x08\x00\x01\x04\x70"
        self.device.write(hexv)
        s = (self.device.read(7))
        angle = s.hex()[8] + s.hex()[9]
        self.logger.info(f"Rotated to {int(angle, 16)}°")
        return s

    # FEEDBACK

    def clamping_feedback(self):
        hexv = b"\x01\x03\x02\x01\x00\x01\xD4\x72"
        self.device.write(hexv)
        s = (self.device.read(7))
        self.logger.info("Clamping feedback ", s.hex())
        if s.hex()[9] == '0':
            self.logger.info("The gripper is in motion.")
        elif s.hex()[9] == '1':
            self.logger.info("The gripper stopped moving and the gripper did not detect a clamped object.")
        elif s.hex()[9] == '2':
            self.logger.info("The gripper stopped moving, and the gripper detects a clamped object.")
        elif s.hex()[9] == '3':
            self.logger.info("The gripper detected the clamped object, the object has been displaced.")
        else:
            self.logger.info("code not recognized")
        return s

    def initialization_feedback(self):
        hexv = b"\x01\x03\x02\x00\x00\x01\x85\xB2"
        self.device.write(hexv)
        s = (self.device.read(7))
        self.logger.info(f"Initialization Feedback: {s.hex()}")
        if s.hex()[9] == '0':
            self.logger.info("The gripper is NOT Initialized.")
        elif s.hex()[9] == '1':
            self.logger.info("The gripper is Initialized ")
        else:
            self.logger.info("code not recognized")
        return s

    def warnings(self):
        hexv = b"\x01\x03\x02\x05\x00\x01\x95\xB3"
        self.device.write(hexv)
        s = (self.device.read(7))
        self.logger.info(f"Warning: {s.hex()}")
        if s.hex()[9] == '0':
            self.logger.info("NULL")
        elif s.hex()[9] == '4':
            self.logger.info("Overheating")
        elif s.hex()[9] == '8':
            self.logger.info("Overload")
        elif s.hex()[9] == '1' and s.hex()[8] == '1':
            self.logger.info("Overspeed")
        else:
            self.logger.info("code not recognized")
        return s

    def run_in_parallel(*fns):
        proc = []
        for fn in fns:
            p = Process(target=fn)
            p.start()
            proc.append(p)
        for p in proc:
            p.join()

    def open_gripper(self, delay=1):
        self.set_position(1000)
        time.sleep(delay)

    def close_gripper(self, delay=1):
        self.set_position(460)
        time.sleep(delay)

    def fully_close_gripper(self, delay=1):
        self.set_position(0)
        time.sleep(delay)

    def rotate_to_uncap(self, delay=1):
        self.ABS_rotation_angle(1000)  # 540
        time.sleep(delay)

    def rotate_to_cap(self, delay=1):
        self.ABS_rotation_angle(0)
        time.sleep(delay)

    def uncap(self):
        self.close_gripper()
        self.rotate_to_uncap()

    def cap(self):
        self.rotate_to_cap()
        self.open_gripper()

    def run_gripper_demo(self):  # Runs the Gripper
        self.initialize()
        time.sleep(2)
        self.set_position(1000)
        time.sleep(2)
        self.set_position(460)
        time.sleep(2)
        self.ABS_rotation_angle(540)
        time.sleep(4)
        self.ABS_rotation_angle(0)
        time.sleep(2)
        self.set_position(1000)
