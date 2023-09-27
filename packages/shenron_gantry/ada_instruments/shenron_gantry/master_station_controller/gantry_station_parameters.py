from numpy import pi
import logging
from ada_instruments.shenron_gantry.gantry_controller import Pose

logger = logging.getLogger(__name__)
"""
Gantry Station Parameters:
    Adjust these values to configure various settings for the gantry station.

    sample - Microscope slide dimensions [mm]
    slide_handler - Slide handler dimensions [mm]
    vectors - Various frame-to-frame vectors using sample/slide_handler dimensions
    speeds - Speed sets for each motor in [mm/s] and [rad/s]
    poses - Pose() objects indicating the location and orientation for a specific pose. 
    probe - Constants for probe instrument
    zeiss - Constants for zeiss microscope
"""

sample = {
    "length": 75.80,
    "width": 25.75,
    "height": 0.98
}

slide_handler = {
    "thickness": 8.25  # slide handler for suction cup gripper
    # "thickness": 1.8 + 9.95  # elija's slide handler
    # "thickness": 2.32
}

# Key vectors when misalignment offsets are 0
vectors = {
    # Wrist to tool reference
    "tool_ref": {
        "x": 29.8,  # 26.685
        "y": -0.5 * sample["width"],
        "z": slide_handler["thickness"] + sample["height"]
    },
    # Tool reference to sample centre
    "sample_centre": {
        "x": 0.5 * sample["length"],
        "y": 0.5 * sample["width"],
        "z": 0
    },
    # Wrist to sample centre (tool_ref + sample_centre + correction factor)
    "tool_vector": {
        "x": 29.8 + 0.5 * sample["length"],  # removed correction factor of 1.8mm. Original was 26.7
        "y": 0,  # removed correction factor of 2mm
        "z": slide_handler["thickness"] + sample["height"]
    }
}

speeds = {
    "slow": {
        "x": 5,
        "y": 5,
        "y_fine": 1,
        "z": 1,
        "theta": 5 * pi / 180,
        "psi": pi / 180,
        "phi": pi / 180
    },
    "fast": {
        "x": 25,
        "y": 50,
        "y_fine": 10,
        "z": 10,
        "theta": 15 * pi / 180,
        "psi": 5 * pi / 180,
        "phi": 5 * pi / 180
    },
    "shift_slow": {
        "x": 5,
        "y": 5,
        "y_fine": 1,
        "z": 3,
        "theta": 5 * pi / 180,
        "psi": pi / 180,
        "phi": pi / 180
    },
    "shift_fast": {
        "x": 15,
        "y": 25,
        "y_fine": 10,
        "z": 20,
        "theta": 5 * pi / 180,
        "psi": 5 * pi / 180,
        "phi": 5 * pi / 180
    },
    "home": {
        "x": 20,
        "y": 40,
        "y_fine": 10,
        "z": 10,
        "theta": 30 * pi / 180,
        "psi": 10 * pi / 180,
        "phi": 10 * pi / 180
    }
}

acceleration = {
    'default': {
        'x': 50,
        'y': 300,
        'y_fine': 60,
        'z': 120,
        'theta': 25 * pi / 180,
        'psi': 100 * pi / 180,
        'phi': 100 * pi / 180
    },
    'test': {
        'x': 150,
        'y': 600,
        'y_fine': 60,
        'z': 120,
        'theta': 290 * pi / 180,
        'psi': 200 * pi / 180,
        'phi': 200 * pi / 180
    }
}

