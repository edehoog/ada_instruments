import logging
from ada_instruments.shenron_gantry.gantry_controller import GantryConfig
from numpy import pi, cos, sin, arctan2, sqrt, matmul
from .gantry_station_parameters import vectors
from zaber_motion import Units

logger = logging.getLogger(__name__)
stage_dim = {
    "tip-tilt_offset_z": 20,  # height of tip-tilt stage; becomes the offset between axes of rotation when
    # two stages are stacked [mm]
    "tip-tilt_radius": 40,  # radial distance from tip-tilt axis of rotation to top of stage [mm]
}


def inv_kin(pose, handoff_correction):
    logger.debug("Checkpoint: config.inv_kin()")
    x_rot = pose.x_rot(unit="rad")
    y_rot = pose.y_rot(unit="rad")
    z_rot = pose.z_rot(unit="rad")

    logger.debug("Computing rotation matrix")

    sx = sin(x_rot)
    sy = sin(y_rot)
    sz = sin(z_rot)
    cx = cos(x_rot)
    cy = cos(y_rot)
    cz = cos(z_rot)

    # Orientation of final active frame
    active_frame = [[cz*cy, -sz*cx + cz*sy*sx, sz*sx + cz*sy*cx],
         [sz*cy, cz*cx + sz*sy*sx, -cz*sx + sz*sy*cx],
         [-sy, cy*sx, cy*cx]]

    # Apply inverse rotation of sample centre - note, inverse rotation matrix of a single rotation is the same as negative rotation matrix
    hc = handoff_correction
    hc_inv = [[cos(-hc["theta"]), -sin(-hc["theta"]), 0],
              [sin(-hc["theta"]), cos(-hc["theta"]), 0],
              [0, 0, 1]]

    R = matmul(active_frame, hc_inv)

    logger.debug(R)

    if R[2][0] == 1:
        logger.error("Invalid orientation")
        ans = {
            "x": 0,
            "y": 0,
            "z": 0,
            "y_fine": 0,
            "phi": 0,
            "psi": 0,
            "theta": 0
        }
    else:
        psi = arctan2(round(-R[2][0], 3), round(sqrt(1 - R[2][0] ** 2), 3))
        phi = arctan2(round(R[2][1], 3), round(R[2][2], 3))
        theta = arctan2(round(R[1][0], 3), round(R[0][0], 3))

        # Get rid of +180 = -180 issues
        if theta == -pi:
            theta = pi

        ans = {
            "x": pose.x() - hc["x"],
            "y": pose.y() - hc["y"],
            "z": pose.z(),
            "y_fine": 0,
            "phi": phi,
            "psi": psi,
            "theta": theta
        }

    return ans


shenron_config = GantryConfig(
    j_index={
        "x": 0,
        "y": 1,
        "z": 2,
        "y_fine": 3,
        "theta": 4,
        "psi": 5,
        "phi": 6
    },
    j_types={
        "x": "lin",
        "y": "lin",
        "z": "lin",
        "y_fine": "other",
        "theta": "rot",
        "psi": "rot",
        "phi": "rot"
    },
    DH={
        "r": [0, 0, 0, 0, 0, 0, stage_dim["tip-tilt_offset_z"], -stage_dim["tip-tilt_radius"]],
        "alpha": [pi / 2, pi / 2, pi / 2, -pi / 2, pi / 2, -pi / 2, -pi / 2, 0],
        "d": [0, 0, 0, 0, 0, (stage_dim["tip-tilt_offset_z"] + stage_dim["tip-tilt_radius"]), 0, 0],
        "theta": [pi / 2, pi / 2, pi / 2, 0, 0, 0, -pi / 2, 0]
    },
    DH_map={
        "d": [None, ("lin", "x"), ("lin", "y"), ("lin", "z"), ("other", "y_fine"), None, None, None],
        "theta": [None, None, None, None, None, ("rot", "theta"), ("rot", "psi"), ("rot", "phi")]
    },
    inv_kin_function=inv_kin,
    offsets={
        "base": {  # distance between base frame and origin
            "x": vectors["tool_vector"]["x"],
            "y": vectors["tool_vector"]["y"],
            "z": vectors["tool_vector"]["z"] + 2 * stage_dim["tip-tilt_offset_z"]
        },
        "DH": {
            "x": 0,
            "y": 0,
            "z": 0,
            "y_fine": 0,
            "theta": 0,
            "psi": -pi / 2,
            "phi": 0
        },
        "motor": {
            "x": 5,
            "y": 5,
            "z": 5,
            "y_fine": 0,
            "theta": 0,
            "psi": 0,
            "phi": 0
        },
        "coord_dir": {
            "x": 1,
            "y": 1,
            "z": 1,
            "y_fine": 1,
            "theta": -1,
            "psi": -1,
            "phi": 1
        },
        "tool_ref": vectors["tool_ref"],
        "sample_centre": vectors["sample_centre"]
    },
    zaber_units={
        "x": Units.LENGTH_MILLIMETRES,
        "y": Units.LENGTH_MILLIMETRES,
        "z": Units.LENGTH_MILLIMETRES,
        "y_fine": Units.LENGTH_MILLIMETRES,
        "theta": Units.ANGLE_RADIANS,
        "psi": Units.ANGLE_RADIANS,
        "phi": Units.ANGLE_RADIANS
    },
    zaber_speed_units={
        "x": Units.VELOCITY_MILLIMETRES_PER_SECOND,
        "y": Units.VELOCITY_MILLIMETRES_PER_SECOND,
        "z": Units.VELOCITY_MILLIMETRES_PER_SECOND,
        "y_fine": Units.VELOCITY_MILLIMETRES_PER_SECOND,
        "theta": Units.ANGULAR_VELOCITY_RADIANS_PER_SECOND,
        "psi": Units.ANGULAR_VELOCITY_RADIANS_PER_SECOND,
        "phi": Units.ANGULAR_VELOCITY_RADIANS_PER_SECOND
    },
    zaber_accel_units={
        "x": Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED,
        "y": Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED,
        "z": Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED,
        "y_fine": Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED,
        "theta": Units.ANGULAR_ACCELERATION_RADIANS_PER_SECOND_SQUARED,
        "psi": Units.ANGULAR_ACCELERATION_RADIANS_PER_SECOND_SQUARED,
        "phi": Units.ANGULAR_ACCELERATION_RADIANS_PER_SECOND_SQUARED
    },
    min_limits={
        "x": 0,
        "y": 0,
        "z": 0,
        "y_fine": -12.5,
        "theta": -2 * pi,
        "psi": -pi / 18,
        "phi": -pi / 18
    },
    max_limits={
        "x": 500,  # changed for slide handler integration to prevent collision with fixture
        "y": 1500,
        "z": 40,
        "y_fine": 12.5,
        "theta": 2 * pi,
        "psi": pi / 18,
        "phi": pi / 18
    },
    units={
        "x": "mm",
        "y": "mm",
        "z": "mm",
        "y_fine": "mm",
        "theta": "rad",
        "psi": "rad",
        "phi": "rad"
    },
    error={
        "target_keys": ["y"],
        "correction_keys": ["y_fine"]
    },
    tool_centre={
        "x": 0,
        "y": 0,
        "z": 0
    },
    handoff_correction={
        "x": 0,
        "y": 0,
        "theta": 0
    }
)
