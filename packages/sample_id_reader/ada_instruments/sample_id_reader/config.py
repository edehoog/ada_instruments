from pathlib import Path
from datetime import datetime


_HOME = r'\\ALFRED\ada-nas'
_BASE_PATH = Path(_HOME, r"data\experiments")

config = {
    "camera": 0,
    "name": "Sample ID Reader",
    "base_path": _BASE_PATH
}