poses = {
    "probe": Pose({
        "x": 7,
        "y": 146.447,
        "z": 34.13 - vectors["tool_vector"]["z"],
        "x_rot": 0,
        "y_rot": 0,
        "z_rot": 180
    }, "mm", "deg"),

    "probe_standby": Pose({
        "x": 7,
        "y": 146.447,
        "z": 32.13 - vectors["tool_vector"]["z"],
        "x_rot": 0,
        "y_rot": 0,
        "z_rot": 180
    }, "mm", "deg"),

    "microscope": Pose({
        "x": 73.863 - vectors["tool_vector"]["x"],
        "y": 374.996 - vectors["tool_vector"]["y"],
        "z": 40.02 - vectors["tool_vector"]["z"],
        "x_rot": -0.5,  # 0.401,
        "y_rot": 0,  # -0.115,
        "z_rot": 178
    }, "mm", "deg"),

    "contact_angle": Pose({
        "x": 7,
        "y": 571,
        "z": 43.53 - vectors["tool_vector"]["z"],  # 34.8
        "x_rot": 0,
        "y_rot": 0.5,
        "z_rot": -90
    }, "mm", "deg"),

    "handoff": Pose({
        "x": 448,
        "y": 0,
        "z": 14.73 - vectors["tool_vector"]["z"],  # 2,
        "x_rot": 0,
        "y_rot": 0,
        "z_rot": 0
    }, "mm", "deg"),

    "handoff_bottom": Pose({
        "x": 448,
        "y": 0,
        "z": 8.73 - vectors["tool_vector"]["z"],  # -4
        "x_rot": 0,
        "y_rot": 0,
        "z_rot": 0
    }, "mm", "deg"),

    "handoff_safe": Pose({
        "x": 330,
        "y": 0,
        "z": 14.73 - vectors["tool_vector"]["z"],  # 2
        "x_rot": 0,
        "y_rot": 0,
        "z_rot": 0
    }, "mm", "deg"),

    # Handoff poses for previous A112 configuration
    # "handoff": Pose({
    #     "x": 249,
    #     "y": -64.25,
    #     "z": 2.9, # 12.63 - vectors["tool_vector"]["z"] + 2.8,
    #     "x_rot": 0,
    #     "y_rot": 0,
    #     "z_rot": -90
    # }, "mm", "deg"),

    # "handoff_bottom": Pose({
    #     "x": 249,
    #     "y": -64.25,
    #     "z": -2.9, # 10.63 - vectors["tool_vector"]["z"], # changed from -2.1 to -2.9 on 20230104CR
    #     "x_rot": 0,
    #     "y_rot": 0,
    #     "z_rot": -90
    # }, "mm", "deg"),

    # "user": Pose({
    #     "x": 250,
    #     "y": 500,
    #     "z": 12.63 - vectors["tool_vector"]["z"],  # 5.3
    #     "x_rot": 0,
    #     "y_rot": 0,
    #     "z_rot": 0
    # }, "mm", "deg"),

    # "handoff_safe": Pose({
    #     "x": 7,
    #     "y": -64.25,
    #     "z": 2.9, # 12.63 - vectors["tool_vector"]["z"] + 2.8,
    #     "x_rot": 0,
    #     "y_rot": 0,
    #     "z_rot": -90
    # }, "mm", "deg"),

    "prime_cavro_safe": Pose({
        "x": 200,
        "y": 200,
        "z": 2.9,  # 12.63 - vectors["tool_vector"]["z"],
        "x_rot": 0,
        "y_rot": 0,
        "z_rot": 0
    }, "mm", "deg"),
}

probe = {
    "address": 'ASRL4::INSTR',
    "default_config": {
        "REPEATS": 1,
        "REPEAT_DELAY": 0,  # s
        "SOURCED": "CURRENT",  # "VOLTAGE" or "CURRENT"
        "KEITHLEY_SETTINGS": {
            "script_name": r'20200728_updated_currentsweep',
            "settling_delay": 0.1,
            "i_start": 0.0e-3,
            "i_end": 1e-3,
            "i_step": 0.2e-3,
            "nplc": 2,
        }
    }
}

