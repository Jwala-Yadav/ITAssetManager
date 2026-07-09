from core.models import NOT_AVAILABLE
from core.utils import ps_json, stable_hash, valid_or_na


def collect(logger):
    cs = ps_json("Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model,SystemType", logger, {})
    product = ps_json("Get-CimInstance Win32_ComputerSystemProduct | Select-Object UUID,IdentifyingNumber,Name,Vendor", logger, {})
    bios = ps_json("Get-CimInstance Win32_BIOS | Select-Object SerialNumber", logger, {})
    board = ps_json("Get-CimInstance Win32_BaseBoard | Select-Object SerialNumber", logger, {})
    serial = valid_or_na((bios or {}).get("SerialNumber"))
    uuid = valid_or_na((product or {}).get("UUID"))
    board_serial = valid_or_na((board or {}).get("SerialNumber"))
    return {
        "manufacturer": (cs or {}).get("Manufacturer") or NOT_AVAILABLE,
        "model": (cs or {}).get("Model") or NOT_AVAILABLE,
        "serial_number": serial,
        "device_uuid": uuid,
        "device_id": stable_hash([uuid, serial, board_serial]),
        "system_type": (cs or {}).get("SystemType") or NOT_AVAILABLE,
    }
