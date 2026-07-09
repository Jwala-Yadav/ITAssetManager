from core.models import NOT_AVAILABLE
from core.utils import as_list, ps_json


def collect(logger):
    displays = as_list(ps_json("Get-CimInstance Win32_VideoController | Select-Object Name,CurrentHorizontalResolution,CurrentVerticalResolution", logger, []))
    result = []
    for index, display in enumerate(displays, start=1):
        width = display.get("CurrentHorizontalResolution")
        height = display.get("CurrentVerticalResolution")
        resolution = f"{width}x{height}" if width and height else NOT_AVAILABLE
        result.append({"display": index, "name": display.get("Name") or NOT_AVAILABLE, "resolution": resolution})
    return result