zeiss = {
    "port": 52757,
    "output_path": 'D:\\Shenron Output\\output\\',
    "output_name": 'output',
    "handoff": {
        "filepath": 'D:\\Shenron Output\\handoff_calibration\\',
        "filename": 'skew',
        "format": '.tif'
    },
    "metadata": {
        "OFFSETS": [0],
        "CAMERA_MODEL": "Zeiss AxioImager Vario Z2",
        "CAMERA_SERIALS": "NA",
        "IMAGE_FILE_FORMAT": ".png",
        "IMAGE_RESOLUTION": {"HEIGHT": 2056, "WIDTH": 2464},
        "PIXEL_FORMAT": "NA",
        "EXPOSURE": {"AUTO": "NA", "TRIGGER_WIDTH": "NA", "EXPOSURE_TIME": "NA"},
        "WHITE_BALANCE": {"AUTO": "NA", "BLUE": "NA", "BLUE_VAL": "NA", "RED": "NA", "RED_VAL": "NA"},
        "GAIN": {"AUTO": "NA", "GAIN": "NA"},
        "MISC": {"DATE_FORMAT": "NA", "COLOR_TRANSFORMATION_ENABLE": "NA"},
        "GainAuto": "NA",
        "BalanceWhiteAuto": "NA",
        "BalanceRatioSelector": "NA",
        "AutoExposureExposureTimeLowerLimit": "NA",
        "AutoExposureExposureTimeUpperLimit": "NA",
        "ExposureAuto": "NA",
        "Height": "2056",
        "Width": "2464"
    },
    "macros": {
        "objective": {
            "2.5x": "01_Obj_2_5x",
            "5x": "01_Obj_5x",
            "20x": "01_Obj_20x",
            "50x": "01_Obj_50x"
        },
        "reflector": {
            "BF": "01_Acq_RL_BF",
            "DF": "01_Acq_RL_DF",
            "BF&DF": "01_Acq_RL_BF_DF",
            "SKEW": "01_Acq_Skew"
        },
        "reflector_high_mag": {
            "BF": "01_Acq_RL_BF_High_Mag",
            "DF": "01_Acq_RL_DF_High_Mag",
            "BF&DF": "01_Acq_RL_BF_DF_High_Mag",
        },
        "graphics": {
            "scalebar": "02_Graphics_ScaleBar",
            "none": ""
        },
        "export": {
            ".png": "03_Export_PNG",
            ".tif": "03_Export_TIFF"
        },
        "autofocus": {
            "BF": "05_AF_Low_Mag_BF",
            "DF": "05_AF_Low_Mag_DF",
            "BF&DF": "05_AF_Low_Mag_BF_DF"
        }
    },
    "default_config": {
        "objective": "2.5x",
        "reflector": "BF&DF",
        "graphics": "scalebar",
        "export": ".png",
        "can_skip": True
    },
    "FOV": {
        "2.5x": {
            "x": 6.8,
            "y": 5.67
        },
        "5x": {
            "x": 3.4,
            "y": 2.835
        },
        "20x": {
            "x": 0.85,
            "y": 0.70875
        },
        "50x": {
            "x": 0.34,
            "y": 0.2835
        }
    },
    "macro_lists_filepath": r"C:\\Users\\Shenron\\PycharmProjects\\gantry_station\\src\\gantry_station\\microscope_controller\\macro_lists\\"
}

file_map = {
    r'\\SHENRONPC': r'D:'
}

contact_angle = {
    "flir_config": {
        "FILE_SUFFIX": (),
        "CAMERA_MODEL": "FLIR Blackfly S Mono 12 MP USB3 Vision (Sony IMX226)",
        "CAMERA_SERIALS": {
            "A": "20108594"
        },
        "IMAGING_PROFILE": {
            "light_field": True,
            "dark_field": False,
            "offsets": [(0, 0)]  # [(0, 0), (10, 0), (0, 10), (-10, 0), (0, -10)]
        },
        "IMAGE_FILE_FORMAT": ".png",
        "IMAGE_RESOLUTION": {
            "HEIGHT": 3000,
            "WIDTH": 4000
        },
        "PIXEL_FORMAT": "BayeRG8",
        "GAMMA": {
            "ENABLE": True,
            "GAMMA_LEVEL": 4
        },
        "EXPOSURE": {
            "AUTO": "single",
            # "AUTO": "off",
            # Below are only in effect if "AUTO" is "off"
            "TRIGGER_WIDTH": False,
            # "EXPOSURE_TIME": 220  # ms
            "EXPOSURE_TIME": 500  # ms
        },
        "WHITE_BALANCE": {
            # "AUTO": "continuous",
            "AUTO": "single",
            "BLUE": 1,
            "BLUE_VAL": 1.95,
            "RED": 0,
            "RED_VAL": 1.8
        },
        "GAIN": {
            "AUTO": "continuous",
            "GAIN": 4.63
        },
        "MISC": {
            "DATE_FORMAT": "%Y-%m-%d_%H-%M-%S-%f",
            "COLOR_TRANSFORMATION_ENABLE": False,
        }
    },
    "cavro_settings": {
        "speed": 500,  # for velocity_ml
        "droplet": 100,
        "dislodge": 0
    }

}