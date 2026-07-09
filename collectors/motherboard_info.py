from core.models import NOT_AVAILABLE
from core.utils import ps_json, valid_or_na


def collect(logger):
    board = ps_json("Get-CimInstance Win32_BaseBoard | Select-Object Manufacturer,Product,Version,SerialNumber", logger, {})
    return {
        "serial_number": valid_or_na((board or {}).get("SerialNumber")),
        "manufacturer": (board or {}).get("Manufacturer") or NOT_AVAILABLE,
        "product": (board or {}).get("Product") or NOT_AVAILABLE,
        "version": (board or {}).get("Version") or NOT_AVAILABLE,
    }
