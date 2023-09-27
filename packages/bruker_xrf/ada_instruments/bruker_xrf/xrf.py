from ctypes import *
from tempfile import TemporaryDirectory
import os
from io import BytesIO
from PIL import Image, ImageStat
import numpy as np
import logging
import time
import json
import math
from ada_instruments.bruker_xrf.arduino_controller import ArduinoController

logger = logging.getLogger(__name__)

DIR = os.path.dirname(os.path.abspath(__file__))


# C STRUCTURES
class TRTSpectrumHeaderRec(Structure):
    _fields_ = [
        ("IdentifierLength", c_int8),
        ("Identifier", c_char * 25),
        ("Version", c_int32),
        ("Size", c_int32),
        ("DateTime", c_double),
        ("ChannelCount", c_int32),
        ("ChannelOffset", c_int32),
        ("CalibrationAbs", c_double),
        ("CalibrationLin", c_double),
        ("SigmaAbs", c_double),
        ("SigmaLin", c_double),
        ("RealTime", c_int32),
        ("LifeTime", c_int32),
    ]


# struct TRTSpectrumHeaderRec {
# 	unsigned __int8 IdentifierLength;
# 	char Identifier[25];			// 'Rontec XRay spectrum'
# 	__int32 Version;				// Version information
# 	__int32 Size;					// Size in byte
# 	double DateTime;				// Delphi 5.0 version of date and time
# 	__int32 ChannelCount;			//
# 	__int32 ChannelOffset;			// First channel index
# 	double CalibrationAbs;			// Energy of first channel
# 	double CalibrationLin;          // keV per channel
# 	double SigmaAbs;				// Sigma^2 energy calibration
# 	double SigmaLin;
# 	// additional data compared to normal Roentec header
# 	__int32 RealTime;					// real measure time in ms
# 	__int32 LifeTime;					// life time in ms
# };


class TSegment(Structure):
    _fields_ = [
        ("Y", c_uint32),
        ("XStart", c_uint32),
        ("XCount", c_int32),
    ]


# #pragma pack(push, 1)
# struct TSegment {
# 	unsigned __int32 Y;
# 	unsigned __int32 XStart;
# 	__int32 XCount;
# };
# #pragma pack(pop)


class TOpenClientOptions(Structure):
    _fields_ = [
        ("Version", c_int),
        ("GUIMode", c_int),
        ("StartNew", c_bool),
        ("IdentifierLength", c_uint8),
        ("TCPHost", c_char * 64),
        ("TCPPort", c_uint16),
    ]


# struct TOpenClientOptions {
# 	int Version;
# 	int GUIMode;
# 	bool StartNew;
# 	unsigned __int8 IdentifierLength;
# 	char TCPHost[64];				// ab Version 2
# 	unsigned __int16 TCPPort;       // ab Version 2
# };

_ERRORS = {
    -201: 'STATE_WAS_RUNNING_BEFORE',
    -110: 'ERROR_IFC_BUSY',
    -109: 'ERROR_IN_EXECUTION',
    -108: 'ERROR_NO_SERVER_CONNECTION',
    -107: 'ERROR_SETTINGS_NOT_FOUND',
    -106: 'ERROR_INVALID_RESULT_DATA',
    -105: 'ERROR_CAN_NOT_START_PROCESS',
    -104: 'ERROR_NO_ANSWER',
    -103: 'ERROR_NO_CONNECTION',
    -102: 'ERROR_FILE_NOT_EXIST',
    -101: 'ERROR_WRONG_PARAMETER',
    -53: 'IFS_ERROR_FUNTION_EXCEPTED',
    -52: 'IFS_ERROR_FUNCTION_NOT_IMPLEMENTED',
    -51: 'IFS_ERROR_PARAMETER_MISSED',
    -31: 'CONN_ERROR_ACTION_ABORTED',
    -30: 'CONN_ERROR_SERVER',
    -29: 'CONN_ERROR_NO_CONNECTION_TO_SERVER',
    -28: 'CONN_ERROR_INVALID_LOGIN',
    -27: 'CONN_ERROR_NO_INTERFACE',
    -26: 'CONN_ERROR_RESULT_MISSED',
    -25: 'CONN_ERROR_SERVER_NOT_RESPONDING',
    -24: 'CONN_ERROR_ANSWER_TIMEOUT',
    -23: 'CONN_ERROR_PARAMETER_MISSED',
    -22: 'CONN_ERROR_INTERFACE_NOT_CONNECTED',
    -21: 'CONN_ERROR_UNKNOWN',
    -13: 'IFC_ERROR_SEQUENCE',
    -12: 'IFC_ERROR_HARDWARE_LOCKED',
    -11: 'IFC_ERROR_STAGE_NOT_INITIALIZED',
    -10: 'IFC_ERROR_WRONG_LICENCE',
    -9: 'IFC_ERROR_WRONG_VALUE_TYPE',
    -8: 'IFC_ERROR_UNKNOWN_VALUE_NAME',
    -7: 'IFC_ERROR_TIMEOUT',
    -6: 'IFC_ERROR_USER_TERMINATED',
    -5: 'IFC_ERROR_TOO_MANY_PARAMETERS',
    -4: 'IFC_ERROR_PARAMETER_MISSED',
    -3: 'IFC_ERROR_SPECTRUM_BUFFER_EMPTY',
    -2: 'IFC_ERROR_WRONG_PARAMETER',
    -1: 'IFC_ERROR_IN_EXECUTION',
    1: 'IFC_WARNING_WRONG_ELEMENT'
}


# CAMERA_SETTINGS can be found in the Bruker M4 settings


class XRFSpectra:

    def __init__(self, x, y, z, quant, data):
        self.x = x
        self.y = y
        self.z = z
        self.data = data
        self.quantification = quant

    def to_file(self, path, filename=None):
        if filename is None:
            filename = 'spectra'
        with open(os.path.join(path, f'{filename}.spx'), 'wb') as fp:
            fp.write(self.data)
        with open(os.path.join(path, f'{filename}.json'), 'w') as fp:
            json.dump(self.quantification, fp, indent=2)


class XRFImage:

    def __init__(self, x, y, z, image_type, data):
        self.x = x
        self.y = y
        self.z = z
        self.image_type = image_type
        self.data = data

    def to_file(self, path, filename=None):
        if filename is None:
            filename = f"image_{self.image_type}"
        with open(os.path.join(path, f'{filename}.bmp'), 'wb') as fp:
            fp.write(self.data)

    def show(self):
        Image.open(BytesIO(self.data)).show()


class XRFPoint:
    def __init__(self, spectra, images):
        self.spectra: XRFSpectra = spectra
        self.image_10X: XRFImage = None
        self.image_100X: XRFImage = None

        for image in images:
            setattr(self, f"image_{image.image_type}", image)


