import platform
from core.models import NOT_AVAILABLE
from core.utils import parse_cim_datetime, ps_json


def collect(logger):
    os_info = ps_json("Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,InstallDate,LastBootUpTime,OSArchitecture", logger, {})
    display = ps_json("Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion' | Select-Object DisplayVersion,ReleaseId,ProductName", logger, {})
    version = (display or {}).get("DisplayVersion") or (display or {}).get("ReleaseId") or (os_info or {}).get("Version") or NOT_AVAILABLE
    return {
        "edition": (os_info or {}).get("Caption") or (display or {}).get("ProductName") or NOT_AVAILABLE,
        "version": version,
        "build_number": (os_info or {}).get("BuildNumber") or NOT_AVAILABLE,
        "install_date": parse_cim_datetime((os_info or {}).get("InstallDate")).split(" ")[0],
        "last_boot": parse_cim_datetime((os_info or {}).get("LastBootUpTime")),
        "system_type": f"{(os_info or {}).get('OSArchitecture') or platform.architecture()[0]}, {platform.machine()}-based processor",
    }
