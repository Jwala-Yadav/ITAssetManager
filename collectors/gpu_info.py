from core.models import NOT_AVAILABLE
from core.utils import as_list, mb_from_bytes, ps_json


def collect(logger):
    gpus = as_list(ps_json("Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM,DriverVersion,VideoProcessor", logger, []))
    results = []
    for gpu in gpus:
        results.append({
            "name": gpu.get("Name") or NOT_AVAILABLE,
            "memory_mb": mb_from_bytes(gpu.get("AdapterRAM")) if gpu.get("AdapterRAM") else NOT_AVAILABLE,
            "driver_version": gpu.get("DriverVersion") or NOT_AVAILABLE,
            "video_processor": gpu.get("VideoProcessor") or NOT_AVAILABLE,
        })
    return results
