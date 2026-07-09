from core.models import NOT_AVAILABLE
from core.utils import gb_from_kb, ps_json


def collect(logger):
    os_info = ps_json("Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory", logger, {})
    total = gb_from_kb((os_info or {}).get("TotalVisibleMemorySize"))
    available = gb_from_kb((os_info or {}).get("FreePhysicalMemory"))
    try:
        used = f"{float(total) - float(available):.2f}"
    except Exception:
        used = NOT_AVAILABLE
    return {"ram_gb": total, "available_ram_gb": available, "used_ram_gb": used}
