from core.models import NOT_AVAILABLE
from core.utils import as_list, gb_from_bytes, ps_json


def _classify(disk):
    bus = str(disk.get("BusType") or "").upper()
    media = str(disk.get("MediaType") or "").upper()
    model = str(disk.get("FriendlyName") or disk.get("Model") or "").upper()
    if "NVME" in bus or "NVME" in model:
        return "NVMe"
    if "SSD" in media:
        return "SSD"
    if "HDD" in media:
        return "HDD"
    return NOT_AVAILABLE


def collect(logger):
    disks = as_list(ps_json("Get-PhysicalDisk | Select-Object DeviceId,FriendlyName,MediaType,BusType,Size", logger, []))
    volumes = as_list(ps_json("Get-Volume | Where-Object {$_.DriveLetter} | Select-Object DriveLetter,FileSystem,Size,SizeRemaining", logger, []))
    physical = []
    for disk in disks:
        physical.append({
            "disk_number": disk.get("DeviceId", NOT_AVAILABLE),
            "model": disk.get("FriendlyName") or NOT_AVAILABLE,
            "media_type": disk.get("MediaType") or NOT_AVAILABLE,
            "bus_type": disk.get("BusType") or NOT_AVAILABLE,
            "classification": _classify(disk),
            "capacity_gb": gb_from_bytes(disk.get("Size")),
        })
    logical = []
    for vol in volumes:
        total = vol.get("Size")
        free = vol.get("SizeRemaining")
        try:
            used = int(total) - int(free)
        except Exception:
            used = None
        logical.append({
            "drive_letter": f"{vol.get('DriveLetter')}:",
            "file_system": vol.get("FileSystem") or NOT_AVAILABLE,
            "total_gb": gb_from_bytes(total),
            "used_gb": gb_from_bytes(used),
            "free_gb": gb_from_bytes(free),
        })
    return {"physical_disks": physical, "volumes": logical}