class XRF:
    # CAMERA_OVERVIEW = 2
    # CAMERA_10X = 1
    # CAMERA_100X = 0
    # note that the XRD will randomly change enumeration mid run
    CAMERA_OVERVIEW = 0
    CAMERA_10X = 2
    CAMERA_100X = 1
    _CAMERA = {
        'OVERVIEW': CAMERA_OVERVIEW,
        '10X': CAMERA_10X,
        '100X': CAMERA_100X,
    }
    IMAGE_TYPE = {v: k for k, v in _CAMERA.items()}

    SPEED_DEFAULTS = dict

    # mean greyscale pixel value of the overview camera with door open
    DOOR_THRESHOLD = 35

    # the "eject" position for robot loading
    EJECT_X = 145
    EJECT_Y = 160
    EJECT_Z = 10  # 4

    # the "load" position for taking images and measurements
    LOAD_X = 99.580
    LOAD_Y = 44.098
    LOAD_Z = 106.000  # z can change on autofocus
    LOAD_VECTOR = np.array([LOAD_X, LOAD_Y, LOAD_Z])

    # the calibration location to check the x ray tube is on, and to double check the camera order.
    # this will place the cameras over a piece of copper tape. -- currently this tape is not in place
    CALIB_X = 99.58
    CALIB_Y = 128.75
    CALIB_Z = 124.42

    # bounds for autofocus
    Z_BOUNDS = (LOAD_Z, 111.000)

    # voltage and current values for the xray tube voltage in volts, current in uA
    STANDBY_VOLTAGE = 20000
    NORMAL_VOLTAGE = 50000
    VOLTAGE_RANGE = 1000
    STANDBY_CURRENT = 50
    NORMAL_CURRENT = 600
    CURRENT_RANGE = 5
    XRAY_OFF = 0
    XRAY_STANDBY = 1
    XRAY_NORMAL = 2
    XRAY_UNKNOWN = -1

    def __init__(self, sleep_func=time.sleep):

        self.dll = WinDLL(os.path.join(DIR, 'M4_API', 'Bruker.API.M464.dll'))
        self.CID = c_uint32()
        self.OpenClient("Local server", "xrf", "xrf", False, True)
        self.arduino = ArduinoController(com_port="COM5")
        self.logger = logger.getChild(self.__class__.__name__)
        logger.info("XRF Object created")
        self.zzz = sleep_func

        # ------------ Properties ------------ #

    def classify_camera_from_stat(self, average_intensity):

        # This is set with the chamber brightness at ~30%
        if average_intensity < 93.5:
            return "overview"
        elif average_intensity < 159:
            return "100x"
        else:
            return "10x"

    def configure_camera_order(self):
        self.move_to_calibration(close_door=True)
        # Configure camera order
        cam_order = {}
        for camera, cam_num in self._CAMERA.items():
            means = []
            for i in range(10):
                raw_image = self.get_camera_image(camera.lower(), autofocus=False)
                image = Image.open(BytesIO(raw_image.data))
                stat = ImageStat.Stat(image)
                means.append(stat.mean)
            cam_order[self.classify_camera_from_stat(np.average(np.mean(means, axis=0))).upper()] = cam_num
            logger.info(
                f"{camera.lower()}: Average intensity {np.average(np.mean(means, axis=0))}, from {len(means)} images.")
        logger.info(f"Old order:{self._CAMERA}")
        XRF._CAMERA = cam_order
        logger.info(f"New order:{self._CAMERA}")

    def xray_is_on(self):
        # Check whether Xray tube is working.
        calib_spectra = self.measure(elements=['Cu'], time_secs=5)
        if calib_spectra.quantification['Cu'] > 0:
            logger.info(f"XRF: Copper detected on calibration area: {calib_spectra.quantification['Cu']}")
            return True
        else:
            logger.info(f"XRF: No copper detected on calibration area, check Xray status and calibration location.")
            return False

    def self_check(self):
        self.move_to_calibration()
        all_is_good = self.xray_is_on()
        if not all_is_good:
            raise ValueError("Critical Failure in X-ray. Instrument needs to be power cycled")

    def shutter_open(self):
        _, _, _, shutter = self.XRayTubeGetState(1)
        logger.info(f"XRF: shutter status {shutter}")
        return shutter

    def tube_voltage(self):
        voltage, _, _, _ = self.XRayTubeGetState(1)
        logger.info(f"XRF: tube voltage {voltage}")
        return voltage

    def tube_current(self):
        _, current, _, _ = self.XRayTubeGetState(1)
        logger.info(f"XRF: tube current {current}")
        return current

    def tube_filter(self):
        voltage, _, xfilter, _ = self.XRayTubeGetState(1)
        logger.info(f"XRF: tube filter {xfilter}")
        return xfilter

    def get_calibration_position(self):
        return {"x": self.CALIB_X - self.LOAD_X, "y": self.CALIB_Y - self.LOAD_Y}

    # this version should work, but returns strange results intermittently
    # def door_open(self, blocking=False, attempts=30, close_flag=False):
    #     error_status, door_status = self.SendRCLCommandManual(1, "$R?", pAnswer="       ", AnswerBufSize=7)
    #     door_status = int(str(door_status).split(" ")[1].split("\\")[0])
    #     if door_status == 10:
    #         logger.info("door state is open")
    #         return True
    #     elif door_status == 5:
    #         logger.info("door state is closed")
    #         return False
    #     elif blocking and attempts > 0:
    #         time.sleep(1)
    #         return self.door_open(blocking=blocking, attempts=attempts - 1, close_flag=close_flag)
    #     else:
    #         self.logger.warning(f"door state undetermined returning {close_flag}")
    #         return close_flag  # determines what is returned if door status is ambiguous

    def door_open(self, blocking=False, attempts=30, close_flag=False):
        # logger.info(f"Door is open: {self.arduino.is_xrf_door_open()}")
        return self.arduino.is_xrf_door_open()

    def door_open_by_image(self):
        # take an overview camera image
        image = self.get_camera_image("overview", autofocus=False)
        im = Image.open(BytesIO(image.data)).convert('L')
        arr = np.asarray(im)
        # compare the average grayscale pixel value
        mean_greyscale_pixel = arr.mean()
        if mean_greyscale_pixel < self.DOOR_THRESHOLD:
            return True  # dark image indicates door open as camera is blocked
        else:
            return False

    def door_closed(self, blocking=False):
        door_status = self.door_open(blocking=blocking, close_flag=True)
        if door_status or door_status is None:
            return False
        else:
            return True

    def x(self):
        x, _, _, _, _ = self.GetStagePositionAndState()
        return x

    def y(self):
        _, y, _, _, _ = self.GetStagePositionAndState()
        return y

    def z(self):
        _, _, z, _, _ = self.GetStagePositionAndState()
        return z

        # ------------ high level XRay Tube Functions ------------ #

    def get_XRAY_mode(self, wait=False):
        voltage = self.tube_voltage()
        current = self.tube_current()

        if voltage == 0 and current == 0:
            return self.XRAY_OFF
        elif self.STANDBY_VOLTAGE - self.VOLTAGE_RANGE < voltage < self.STANDBY_VOLTAGE + self.VOLTAGE_RANGE \
                and self.STANDBY_CURRENT - self.CURRENT_RANGE < current < self.STANDBY_CURRENT + self.CURRENT_RANGE:
            return self.XRAY_STANDBY
        elif self.NORMAL_VOLTAGE - self.VOLTAGE_RANGE < voltage < self.NORMAL_VOLTAGE + self.VOLTAGE_RANGE \
                and self.NORMAL_CURRENT - self.CURRENT_RANGE < current < self.NORMAL_CURRENT + self.CURRENT_RANGE:
            return self.XRAY_NORMAL
        else:
            if not wait:
                return self.XRAY_UNKNOWN
            else:
                time.sleep(2)
                return self.get_XRAY_mode(wait=wait)

    def set_XRAY_mode(self, mode, wait=True):
        voltage = self.tube_voltage()
        current = self.tube_current()
        xfilter = self.tube_filter()

        if mode == self.XRAY_OFF:
            new_voltage = 0
            new_current = 0
        elif mode == self.XRAY_STANDBY:
            new_voltage = self.STANDBY_VOLTAGE
            new_current = self.STANDBY_CURRENT
        elif mode == self.XRAY_NORMAL:
            new_voltage = self.NORMAL_VOLTAGE
            new_current = self.NORMAL_CURRENT
        else:
            raise Exception(f'{mode} is not a valid mode for the xray tube')
        self.logger.info(f'XRF: setting Xray tube 1 to {new_voltage / 1000:.3f} kV, {new_current} uA')
        self.XRayTubeSetConfiguration(1, new_voltage, new_current, xfilter)

        if wait:
            reached_mode = False
            while not reached_mode:
                current_mode = self.get_XRAY_mode(wait=True)
                if current_mode == mode:
                    reached_mode = True
                else:
                    time.sleep(2)

        # ------------ High Level Python Functions ------------ #

    def get_camera_image(self, camera, high_quality=True, autofocus=True, show=False, bmp_path=None) -> XRFImage:
        """
        auto focuses the XRF cameras and takes an image returning the raw BMP file
        :param camera: which camera to capture image from, one of: ['overview', '10x', 100x']
        :param high_quality: boolean for high quality or not
        :param bmp_path: path to save a bmp out
        :return: XRFImage
        """
        # get the camera number
        if isinstance(camera, str):
            camera = self._CAMERA[camera.upper()]
        image_type = self.IMAGE_TYPE[camera]
        # get the configuration
        width, height, pixel_format = self.GetCameraProps(camera)
        buffer_size = width * height * pixel_format
        # auto focus camera
        if autofocus and (camera is not self.CAMERA_OVERVIEW):
            self.Autofocus()
        # capture the image
        _bytes = self.GetCameraImage(width, high_quality, camera, buffer_size)
        # optionally save to file
        if bmp_path is not None:
            with open(bmp_path, 'wb') as fp:
                fp.write(_bytes)
        # optionally view
        if show:
            Image.open(BytesIO(_bytes)).show()

        x, y, z, _, _ = self.GetStagePositionAndState()
        return XRFImage(x=x, y=y, z=z, image_type=image_type, data=_bytes)

    def move_to_calibration(self, close_door=True):
        if close_door:
            self._close_door()

        self.MoveStageToXY(X=self.CALIB_X, Y=self.CALIB_Y, Wait=True)
        self.MoveStageToZ(Z=self.CALIB_Z, Wait=True)

        if close_door:
            self.close_door()

    def move_to_eject(self, open_door=True):
        """ moves the stage to the front left corner for robot pickup/dropoff """
        # open door and move stage in parallel
        if open_door:
            self._open_door()

        # move to position
        self.MoveStageToZ(Z=self.EJECT_Z, Wait=True)
        self.MoveStageToXY(X=self.EJECT_X, Y=self.EJECT_Y, Wait=True)

        # ensure door is open
        if open_door:
            self.open_door()

    def move_to_load(self, close_door=True):
        """ moves the stage so the center of the slide is under the detector """
        # close door and move stage in parallel
        if close_door:
            self._close_door()

        # move to position
        self.MoveStageToXY(X=self.LOAD_X, Y=self.LOAD_Y, Wait=True)
        self.MoveStageToZ(Z=self.LOAD_Z, Wait=True)

        # ensure door is closed
        if close_door:
            self.close_door()

    def is_spectra_empty(self):
        # do something with measure() and check if spectra is nonzero

        print(self.measure_point(50, 50).spectra.data)
        return True
        # return False

    def _open_door(self):
        """ sends the open door command with no checks"""
        self.logger.info("XRF: Opening door...")
        self.SendRCLCommandOnly(1, "$R+")

    def open_door(self, wait=True):
        if self.shutter_open():
            self.logger.warning(f"XRF: can't open door while shutter is open - waiting 5 seconds")
            time.sleep(5)

        if self.door_open():
            self.logger.info(f"XRF: door detected as open - opening anyway")

        for i in range(5):
            self._open_door()
            self.logger.info("XRF: Wait for door to open...")
            time.sleep(5)  # wait for door to open
            if self.door_open(blocking=True):
                self.logger.info(f"XRF: door detected as open")
                return
            else:
                self.logger.warning(f"XRF: door failed to open, retrying...")
        # raise ValueError(f"failed to open door")
        self.logger.error("failed to open door - proceeding anyway")

    def _close_door(self):
        """ sends the close door command with no checks """
        self.logger.info("XRF: Closing door...")
        self.SendRCLCommandOnly(1, "$R-")

    def close_door(self):
        if self.door_closed():
            self.logger.info(f"XRF: door detected as closed - closing anyway")

        for i in range(5):
            self._close_door()
            self.logger.info("XRF: Wait for door to close...")
            time.sleep(5)  # wait for door to close
            if self.door_closed(blocking=True):
                self.logger.info(f"XRF: door detected as closed")
                return
            else:
                self.logger.warning(f"XRF: door failed to close, retrying...")
        # raise ValueError(f"failed to close door")
        self.logger.error("failed to close door - proceeding anyway")

    def measure_line(self, p1, p2, num_points, elements=None, time_secs=30):
        """ measure `num_points` times along line given by `p1` and `p2` relative to load position """
        # setup
        self.move_to_load()
        self.Autofocus()  # this will change z position

        # get the equation of the line
        x = [p1[0], p2[0]]
        y = [p1[1], p2[1]]
        if x[0] == x[1]:
            # vertical line in x
            x_coords = [round(p, 4) for p in np.linspace(x[0], x[1], num_points)]
            y_coords = [round(p, 4) for p in np.linspace(y[0], y[1], num_points)]
        else:
            # anything else
            coef = np.polyfit(x, y, 1)
            line = np.poly1d(coef)

            # get the x and y coordinates of the points along the line rounded decimals
            x_coords = [round(p, 4) for p in np.linspace(x[0], x[1], num_points)]
            y_coords = [round(line(p), 4) for p in x_coords]

        # data
        points = []
        # measure the spectra at each point
        for _x, _y in zip(x_coords, y_coords):
            point = self.measure_point(_x, _y, elements, stop_measure=False, autofocus=False, time_secs=time_secs)
            points.append(point)

        # to avoid toggling shutter for multiple measurements keep measurement on
        self.StopSpectrumMeasurement(1)

        return points

    def measure_point(self, x, y, elements=None, stop_measure=True, autofocus=True, time_secs=30):
        """ measure point relative to the load position (center of slide) """
        # this will change z position
        if autofocus:
            self.Autofocus()

        # offset the point from the load position
        point = np.array([x, y, 0]) + self.LOAD_VECTOR

        # move to position
        self.MoveStageToXY(X=point[0], Y=point[1])

        # image
        im10x = self.get_camera_image(self.CAMERA_10X, autofocus=False)
        im100x = self.get_camera_image(self.CAMERA_100X, autofocus=False)

        # measure
        spec = self.measure(stop_measure=stop_measure, elements=elements, time_secs=time_secs)

        return XRFPoint(spectra=spec, images=[im10x, im100x])

    @staticmethod
    def elements_to_parameter_string(parameter_string, element_list):
        for element in element_list:
            parameter_string += f'Element={element}\r\n'
        return parameter_string

    @staticmethod
    def results_to_quant(results):
        results = results.decode('ascii').split('\r')
        quant = {}
        for result in results[:-1]:
            subresults = result.split(',')
            element_name = subresults[0][-2:]
            element_quant = float(subresults[2])
            quant[element_name] = element_quant
        return quant

    def measure(self, stop_measure=True, elements=None, time_secs=30):
        """ takes a measurement at the current location return binary .spx data """
        # enable both detectors
        self.SetActiveDetectors(1, 1)
        # self.SetActiveDetectors(2, 0)

        # make sure Xray is on and at proper voltage and current
        if self.get_XRAY_mode() != self.XRAY_NORMAL:
            self.set_XRAY_mode(self.XRAY_NORMAL, True)
        # measure
        self.StartSpectrumMeasurement(1, time_secs * 1000)
        self.zzz(time_secs * 1.2)
        # avoid toggling the shutter
        if stop_measure:
            self.StopSpectrumMeasurement(1)

        # load to buffer
        self.ReadSpectrum(1)

        # quantify
        if elements is not None:
            parameter_string = self.elements_to_parameter_string('ResultType=quantification\r\n', elements)
            results = self.QuantifySpectrum(1, 'Spectrum elements_Rh_80_sc', parameter_string)
            quant = self.results_to_quant(results)
        else:
            quant = {}

        # save out to file and load to bytes to return
        with TemporaryDirectory() as dir:
            temp_file = os.path.join(dir, "temp.spx")
            self.SaveSpectrum(1, temp_file)
            # load to bytes
            with open(temp_file, 'rb') as fp:
                b = fp.read()
        x, y, z, _, _ = self.GetStagePositionAndState()
        return XRFSpectra(x=x, y=y, z=z, quant=quant, data=b)

    @staticmethod
    def save_spectra(spectra, position, file_path, file_name):
        spectra.to_file(path=file_path, filename=f"{file_name}-xrf_spectra-pos_{position}")

    @staticmethod
    def save_image(image, position, file_path, file_name):
        image.to_file(path=file_path, filename=f"{file_name}-xrf_{image.image_type}-pos_{position}")

    def save_point(self, point, position, file_path, file_name):
        self.save_spectra(point.spectra, position, file_path, file_name)
        self.save_image(point.image_10X, position, file_path, file_name)
        self.save_image(point.image_100X, position, file_path, file_name)

    def images_only(self, points, base_file_path, base_file_name, image_types=('10x', '100x'), autofocus='all'):
        """
        load the XRF and take images at the list of (x, y) points relative to the center.

        :param points: list of tuples of x, y coordinates in mm [(x1, y1), (x2, y2), ...]
        :param base_file_path: folder to store data
        :param base_file_name: base file name which will have extra information appended to it
        :param image_types: image types to take, combination of: ('overview', '10x', '100x')
        :param autofocus: when to autofocus for 'all' or 'once'
        :return: None
        """

        if autofocus == 'all':
            af = [True] * len(points)
        else:
            af = [True] + [False] * (len(points) - 1)

        # move to spot relative to center of slide
        for position, (x, y) in enumerate(points):
            point = np.array([x, y, 0]) + XRF.LOAD_VECTOR
            self.MoveStageToXY(X=point[0], Y=point[1])

            # measure and save
            for im_type in image_types:
                image: XRFImage = self.get_camera_image(im_type, autofocus=af[position])
                self.save_image(image, position=position, file_path=base_file_path, file_name=base_file_name)

    def measure_points(self, points, elements, base_file_path, base_file_name):
        """
        load the XRF and take spectra + images at the list of (x, y) points relative to the center.

        :param points: list of tuples of x, y coordinates in mm [(x1, y1), (x2, y2), ...]
        :param elements: list of elements to perform quantification on e.g. ['Au', 'Si', 'Cl']
        :param base_file_path: folder to store data
        :param base_file_name: base file name which will have extra information appended to it
        :return: None
        """

        for position, (x, y) in enumerate(points):
            # measure and save
            logger.debug(f'XRF: measuring point {position}')
            point: XRFPoint = self.measure_point(x, y, elements, autofocus=True)
            logger.debug(f'XRF: saving point {position}')
            self.save_point(point, position=position, file_path=base_file_path, file_name=base_file_name)
        self.set_XRAY_mode(XRF.XRAY_STANDBY, False)

    def measure_lines(self, lines, elements, base_file_name, base_file_path):
        """
        load the XRF and take line spectra + images from the given line defined by 2 points (p1, p2) relative to center of slide and num_points.

        e.g:
        p1 = (3, -5)
        p2 = (3, 5)
        num_points = 3

        takes 3 point spectra + images at [(3, -5), (3, 0), (3, 5)]

        :param lines: list of tuples of (p1, p2, num_points) lines [(p1, p2, num_points), (p3, p4, num_points), ...]
        :param elements: list of elements to perform quantification on e.g. ['Au', 'Si', 'Cl']
        :param base_file_path: folder to store data
        :param base_file_name: base file name which will have extra information appended to it
        :return: None
        """

        position = 0
        for p1, p2, num_points in lines:
            # measure and save
            logger.debug(f'XRF: measuring line {math.floor(position / num_points)}')
            points = self.measure_line(p1, p2, num_points, elements)
            for p in points:
                logger.debug(f'XRF: saving point {position}')
                self.save_point(p, position, base_file_path, base_file_name)
                position += 1
        self.set_XRAY_mode(XRF.XRAY_STANDBY, False)

    def measure_map(self, config: dict, offsets: list, path: str, name: str):
        """
        Measure a map of the wells, as defined in the default_config dictionary.
        See parameter_config['XRF'] for a full description of these arguments.

        Note that all positions generated are in reference to the XRF coordinate system.
        This reference is generated by config['XRF_ORIGIN_X'] and config['XRF_ORIGIN_Y']
        providing the index for the bottom-right corner of the slide.

        Note that the x-axis of the XRF is negative to what one would intuitively think.
        :param offsets: list of points of interest
        :param config: A dictionary of XRF collection parameters.
        :param path: The base path to save data for this sample.
        :param name: The base name to save data for this sample.
        :return: None
        """

        logger.debug('XRF: Generating sampling positions.')

        # single map
        SLIDE_CENTER_X = config["CENTRE_MAP_X"]
        SLIDE_CENTER_Y = config["CENTRE_MAP_Y"]

        map_x = config["MAP_WIDTH"]
        map_y = config["MAP_HEIGHT"]
        map_origins = [[config["XRF_ORIGIN_X"] + SLIDE_CENTER_X, config["XRF_ORIGIN_Y"] + SLIDE_CENTER_Y, map_x, map_y]]

        # Begin preparing the XRF
        logger.debug('XRF: homing sample.')
        self.MoveStageToXY(X=map_origins[0][0], Y=map_origins[0][1], Wait=True)
        self.MoveStageToZ(Z=config['AUTOFOCUS_Z'], Wait=True)

        logger.debug('XRF: Autofocusing.')
        time.sleep(5)
        self.Autofocus()

        logger.debug('XRF: Setting detectors.')
        self.SetActiveDetectors(1, 1)
        self.SetActiveDetectors(2, 1)

        if self.get_XRAY_mode() != 2:
            logger.debug('XRF: Turning on X-ray tube.')
            self.set_XRAY_mode(2, True)

        # Iterate through each map position.
        logger.debug('XRF: Beginning to measure maps.')

        for i, map_position in enumerate(map_origins):

            # Get positions
            x, y, x_span, y_span = map_position

            # go to centre and take an image
            self.MoveStageToXY(X=x, Y=y, Wait=True)
            time.sleep(5)
            for cam in range(0, 3):
                centre_image: XRFImage = self.get_camera_image(camera=cam, autofocus=False)
                self.save_image(centre_image, position=i, file_path=path, file_name=f'{name}-xrfimage-camera{cam}-')

            #  fudge positions to account for camera / xray misalignment

            x += config["FUDGE_X"]
            y += config["FUDGE_Y"]
            logger.debug(f'XRF: Starting map {i+1} of {len(map_origins)} maps.')
            logger.debug(f'x: {x}, y: {y}, x_span: {x_span}, y_span: {y_span}')

            # Clear data from the XRF cache.
            self.HyMapClearDatabase()

            # Generate bounds
            left = x + x_span / 2
            right = x - x_span / 2
            bottom = y - y_span / 2
            top = y + y_span / 2

            # Start timer
            tstart = time.time()

            logger.debug(f'left: {left}, right: {right}, top: {top}, bottom: {bottom}, PointCountX: {config["X_RES"]}, PointTime: {config["TIME_PER_POINT"]}')

            # Begin the measurement
            self.HyMapStart(
                SPU=1,
                Left=left,
                Right=right,
                Bottom=bottom,
                Top=top,
                PointCountX=config['X_RES'],
                PointTime=config['TIME_PER_POINT'],
            )

            # Wait for the experiment to stop.
            while self.HyMapGetState()[0]:
                time.sleep(1)
            # Stop timer
            tstop = time.time()
            logger.debug(f'Map took {int(tstop - tstart)} sec')

            # Save file
            filepath = f'{path}\\{name}-xrfmap-{i:03}.bcf'

            data = self.HyMapReturnFile()
            with open(filepath, 'wb') as f:
                f.write(data)

            logger.debug(f'Map saved to {filepath}')
            logger.debug(f'--- MAP {i} COMPLETE ---\n')

        logger.debug('Putting XRF detector into standby.')
        self.StopSpectrumMeasurement(1)
        self.SetActiveDetectors(1, 0)
        self.SetActiveDetectors(2, 0)
        # if config['STANDBY_EACH_SAMPLE']:
        #     logger.debug('Putting XRF lamp into standby.')
        #     self.xrf.set_XRAY_mode(1, True)

        logger.debug('XRF mapping complete.')

    # def __del__(self):
    #     # attempt to close connection on delete
    #     try:
    #         self.CloseClient()
    #         self.CloseConnection()
    #     except:
    #         pass

    # ------------ Low Level C++ Functions ------------ #

    def SetLanguage(self, Language):
        """
        Set active language for interface, 'ge' for german, any other for english
        """
        _Language = Language.encode('ascii')
        self.dll.SetLanguage.argtypes = [c_char_p]
        code = self.dll.SetLanguage(_Language)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def QueryServers(self, pServerList, BufSize):
        """
        Query all known servers for which can be used by client program
        """
        _pServerList = pServerList.encode('ascii')
        self.dll.QueryServers.argtypes = [c_char_p, c_int32]
        code = self.dll.QueryServers(_pServerList, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def QueryUser(self, pServer, pClientBuf, BufSize):
        """
        Query all running client programs for connected servers
        """
        _pServer = pServer.encode('ascii')
        _pClientBuf = pClientBuf.encode('ascii')
        self.dll.QueryUser.argtypes = [c_char_p, c_char_p, c_int32]
        code = self.dll.QueryUser(_pServer, _pClientBuf, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def OpenClient(self, pServer, pUser, pPassword, StartNew, GUI):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        GUI        : Whether to start the user interface or not
        Password   : Password of user with UserName
        Start Quantax program and login automatically
        """
        _pServer = pServer.encode('ascii')
        _pUser = pUser.encode('ascii')
        _pPassword = pPassword.encode('ascii')
        self.dll.OpenClient.argtypes = [c_char_p, c_char_p, c_char_p, c_bool, c_bool, POINTER(c_uint32)]
        code = self.dll.OpenClient(_pServer, _pUser, _pPassword, StartNew, GUI, byref(self.CID))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def OpenClientEx(self, pServer, pUser, pPassword):
        raise NotImplementedError

    def OpenClientTCP(self, pServer, pUser, pPassword, pHost, Port, ):
        raise NotImplementedError

    def QueryInfo(self, pInfo, BufSize):
        """
        query some information about a specific connection
        """
        _pInfo = pInfo.encode('ascii')
        self.dll.QueryInfo.argtypes = [c_uint32, c_char_p, c_int32]
        code = self.dll.QueryInfo(self.CID, _pInfo, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def CloseConnection(self, ):
        self.dll.CloseConnection.argtypes = [c_uint32]
        code = self.dll.CloseConnection(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def CloseClient(self, ):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Stop Quantax
        """
        self.dll.CloseClient.argtypes = [c_uint32]
        code = self.dll.CloseClient(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetDebugErrorString(self, aError, pErrorStr):
        """
        returns description string for error values
        """
        _pErrorStr = pErrorStr.encode('ascii')
        _BufSize = c_int()
        self.dll.GetDebugErrorString.argtypes = [c_uint, c_int, c_char_p, POINTER(c_int)]
        code = self.dll.GetDebugErrorString(self.CID, aError, _pErrorStr, byref(_BufSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _BufSize.value

    def WriteDebugErrorStringToLog(self, aError):
        """
        writes description string for error values to log
        """
        self.dll.WriteDebugErrorStringToLog.argtypes = [c_uint, c_int]
        code = self.dll.WriteDebugErrorStringToLog(self.CID, aError)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def CheckConnection(self, ):
        """
        Is a specific client connection ok?
        """
        self.dll.CheckConnection.argtypes = [c_uint32]
        code = self.dll.CheckConnection(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def CombineSpectrometer(self, Devices):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Devices    : bit combination of spectrometers to combine
        """
        self.dll.CombineSpectrometer.argtypes = [c_uint32, c_int32]
        code = self.dll.CombineSpectrometer(self.CID, Devices)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetSpectrometerStatus(self, SPU, Status):
        raise NotImplementedError

    def SetDetectorCoolingMode(self, SPU, Det, aCoolingMode):
        self.dll.SetDetectorCoolingMode.argtypes = [c_uint, c_int, c_int, c_int]
        code = self.dll.SetDetectorCoolingMode(self.CID, SPU, Det, aCoolingMode)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def ResetSpectrometerInterlock(self, SPU):
        self.dll.ResetSpectrometerInterlock.argtypes = [c_uint, c_int]
        code = self.dll.ResetSpectrometerInterlock(self.CID, SPU)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def StartSpectrumMeasurement(self, Device, RealTime):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        RealTime : Measure time in ms ( 0 means endless measurement )
        Device    : Number of spectrometer ( 1 in most cases )
        """
        self.dll.StartSpectrumMeasurement.argtypes = [c_uint32, c_int32, c_uint32]
        code = self.dll.StartSpectrumMeasurement(self.CID, Device, RealTime)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def StartSpectrumLifeTimeMeasurement(self, Device, LifeTime):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        LifeTime : Life time in ms ( > 0 )
        Device   : Number of spectrometer ( 1 in most cases )
        """
        self.dll.StartSpectrumLifeTimeMeasurement.argtypes = [c_uint32, c_int32, c_uint32]
        code = self.dll.StartSpectrumLifeTimeMeasurement(self.CID, Device, LifeTime)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def StartSpectrumCounterMeasurement(self, SPU, StartEnergy, EndEnergy, Counts):
        """
        Result        : Function call sucessful or not ( 0 = success, otherwise error )
        Counts      : Counter value for automatic measurement stop
        EndEnergy   : Spectrum region borders for counter measurement (in keV)
        StartEnergy,
        Device       : Number of spectrometer ( 1 in most cases )
        """
        self.dll.StartSpectrumCounterMeasurement.argtypes = [c_uint32, c_int32, c_double, c_double, c_uint32]
        code = self.dll.StartSpectrumCounterMeasurement(self.CID, SPU, StartEnergy, EndEnergy, Counts)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def StopSpectrumMeasurement(self, Device):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Device        : Number of spectrometer ( 1 in most cases )
        """
        self.dll.StopSpectrumMeasurement.argtypes = [c_uint32, c_int32]
        code = self.dll.StopSpectrumMeasurement(self.CID, Device)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetSpectrumMeasureState(self, Device):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        PulseRate
        State        : State of aquisition in % ( 100 % means ready )
        Running    : Aquisition active or not
        Device    : Number of spectrometer ( 1 in most cases )
        Read some values about current aquisition
        """
        _Running = c_bool()
        _State = c_double()
        _PulseRate = c_double()
        self.dll.GetSpectrumMeasureState.argtypes = [c_uint32, c_int32, POINTER(c_bool), POINTER(c_double),
                                                     POINTER(c_double)]
        code = self.dll.GetSpectrumMeasureState(self.CID, Device, byref(_Running), byref(_State), byref(_PulseRate))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_Running.value, _State.value, _PulseRate.value,)

    def GetSpectrumMeasureStateEx(self, Device):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        RealTime : current measure time in ms
        PulseRate: current input pulse rate in cps
        State        : State of aquisition in % ( 100 % means ready )
        Running    : Aquisition active or not
        Device    : Number of spectrometer ( 1 in most cases )
        """
        _Running = c_bool()
        _State = c_double()
        _PulseRate = c_double()
        _RealTime = c_int32()
        self.dll.GetSpectrumMeasureStateEx.argtypes = [c_uint32, c_int32, POINTER(c_bool), POINTER(c_double),
                                                       POINTER(c_double), POINTER(c_int32)]
        code = self.dll.GetSpectrumMeasureStateEx(self.CID, Device, byref(_Running), byref(_State), byref(_PulseRate),
                                                  byref(_RealTime))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_Running.value, _State.value, _PulseRate.value, _RealTime.value,)

    def ReadSpectrum(self, Device):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Device     : Number of spectrometer ( 1 in most cases )
        Read current spectrum from spectrometer to buffer
        """
        self.dll.ReadSpectrum.argtypes = [c_uint32, c_int32]
        code = self.dll.ReadSpectrum(self.CID, Device)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetSpectrometerConfiguration(self, SPU):
        """
        Read current spectrometer configuration
        """
        _MaxEnergy = c_uint32()
        _PulseThroughput = c_uint32()
        self.dll.GetSpectrometerConfiguration.argtypes = [c_uint32, c_int32, POINTER(c_uint32), POINTER(c_uint32)]
        code = self.dll.GetSpectrometerConfiguration(self.CID, SPU, byref(_MaxEnergy), byref(_PulseThroughput))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_MaxEnergy.value, _PulseThroughput.value,)

    def GetSpectrometerConfigurationEx(self, SPU, Det):
        """
        Read current spectrometer configuration for a given detector
        """
        _MaxEnergyIndex = c_uint()
        _PulseThroughputIndex = c_uint()
        self.dll.GetSpectrometerConfigurationEx.argtypes = [c_uint, c_int, c_int, POINTER(c_uint), POINTER(c_uint)]
        code = self.dll.GetSpectrometerConfigurationEx(self.CID, SPU, Det, byref(_MaxEnergyIndex),
                                                       byref(_PulseThroughputIndex))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_MaxEnergyIndex.value, _PulseThroughputIndex.value,)

    def SetSpectrometerConfiguration(self, SPU, Det, MaxEnergyIndex, PulseThroughputIndex):
        self.dll.SetSpectrometerConfiguration.argtypes = [c_uint, c_int, c_int, c_uint, c_uint]
        code = self.dll.SetSpectrometerConfiguration(self.CID, SPU, Det, MaxEnergyIndex, PulseThroughputIndex)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def SetActiveDetectors(self, SPU, Detectors):
        """
        Detectors : Active Detectors as bitmask (1 shl 0, etc.)
        """
        self.dll.SetActiveDetectors.argtypes = [c_uint, c_int, c_uint]
        code = self.dll.SetActiveDetectors(self.CID, SPU, Detectors)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetActiveDetectors(self, SPU):
        """
        Detectors : Active Detectors as bitmask (1 shl 0, etc.)
        """
        _Detectors = c_uint()
        self.dll.GetActiveDetectors.argtypes = [c_uint, c_int, POINTER(c_uint)]
        code = self.dll.GetActiveDetectors(self.CID, SPU, byref(_Detectors))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _Detectors.value

    def GetAvailableDetectors(self, SPU):
        """
        Detectors : Available Detectors as bitmask (1 shl 0, etc.)
        """
        _Detectors = c_uint()
        self.dll.GetAvailableDetectors.argtypes = [c_uint, c_int, POINTER(c_uint)]
        code = self.dll.GetAvailableDetectors(self.CID, SPU, byref(_Detectors))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _Detectors.value

    def GetAvailableWDSDetectors(self, SPU):
        """
        Detectors : Available WDSDetectors as bitmask (1 shl 0, etc.)
        """
        _Detectors = c_uint()
        self.dll.GetAvailableWDSDetectors.argtypes = [c_uint, c_int, POINTER(c_uint)]
        code = self.dll.GetAvailableWDSDetectors(self.CID, SPU, byref(_Detectors))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _Detectors.value

    def GetHardwareConfiguration(self, aHardwareConfiguration):
        raise NotImplementedError

    def CalibrateSpectrometer(self, Device, ShowProgress, Settings):
        raise NotImplementedError

    def GetSpectrometerParam(self, Device, ParamName, ParamType, Buffer, BufSize):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        BufSize    : if ParamType is Memory than BufSize if size of the memory block described by 'Buffer'
        Buffer     : Pointer to variable of that type
        ParamType: Type of the parameter to read (Byte,Boolean,Word,Integer,Double,Memory)
        Current implemented names: 'MaxEnergy', 'PulseThroughput', 'DetectorTemperature' as 'Integer' or 'Double'
        ParamName: Name of the parameter to read
        Device     : Number of spectrometer ( 1 in most cases )
        """
        _ParamName = ParamName.encode('ascii')
        _ParamType = ParamType.encode('ascii')
        self.dll.GetSpectrometerParam.argtypes = [c_uint32, c_int32, c_char_p, c_char_p, c_void_p, c_int32]
        code = self.dll.GetSpectrometerParam(self.CID, Device, _ParamName, _ParamType, Buffer, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetSpectrometerCount(self, ):
        """
        Reads the amount of available spectrometers
        """
        _Value = c_int()
        self.dll.GetSpectrometerCount.argtypes = [c_uint, POINTER(c_int)]
        code = self.dll.GetSpectrometerCount(self.CID, byref(_Value))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _Value.value

    def GetSpectrometerRanges(self, SPU, Det, aDetectorSettings):
        raise NotImplementedError

    def GetSpectrometerParams(self, SPU, Buffer):
        """
        Read full parameter block of current spectrometer params (needed to create full Bruker spectrum)
        """
        _BufSize = c_int32()
        self.dll.GetSpectrometerParams.argtypes = [c_uint32, c_int32, c_void_p, POINTER(c_int32)]
        code = self.dll.GetSpectrometerParams(self.CID, SPU, Buffer, byref(_BufSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _BufSize.value

    def GetSpectrum(self, Buffer):
        _SpectrumBuffer = TRTSpectrumHeaderRec()
        BufferSize = 16465
        self.dll.GetSpectrum.argtypes = [c_uint32, c_int32, POINTER(TRTSpectrumHeaderRec), c_int32]
        code = self.dll.GetSpectrum(self.CID, Buffer, byref(_SpectrumBuffer), BufferSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _SpectrumBuffer

    def QuantifySpectrum(self, Buffer, pMethodName, pParams):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Device    : Number of spectrometer ( 1 in most cases )
        """
        _pMethodName = pMethodName.encode('ascii')
        _pParams = pParams.encode('ascii')
        ResultBufSize = 50000
        _pResultBuf = create_string_buffer(ResultBufSize)
        self.dll.QuantifySpectrum.argtypes = [c_uint32, c_int32, c_char_p, c_char_p, c_char_p, c_int32]
        code = self.dll.QuantifySpectrum(self.CID, Buffer, _pMethodName, _pParams, _pResultBuf, ResultBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _pResultBuf.value

    def SendRCLCommand(self, Device, pCommand, pAnswer, AnswerBufSize):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Device    : Number of spectrometer ( 1 in most cases )
        Sends a RCL 2.2 command to spectrometer and returns the answer( see RCL 2.2 description of commands )
        """
        _pCommand = pCommand.encode('ascii')
        _pAnswer = pAnswer.encode('ascii')
        self.dll.SendRCLCommand.argtypes = [c_uint32, c_int32, c_char_p, c_char_p, c_int32]
        code = self.dll.SendRCLCommand(self.CID, Device, _pCommand, _pAnswer, AnswerBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def SendRCLCommandManual(self, Device, pCommand, pAnswer, AnswerBufSize):
        """
        Result     : Function call sucessful or not ( 0 = success, otherwise error )
        Device    : Number of spectrometer ( 1 in most cases )
        Sends a RCL 2.2 command to spectrometer and returns the answer( see RCL 2.2 description of commands )
        """
        _pCommand = pCommand.encode('ascii')
        _pAnswer = pAnswer.encode('ascii')
        self.dll.SendRCLCommand.argtypes = [c_uint32, c_int32, c_char_p, c_char_p, c_int32]
        code = self.dll.SendRCLCommand(self.CID, Device, _pCommand, _pAnswer, AnswerBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code, _pAnswer

    def SendRCLCommandOnly(self, Device, Command):
        """
        Sends a RCL 2.2 command to spectrometer, does not wait for answer ( see RCL 2.2 description of commands )
        """
        _Command = Command.encode('ascii')
        self.dll.SendRCLCommandOnly.argtypes = [c_uint32, c_int32, c_char_p]
        code = self.dll.SendRCLCommandOnly(self.CID, Device, _Command)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def ReceiveRCLAnswer(self, Device, Answer, AnswerBufSize):
        """
        Receives the answer of the above function
        """
        _Answer = Answer.encode('ascii')
        self.dll.ReceiveRCLAnswer.argtypes = [c_uint32, c_int32, c_char_p, c_int32]
        code = self.dll.ReceiveRCLAnswer(self.CID, Device, _Answer, AnswerBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def LockSpectrometer(self, Device):
        """
        Interupts QM100's communication to specified device until 'UnlockSpectrometer' is called
        """
        self.dll.LockSpectrometer.argtypes = [c_uint32, c_int32]
        code = self.dll.LockSpectrometer(self.CID, Device)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def UnlockSpectrometer(self, Device):
        self.dll.UnlockSpectrometer.argtypes = [c_uint32, c_int32]
        code = self.dll.UnlockSpectrometer(self.CID, Device)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def LoadSpectrum(self, pFileName):
        """
        Result        : Function call sucessful or not ( 0 = success, otherwise error )
        pFilename   : Complete filename for spectrum ( normally with *.spx extension )
        Load spectrum from file to buffer
        """
        _pFileName = pFileName.encode('ascii')
        self.dll.LoadSpectrum.argtypes = [c_uint32, c_char_p]
        code = self.dll.LoadSpectrum(self.CID, _pFileName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def PutSpectrum(self, Spectrum, BufSize):
        """
        functions 'GetSpectrum', 'GetSpectrometerParams' and 'CreateSpectrum'
        Remarks     : if one wants to use that function one has to build a complete Bruker spectrum with
        Result      : Function call sucessful or not ( 0 = success, otherwise error )
        BufferSize  : size of spectrum buffer
        Spectrum    : Bruker spectrum buffer
        Send spectrum back to 'loaded' buffer
        """
        self.dll.PutSpectrum.argtypes = [c_uint32, c_void_p, c_int32]
        code = self.dll.PutSpectrum(self.CID, Spectrum, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def SaveSpectrum(self, Buffer, pFileName):
        """
        Result      : Function call sucessful or not ( 0 = success, otherwise error )
        pFilename   : Complete filename for spectrum ( normally with *.spx extension )
        Save spectrum buffer to file
        """
        _pFileName = pFileName.encode('ascii')
        self.dll.SaveSpectrum.argtypes = [c_uint32, c_int32, c_char_p]
        code = self.dll.SaveSpectrum(self.CID, Buffer, _pFileName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def CreateSpectrum(self, SpectrometerParams, SpectrumData):
        raise NotImplementedError

    def GetCorrectedSpectrum(self, SpectrometerParams, Spectrum):
        raise NotImplementedError

    def ShowSpectrum(self, Buffer, Name):
        _Name = Name.encode('ascii')
        self.dll.ShowSpectrum.argtypes = [c_uint32, c_int32, c_char_p]
        code = self.dll.ShowSpectrum(self.CID, Buffer, _Name)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def DeleteSpectrum(self, aName):
        _aName = aName.encode('ascii')
        self.dll.DeleteSpectrum.argtypes = [c_uint32, c_char_p]
        code = self.dll.DeleteSpectrum(self.CID, _aName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetSpectrumGraphic(self, Buffer, Width, Height, Format, ResultBuf):
        """
        ResultBufSize  : input is maximum, output is really used
        ResultBuf      : should be able to save the whole image
        Format         : bmp, png, jpeg, tif
        Height         : Graphic dimension
        Width,
        Buffer         : Buffer index ( 0 for loaded spectrum buffer, > 0 for spectrometer buffers )
        """
        _Format = Format.encode('ascii')
        _ResultBufSize = c_uint()
        self.dll.GetSpectrumGraphic.argtypes = [c_uint32, c_int, c_int, c_int, c_char_p, c_void_p, POINTER(c_uint)]
        code = self.dll.GetSpectrumGraphic(self.CID, Buffer, Width, Height, _Format, ResultBuf, byref(_ResultBufSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _ResultBufSize.value

    def GetHardwareProfiles(self, pProfiles, BufSize):
        """
        Get a list of avaliable hardware profiles from client
        """
        _pProfiles = pProfiles.encode('ascii')
        self.dll.GetHardwareProfiles.argtypes = [c_uint32, c_char_p, c_int32]
        code = self.dll.GetHardwareProfiles(self.CID, _pProfiles, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def SetHardwareProfile(self, pProfile):
        """
        Set a specific hardware profile
        """
        _pProfile = pProfile.encode('ascii')
        self.dll.SetHardwareProfile.argtypes = [c_uint32, c_char_p]
        code = self.dll.SetHardwareProfile(self.CID, _pProfile)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetQuantificationMethods(self, AutomaticOnly):
        """
        Get a list of avaliable quantification methods
        """
        BufSize = 10000
        _pMethods = create_string_buffer(BufSize)
        self.dll.GetQuantificationMethods.argtypes = [c_uint32, c_bool, c_char_p, c_int32]
        code = self.dll.GetQuantificationMethods(self.CID, AutomaticOnly, _pMethods, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _pMethods.value.decode("ascii").split("\r\n")

    def GetQuantificationMethodElements(self, MethodName):
        """
        Get a list of predefined elements from a given quant method
        """
        BufSize = 10000
        _MethodName = MethodName.encode('ascii')
        _ElementBuffer = create_string_buffer(BufSize)
        self.dll.GetQuantificationMethodElements.argtypes = [c_uint32, c_char_p, c_char_p, c_int32]
        code = self.dll.GetQuantificationMethodElements(self.CID, _MethodName, _ElementBuffer, BufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _ElementBuffer

    def EditQuantificationMethod(self, MethodName):
        """
        Call method editor for a given quant method
        """
        _MethodName = MethodName.encode('ascii')
        self.dll.EditQuantificationMethod.argtypes = [c_uint32, c_char_p]
        code = self.dll.EditQuantificationMethod(self.CID, _MethodName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def CopyQuantificationMethod(self, MethodName, TargetName, ToProfile):
        """
        Loads a method and saves it again. purpose: rename, conversion from mtd into mtdx
        """
        _MethodName = MethodName.encode('ascii')
        _TargetName = TargetName.encode('ascii')
        self.dll.CopyQuantificationMethod.argtypes = [c_uint, c_char_p, c_char_p, c_bool]
        code = self.dll.CopyQuantificationMethod(self.CID, _MethodName, _TargetName, ToProfile)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetRegionForElement(self, Buffer, Params):
        """
        Get a channel region for desired element and X ray line
        """
        _Params = Params.encode('ascii')
        ResultBufSize = 10000
        _ResultBuf = create_string_buffer(ResultBufSize)
        self.dll.GetRegionForElement.argtypes = [c_uint32, c_int32, c_char_p, c_char_p, c_int32]
        code = self.dll.GetRegionForElement(self.CID, Buffer, _Params, _ResultBuf, ResultBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _ResultBuf

    def XRayTubeSetConfiguration(self, Tube, HighVoltage, Current, FilterIndex):
        """
        FilterIndex : index of selected filter
        Current     : tube current [µA]
        HighVoltage : tube voltate [Volt]
        """
        self.dll.XRayTubeSetConfiguration.argtypes = [c_uint, c_int, c_uint, c_uint, c_uint]
        code = self.dll.XRayTubeSetConfiguration(self.CID, Tube, HighVoltage, Current, FilterIndex)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def XRayTubeGetState(self, Tube):
        """
        FilterIndex : index of selected filter
        Current     : tube current [µA]
        HighVoltage : tube voltate [Volt]
        """
        _HighVoltage = c_uint()
        _Current = c_uint()
        _FilterIndex = c_uint()
        _ShutterOpen = c_bool()
        self.dll.XRayTubeGetState.argtypes = [c_uint, c_int, POINTER(c_uint), POINTER(c_uint), POINTER(c_uint),
                                              POINTER(c_bool)]
        code = self.dll.XRayTubeGetState(self.CID, Tube, byref(_HighVoltage), byref(_Current), byref(_FilterIndex),
                                         byref(_ShutterOpen))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_HighVoltage.value, _Current.value, _FilterIndex.value, _ShutterOpen.value,)

    def XRayTubeOpenShutter(self, Tube):
        self.dll.XRayTubeOpenShutter.argtypes = [c_uint, c_int]
        code = self.dll.XRayTubeOpenShutter(self.CID, Tube)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def XRayTubeCloseShutter(self, Tube):
        self.dll.XRayTubeCloseShutter.argtypes = [c_uint, c_int]
        code = self.dll.XRayTubeCloseShutter(self.CID, Tube)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def XRayTubeHVOn(self, Tube, DestHV, DestCurrent, HVOn):
        self.dll.XRayTubeHVOn.argtypes = [c_uint, c_int, c_int, c_int, c_bool]
        code = self.dll.XRayTubeHVOn(self.CID, Tube, DestHV, DestCurrent, HVOn)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def XRaySetActiveTube(self, Tube):
        self.dll.XRaySetActiveTube.argtypes = [c_uint, c_int]
        code = self.dll.XRaySetActiveTube(self.CID, Tube)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def XRayGetActiveTube(self, ):
        _Tube = c_int()
        self.dll.XRayGetActiveTube.argtypes = [c_uint, POINTER(c_int)]
        code = self.dll.XRayGetActiveTube(self.CID, byref(_Tube))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _Tube.value

    def SetImageExportParameter(self, ExportImageWidth, ExportWithOverlay):
        self.dll.SetImageExportParameter.argtypes = [c_uint, c_int, c_bool]
        code = self.dll.SetImageExportParameter(self.CID, ExportImageWidth, ExportWithOverlay)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapStop(self, WaitForFrameEnd):
        self.dll.HyMapStop.argtypes = [c_uint32, c_bool]
        code = self.dll.HyMapStop(self.CID, WaitForFrameEnd)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapClearDatabase(self, ):
        self.dll.HyMapClearDatabase.argtypes = [c_uint]
        code = self.dll.HyMapClearDatabase(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapGetState(self, ):
        """
        MeasureState: state of acquisition in %
        Running     : acquisition active or not
        """
        _Running = c_bool()
        _MeasureState = c_double()
        self.dll.HyMapGetState.argtypes = [c_uint32, POINTER(c_bool), POINTER(c_double)]
        code = self.dll.HyMapGetState(self.CID, byref(_Running), byref(_MeasureState))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_Running.value, _MeasureState.value,)

    def HyMapGetStateEx(self, ):
        """
        CurrentLine : line which is currently scanned (0...map height-1)
        MeasureState: state of acquisition in %
        Running     : acquisition active or not
        """
        _Running = c_bool()
        _MeasureState = c_double()
        _CurrentLine = c_int32()
        self.dll.HyMapGetStateEx.argtypes = [c_uint32, POINTER(c_bool), POINTER(c_double), POINTER(c_int32)]
        code = self.dll.HyMapGetStateEx(self.CID, byref(_Running), byref(_MeasureState), byref(_CurrentLine))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_Running.value, _MeasureState.value, _CurrentLine.value,)

    def HyMapGetXYSpectrum(self, X, Y, Corrected, BufferSize=25 * 1024):
        _SpectrumBuffer = TRTSpectrumHeaderRec()
        self.dll.HyMapGetXYSpectrum.argtypes = [c_uint32, c_int32, c_int32, c_bool, POINTER(TRTSpectrumHeaderRec),
                                                c_int32]
        code = self.dll.HyMapGetXYSpectrum(self.CID, X, Y, Corrected, _SpectrumBuffer, BufferSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _SpectrumBuffer

    def HyMapGetLineSpectra(self, X, Y, Count, Corrected, BufferSize):
        _BufferSize = c_int32(BufferSize)
        _SpectrumBuffer = TRTSpectrumHeaderRec
        self.dll.HyMapGetLineSpectra.argtypes = [c_int32, c_int32, c_int32, c_bool, c_int32, POINTER(c_char),
                                                 POINTER(c_int32)]
        code = self.dll.HyMapGetLineSpectra(self.CID, X, Y, Corrected, _SpectrumBuffer, byref(_BufferSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _SpectrumBuffer

    def HyMapQuantifySpectra(self, Points):
        raise NotImplementedError

    def HyMapSaveToFile(self, aFileName):
        """
        aFileName   : file name
        """
        _aFileName = aFileName.encode('ascii')
        self.dll.HyMapSaveToFile.argtypes = [c_uint32, c_char_p]
        code = self.dll.HyMapSaveToFile(self.CID, _aFileName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapLoadFromFile(self, aFileName):
        """
        aFileName   : file name
        """
        _aFileName = aFileName.encode('ascii')
        _Width = c_int()
        _Height = c_int()
        _DetCount = c_int()
        _ImgCount = c_int()
        self.dll.HyMapLoadFromFile.argtypes = [c_uint32, c_char_p, POINTER(c_int), POINTER(c_int), POINTER(c_int),
                                               POINTER(c_int)]
        code = self.dll.HyMapLoadFromFile(self.CID, _aFileName, byref(_Width), byref(_Height), byref(_DetCount),
                                          byref(_ImgCount))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_Width.value, _Height.value, _DetCount.value, _ImgCount.value,)

    def HyMapGetMaxPixelSpectrum(self, SpectrumBuffer):
        raise NotImplementedError

    def HyMapQuantifyMaxPixelSpectrum(self, MethodName, Params, ResultBuf, ResultBufSize):
        _MethodName = MethodName.encode('ascii')
        _Params = Params.encode('ascii')
        _ResultBuf = ResultBuf.encode('ascii')
        self.dll.HyMapQuantifyMaxPixelSpectrum.argtypes = [c_uint, c_char_p, c_char_p, c_char_p, c_int]
        code = self.dll.HyMapQuantifyMaxPixelSpectrum(self.CID, _MethodName, _Params, _ResultBuf, ResultBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapAutoIdent(self, pMethodName, pElementBuffer, ElementBufSize):
        """
        ElementBufSize : size of element buffer
        pElementBuffer : buffer to get a list of atomic numbers as result of element identification
        pMethodName    : name of method to be used
        """
        _pMethodName = pMethodName.encode('ascii')
        _pElementBuffer = pElementBuffer.encode('ascii')
        self.dll.HyMapAutoIdent.argtypes = [c_uint, c_char_p, c_char_p, c_int]
        code = self.dll.HyMapAutoIdent(self.CID, _pMethodName, _pElementBuffer, ElementBufSize)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapGetImage(self, Format, ImgChannel, Buffer):
        """
        Buffersize   : input is maximum, output is really used
        Buffer       : should be able to save the whole image
        ImgChannel   : the plane to be shown
        Format       : bmp, png, jpeg, tif
        """
        _Format = Format.encode('ascii')
        _BufferSize = c_uint()
        self.dll.HyMapGetImage.argtypes = [c_uint, c_char_p, c_int, c_void_p, POINTER(c_uint)]
        code = self.dll.HyMapGetImage(self.CID, _Format, ImgChannel, Buffer, byref(_BufferSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _BufferSize.value

    def HyMapGetElementData(self, ElementIndex, Buffer):
        """
        Buffersize   : input is maximum, output is really used
        Buffer       : should be able to save the whole image
        ElementIndex : the plane to be shown
        """
        _BufferSize = c_uint()
        self.dll.HyMapGetElementData.argtypes = [c_uint, c_int, c_void_p, POINTER(c_uint)]
        code = self.dll.HyMapGetElementData(self.CID, ElementIndex, Buffer, byref(_BufferSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _BufferSize.value

    def HyMapGetElementImage(self, Format, ElementIndex, Buffer):
        """
        Buffersize   : input is maximum, output is really used
        Buffer       : should be able to save the whole image
        ElementIndex : the plane to be shown
        Format       : bmp, png, jpeg, tif
        """
        _Format = Format.encode('ascii')
        _BufferSize = c_uint()
        self.dll.HyMapGetElementImage.argtypes = [c_uint, c_char_p, c_int, c_void_p, POINTER(c_uint)]
        code = self.dll.HyMapGetElementImage(self.CID, _Format, ElementIndex, Buffer, byref(_BufferSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _BufferSize.value

    def HyMapGetMixedMapImage(self, Format):
        """
        Buffersize   : input is maximum, output is really used
        Buffer       : should be able to save the whole image
        Format       : bmp, png, jpeg, tif
        """
        _Format = Format.encode('ascii')
        size = 5 * 1024 * 1024
        _BufferSize = c_uint(size)
        _Buffer = create_string_buffer(size)
        self.dll.HyMapGetMixedMapImage.argtypes = [c_uint, c_char_p, c_void_p, POINTER(c_uint)]
        code = self.dll.HyMapGetMixedMapImage(self.CID, _Format, _Buffer, byref(_BufferSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _BufferSize, _Buffer

    def HyMapSaveImage(self, ImgChannel, aFileName):
        """
        aFileName   : file name
        ImgChannel   : the plane to be shown
        """
        _aFileName = aFileName.encode('ascii')
        self.dll.HyMapSaveImage.argtypes = [c_uint, c_int, c_char_p]
        code = self.dll.HyMapSaveImage(self.CID, ImgChannel, _aFileName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapSaveElementImage(self, ElementIndex, aFileName):
        """
        aFileName   : file name
        ElementIndex : the plane to be shown
        """
        _aFileName = aFileName.encode('ascii')
        self.dll.HyMapSaveElementImage.argtypes = [c_uint, c_int, c_char_p]
        code = self.dll.HyMapSaveElementImage(self.CID, ElementIndex, _aFileName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapSaveMixedMapImage(self, aFileName):
        """
        aFileName   : file name
        """
        _aFileName = aFileName.encode('ascii')
        self.dll.HyMapSaveMixedMapImage.argtypes = [c_uint, c_char_p]
        code = self.dll.HyMapSaveMixedMapImage(self.CID, _aFileName)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def WaitForStage(self, ):
        self.dll.WaitForStage.argtypes = [c_uint32]
        code = self.dll.WaitForStage(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def MoveStageToXY(self, X, Y, Speed=30, Acc=30, Wait=True):
        """
        Wait     : wait until motor stops
        Acc      : acceleration to be used for movement
        Speed    : speed to be used for movement
        X,Y      : position values
        move stage in x-y plane to a given position
        """
        self.dll.MoveStageToXY.argtypes = [c_uint32, c_double, c_double, c_double, c_double, c_bool]
        code = self.dll.MoveStageToXY(self.CID, X, Y, Speed, Acc, Wait)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def MoveStageToZ(self, Z, Speed=30, Acc=30, Wait=True):
        """
        Wait     : wait until motor stops
        Acc      : acceleration to be used for movement
        Speed    : speed to be used for movement
        Z        : position value
        move stage in z direction to a given position
        """
        self.dll.MoveStageToZ.argtypes = [c_uint32, c_double, c_double, c_double, c_bool]
        code = self.dll.MoveStageToZ(self.CID, Z, Speed, Acc, Wait)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def MoveStage(self, XSpeed, YSpeed, ZSpeed, XYAcc, ZAcc):
        """
        ZAcc     : acceleration to be used for movement in z direction
        XYAcc    : acceleration to be used for movement in x-y plane
        ZSpeed   : speed to be used for movement in Z direction
        YSpeed   : speed to be used for movement in Y direction
        XSpeed   : speed to be used for movement in X direction
        move stage in x-y-z, position and stop has to be controlled by caller
        """
        self.dll.MoveStage.argtypes = [c_uint32, c_double, c_double, c_double, c_double, c_double]
        code = self.dll.MoveStage(self.CID, XSpeed, YSpeed, ZSpeed, XYAcc, ZAcc)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetStagePositionAndState(self, ):
        """
        State    : error flag, normally = 0, otherwise error
        Moving   : stage is moving or not
        X,Y,Z    : position values
        check current stage position an stage state
        """
        _X = c_double()
        _Y = c_double()
        _Z = c_double()
        _Moving = c_bool()
        _State = c_int()
        self.dll.GetStagePositionAndState.argtypes = [c_uint32, POINTER(c_double), POINTER(c_double), POINTER(c_double),
                                                      POINTER(c_bool), POINTER(c_int)]
        code = self.dll.GetStagePositionAndState(self.CID, byref(_X), byref(_Y), byref(_Z), byref(_Moving),
                                                 byref(_State))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_X.value, _Y.value, _Z.value, _Moving.value, _State.value,)

    def StopStage(self, ):
        """
        stop stage immedialtely
        """
        self.dll.StopStage.argtypes = [c_uint32]
        code = self.dll.StopStage(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def DisableImageAcquisition(self, ):
        """
        disable image acquisition from camera
        """
        self.dll.DisableImageAcquisition.argtypes = [c_uint32]
        code = self.dll.DisableImageAcquisition(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def EnableImageAcquisition(self, ):
        """
        enable image acquisition from camera
        """
        self.dll.EnableImageAcquisition.argtypes = [c_uint32]
        code = self.dll.EnableImageAcquisition(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetCameraCount(self, ):
        """
        get camera count
        """
        _CameraCount = c_int32()
        self.dll.GetCameraCount.argtypes = [c_uint32, POINTER(c_int32)]
        code = self.dll.GetCameraCount(self.CID, byref(_CameraCount))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _CameraCount.value

    def GetCameraImage(self, ImgWidth, HighQuality, CameraIndex, BufferSize):
        """
        get camera image
        """
        _BufferSize = c_int32(BufferSize)
        _ImageBuffer = create_string_buffer(BufferSize)
        self.dll.GetCameraImage.argtypes = [c_uint32, c_int32, c_bool, c_int32, POINTER(c_char), POINTER(c_int32)]
        code = self.dll.GetCameraImage(self.CID, ImgWidth, HighQuality, CameraIndex, _ImageBuffer, byref(_BufferSize))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return _ImageBuffer.raw

    def GetCameraConfiguration(self, CameraIndex):
        """
        get camera configuration
        """
        _ExposureTime = c_double()
        _Gamma = c_double()
        _Gain = c_double()
        self.dll.GetCameraConfiguration.argtypes = [c_uint32, c_int32, POINTER(c_double), POINTER(c_double),
                                                    POINTER(c_double)]
        code = self.dll.GetCameraConfiguration(self.CID, CameraIndex, byref(_ExposureTime), byref(_Gamma), byref(_Gain))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_ExposureTime.value, _Gamma.value, _Gain.value,)

    def SetCameraConfiguration(self, CameraIndex, ExposureTime, Gamma, Gain):
        """
        set camera configuration
        """
        self.dll.SetCameraConfiguration.argtypes = [c_uint32, c_int32, c_double, c_double, c_double]
        code = self.dll.SetCameraConfiguration(self.CID, CameraIndex, ExposureTime, Gamma, Gain)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def GetCameraProps(self, CameraIndex):
        """
        get camera props
        """
        _aWidth = c_int32()
        _aHeight = c_int32()
        _aPixelFormat = c_int32()
        self.dll.GetCameraProps.argtypes = [c_uint32, c_int32, POINTER(c_int32), POINTER(c_int32), POINTER(c_int32)]
        code = self.dll.GetCameraProps(self.CID, CameraIndex, byref(_aWidth), byref(_aHeight), byref(_aPixelFormat))
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return (_aWidth.value, _aHeight.value, _aPixelFormat.value,)

    def Autofocus(self, ):
        """
        Autofocus
        """
        self.dll.Autofocus.argtypes = [c_uint32]
        code = self.dll.Autofocus(self.CID)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapStart(self, SPU, Left, Top, Right, Bottom, PointCountX, PointTime):
        """
        PointTime      : acquisition time per point in ms
        PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
        Right,Bottom   : Positions of map rectangle corners in mm
        Left,Top,
        SPU            : Spectrometer to be used for mapping, normally '1'
        --------------------------------------------------------------------------------------
        HyperMap start function (specific for M4/M6)
        --------------------------------------------------------------------------------------
        """
        self.dll.HyMapStart.argtypes = [c_uint32, c_int32, c_double, c_double, c_double, c_double, c_uint32, c_double]
        code = self.dll.HyMapStart(self.CID, SPU, Left, Top, Right, Bottom, PointCountX, PointTime)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapStartwMeander(self, SPU, Left, Top, Right, Bottom, PointCountX, PointTime, Meander):
        """
        Meander		  : Meander
        PointTime      : acquisition time per point in ms
        PointCountX    : number of acquisition points horizontally, number of points vertically is calculated from that number and the map rectangle
        Right,Bottom   : Positions of map rectangle corners in mm
        Left,Top,
        SPU            : Spectrometer to be used for mapping, normally '1'
        HyperMap start function with Meander (specific for M4/M6)
        """
        self.dll.HyMapStartwMeander.argtypes = [c_uint32, c_int32, c_double, c_double, c_double, c_double, c_uint32,
                                                c_double, c_bool]
        code = self.dll.HyMapStartwMeander(self.CID, SPU, Left, Top, Right, Bottom, PointCountX, PointTime, Meander)
        if code < 0:
            raise ValueError(f"ERROR: {_ERRORS[code]}")
        return code

    def HyMapReturnFile(self):
        """
        Returns the contents of the BCF file from a hypermap image, rather than saving it to disk.
        :return: BCF File contents
        """

        # Save to disk
        path = 'C:\\XRF_TEMP\\temp.bcf'
        self.HyMapSaveToFile(path)

        # Read and return
        data = open(path, 'rb').read()
        return data


if __name__ == '__main__':
    xrf = XRF()
    # xrf.configure_camera_order()

    xrf.move_to_eject()

    while True:
        input("open")
        xrf._open_door()
        status = xrf.door_open()
        while status != 10:
            status = xrf.door_open()
            print(status)
        input("close")
        xrf._close_door()
        status = xrf.door_open()
        while status != 5:
            status = xrf.door_open()
            print(status)
