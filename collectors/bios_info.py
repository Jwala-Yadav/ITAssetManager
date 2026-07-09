from core.models import NOT_AVAILABLE
from core.utils import parse_windows_date, ps_json


def collect(logger):
    bios = ps_json("Get-CimInstance Win32_BIOS | Select-Object Manufacturer,SMBIOSBIOSVersion,ReleaseDate,SerialNumber", logger, {})
    release_raw = (bios or {}).get("ReleaseDate")
    release = parse_windows_date(release_raw)
    return {
        "vendor": (bios or {}).get("Manufacturer") or NOT_AVAILABLE,
        "version": (bios or {}).get("SMBIOSBIOSVersion") or NOT_AVAILABLE,
        "release_date": release,
        "release_date_raw": release_raw or NOT_AVAILABLE,
        "serial_number": (bios or {}).get("SerialNumber") or NOT_AVAILABLE,
    }
