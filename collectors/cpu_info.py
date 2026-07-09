from core.models import NOT_AVAILABLE
from core.utils import ps_json


def collect(logger):
    cpu = ps_json("Get-CimInstance Win32_Processor | Select-Object -First 1 Name,Manufacturer,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed", logger, {})
    return {
        "name": (cpu or {}).get("Name") or NOT_AVAILABLE,
        "manufacturer": (cpu or {}).get("Manufacturer") or NOT_AVAILABLE,
        "cores": (cpu or {}).get("NumberOfCores") or NOT_AVAILABLE,
        "threads": (cpu or {}).get("NumberOfLogicalProcessors") or NOT_AVAILABLE,
        "frequency_mhz": (cpu or {}).get("MaxClockSpeed") or NOT_AVAILABLE,
        "frequency_source": "Win32_Processor MaxClockSpeed",
    }
