from zaber_motion import Units
from zaber_motion.ascii import AxisType

# Zaber
zaber_velocity_units = {
    "nm": Units.VELOCITY_NANOMETRES_PER_SECOND,
    "um": Units.VELOCITY_MICROMETRES_PER_SECOND,
    "mm": Units.VELOCITY_MILLIMETRES_PER_SECOND,
    "cm": Units.VELOCITY_CENTIMETRES_PER_SECOND,
    "m": Units.VELOCITY_METRES_PER_SECOND,
    "in (sacrilegious)": Units.VELOCITY_INCHES_PER_SECOND,
    "native": Units.NATIVE
}
zaber_length_units = {
    "nm": Units.LENGTH_NANOMETRES,
    "um": Units.LENGTH_MICROMETRES,
    "mm": Units.LENGTH_MILLIMETRES,
    "cm": Units.LENGTH_CENTIMETRES,
    "m": Units.LENGTH_METRES,
    "in (sacrilegious)": Units.LENGTH_INCHES,
    "native": Units.NATIVE
}
zaber_ang_velocity_units = {
    "deg": Units.ANGULAR_VELOCITY_DEGREES_PER_SECOND,
    "rad": Units.ANGULAR_VELOCITY_RADIANS_PER_SECOND
}
zaber_ang_position_units = {
    "deg": Units.ANGLE_DEGREES,
    "rad": Units.ANGLE_RADIANS
}
