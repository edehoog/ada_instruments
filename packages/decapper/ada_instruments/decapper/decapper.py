import time
import serial
import crcmod
import logging
from multiprocessing import Process
from enum import Enum
from unittest.mock import Mock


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
    def __init__(self, emulate=False):
        self.logger = logger
        self.emulate = emulate
        if not self.emulate:
            self.device = serial.Serial(port="COM3", baudrate=115200, parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_TWO,
                                        bytesize=serial.EIGHTBITS)
        else:
            self.device = Mock()
        self.initialize()

    def dec_to_hex(self, dec_val):
        if dec_val is None:
            return b""
        if dec_val < 0 or dec_val > 1000:
            self.logger.warning("Value must be between 1-1000.")
            return
        hex_val = hex(dec_val)
        if len(hex_val) == 3:
            hex_string = b'\x00' + bytes.fromhex(hex_val[0] + hex_val[2])
            # hex_string = b'\x00'+\x0''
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

    def write_command(self, command, data=None):
        # command and data should be serialized binary
        processed_data = self.dec_to_hex(data)
        message = command.value + processed_data
        if data is None:
            crc = b""
        else:
            crc = self.calculate_CRC16_modbus(message)

        message = message + crc
        logger.info(f"sending write command {message}")
        self.device.write(message)
        time.sleep(0.1)

        # get and log response
        response = self.device.read(8)
        logger.info(f"{response} was returned for {message}")
        return response

    def read_command(self, command):
        # command and data should be serialized binary
        message = command
        logger.info(f"sending read command {message}")
        self.device.write(message)
        time.sleep(0.1)

        # get and log response
        response = self.device.read(7)
        logger.info(f"{response} was returned for {message}")
        return response

    def set_default_device_info(self):
        # slave address
        response = self.write_command(ModCommands.set_slave_address)
        device_id = response.hex()[9] + response.hex()[10] + response.hex()[11]
        self.logger.info(f"Device ID is {device_id}, Default is 1")

        # Baud Rate
        response = self.write_command(ModCommands.set_baud_rate)
        self.logger.info("Baud Rate is")
        if response.hex()[11] == '0':
            self.logger.info("115200")
        elif response.hex()[11] == '1':
            self.logger.info("57600")
        elif response.hex()[11] == '2':
            self.logger.info("38400")
        elif response.hex()[11] == '3':
            self.logger.info("19200")
        elif response.hex()[11] == '4':
            self.logger.info("9600")
        elif response.hex()[11] == '5':
            self.logger.info("4800")
        else:
            self.logger.warning("code not recognized")

        # Stop bits
        response = self.write_command(ModCommands.set_stop_bits)
        self.logger.info("Stop Bits are")
        if response.hex()[11] == '0':
            self.logger.info("1 stop bit")
        elif response.hex()[11] == '1':
            self.logger.info("2 stop bits")

        # Parity bits
        response = self.write_command(ModCommands.set_parity)
        self.logger.info("Parity bits :")
        if response.hex()[11] == '0':
            self.logger.info("No parity")
        elif response.hex()[11] == '1':
            self.logger.info("Odd parity")
        elif response.hex()[11] == '1':
            self.logger.info("Even parity ")

    def initialize(self):
        response = self.write_command(ModCommands.initialize)

    def reinitialize(self):
        response = self.write_command(ModCommands.reinitialize)

    # Gripper
    def set_gripper_position(self, position):
        response = self.write_command(ModCommands.set_gripper_position, position)
        return response

    def read_gripper_position(self):
        response = self.read_command(ModCommands.read_gripper_position)
        position = response.hex()[6] + response.hex()[7] + response.hex()[8] + response.hex()[9]
        self.logger.info(f"Gripper Teeth Position: {int(position, 16)} %")
        return position

    def set_gripper_speed(self, speed_val):
        response = self.write_command(ModCommands.set_gripper_speed, speed_val)
        return response

    def read_gripper_speed(self):
        response = self.read_command(ModCommands.read_gripper_speed)
        self.logger.info(f"Gripper speed is {response.hex()}")
        return response

    def set_gripper_force(self, force_val):
        response = self.write_command(ModCommands.set_gripper_force, force_val)
        return response

    def read_gripper_force(self):
        response = self.read_command(ModCommands.read_gripper_force)
        self.logger.info(f"Gripper force is {response.hex()}")
        return response

    # ROTATION

    def set_rotation_position(self, position):
        response = self.write_command(ModCommands.set_rotation_angle, position)
        return response

    def read_rotation_position(self):
        response = self.read_command(ModCommands.read_rotation_angle)
        angle = response.hex()[8] + response.hex()[9]
        self.logger.info(f"Rotated to {int(angle, 16)}°")
        return angle

    def set_rotation_speed(self, speed_val):
        response = self.write_command(ModCommands.set_rotation_speed, speed_val)
        return response

    def read_rotation_speed(self):
        response = self.read_command(ModCommands.read_rotation_speed)
        self.logger.info(f"Rotation speed is {response.hex()}")
        return response

    def set_rotation_force(self, force_val):
        response = self.write_command(ModCommands.set_rotation_force, force_val)
        return response

    def read_rotation_force(self):
        response = self.read_command(ModCommands.read_rotation_force)
        self.logger.info(f"Gripper force is {response.hex()}")
        return response

    def rotation_status(self):
        response = self.read_command(ModCommands.rotating_state_feedback)
        if response.hex()[9] == '0':
            self.logger.info("The gripper is in motion.")
        elif response.hex()[9] == '1':
            self.logger.info("The gripper has reached the position")
        elif response.hex()[9] == '2':
            self.logger.info("The gripper rotation is blocked")
        else:
            self.logger.warning("Error with Rotation Status")
        return response

    # FEEDBACK

    def clamping_feedback(self):
        response = self.read_command(ModCommands.read_gripper_state)

        self.logger.info("Clamping feedback ", response.hex())
        if response.hex()[9] == '0':
            self.logger.info("The gripper is in motion.")
        elif response.hex()[9] == '1':
            self.logger.info("The gripper stopped moving and the gripper did not detect a clamped object.")
        elif response.hex()[9] == '2':
            self.logger.info("The gripper stopped moving, and the gripper detects a clamped object.")
        elif response.hex()[9] == '3':
            self.logger.info("The gripper detected the clamped object, the object has been displaced.")
        else:
            self.logger.info("code not recognized")
        return response

    def initialization_feedback(self):
        response = self.read_command(ModCommands.read_initialization_state)

        self.logger.info(f"Initialization Feedback: {response.hex()}")
        if response.hex()[9] == '0':
            self.logger.info("The gripper is NOT Initialized.")
        elif response.hex()[9] == '1':
            self.logger.info("The gripper is Initialized ")
        else:
            self.logger.info("code not recognized")
        return response

    def warnings(self):
        response = self.read_command(ModCommands.get_warnings)
        self.logger.info(f"Warning: {response.hex()}")
        if response.hex()[9] == '0':
            self.logger.info("NULL")
        elif response.hex()[9] == '4':
            self.logger.info("Overheating")
        elif response.hex()[9] == '8':
            self.logger.info("Overload")
        elif response.hex()[9] == '1' and s.hex()[8] == '1':
            self.logger.info("Overspeed")
        else:
            self.logger.info("code not recognized")
        return response

    def run_in_parallel(*fns):
        proc = []
        for fn in fns:
            p = Process(target=fn)
            p.start()
            proc.append(p)
        for p in proc:
            p.join()

    def open_gripper(self, delay=1):
        self.set_gripper_position(1000)
        time.sleep(delay)

    def close_gripper(self, delay=1):
        self.set_gripper_position(460)
        time.sleep(delay)

    def fully_close_gripper(self, delay=1):
        self.set_gripper_position(0)
        time.sleep(delay)

    def rotate_to_uncap(self, delay=1):
        self.set_rotation_speed(10)
        self.set_rotation_position(720)  # 540
        time.sleep(delay)

    def rotate_to_cap(self, delay=1):
        self.set_rotation_speed(10)
        self.set_rotation_position(0)
        time.sleep(delay)

    def rotate_to_tighten(self, delay=1):
        self.set_rotation_speed(10)
        self.set_rotation_position(-45)
        time.sleep(delay)

    def uncap(self):
        self.close_gripper()
        self.rotate_to_uncap()

    def cap(self):
        self.rotate_to_cap()
        self.open_gripper()


if __name__ == '__main__':
    logging.basicConfig()
    logger.setLevel("INFO")
    decapper = Decapper(emulate=True)
    decapper.set_gripper_position(500)