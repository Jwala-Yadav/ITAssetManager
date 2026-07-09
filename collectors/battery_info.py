from core.models import NA, NOT_AVAILABLE
from core.utils import as_list, ps_json


def _status(value):
    return {
        1: "Discharging",
        2: "Connected - Not Charging",
        3: "Fully Charged",
        6: "Charging",
        7: "Charging",
        8: "Charging",
        9: "Charging",
        11: "Partially Charged",
    }.get(value, "Unknown")


def collect(logger):
    batteries = as_list(ps_json("Get-CimInstance Win32_Battery | Select-Object EstimatedChargeRemaining,BatteryStatus", logger, []))
    if not batteries:
        return {"percentage": NA, "health": NA, "charging_status": NA, "details": []}
    first = batteries[0]
    pct = first.get("EstimatedChargeRemaining")
    return {
        "percentage": f"{pct}%" if pct is not None else NOT_AVAILABLE,
        "health": NOT_AVAILABLE,
        "charging_status": _status(first.get("BatteryStatus")),
        "details": batteries,
    }
