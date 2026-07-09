import argparse
import json
import re
from pathlib import Path

from collectors import battery_info, bios_info, cpu_info, display_info, gpu_info, memory_info, motherboard_info, network_info, security_info, software_info, storage_info, system_info, windows_info
from core.formatter import build_flat, render_report
from core.json_exporter import save_flat, save_scan
from core.logger import setup_logger
from core.models import FLAT_FIELDS, NOT_AVAILABLE, ordered_flat
from core.utils import as_list, iso_now, ps_json, safe_collect

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config" / "user_profile.json"
SCAN_PATH = ROOT / "output" / "device_scan.json"
FLAT_PATH = ROOT / "output" / "device_flat.json"
LOG_PATH = ROOT / "logs" / "asset_agent.log"


def _valid_profile(profile):
    required = ("name", "contact", "email", "department")
    if not all(str(profile.get(k, "")).strip() for k in required):
        return False
    email = profile["email"].strip()
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


def load_user_profile():
    if CONFIG_PATH.exists():
        profile = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if _valid_profile(profile):
            return profile
    print("User profile is required once for local asset ownership.")
    while True:
        profile = {
            "name": input("Name: ").strip(),
            "contact": input("Contact: ").strip(),
            "email": input("Email: ").strip(),
            "department": input("Department: ").strip(),
        }
        if _valid_profile(profile):
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            CONFIG_PATH.write_text(json.dumps(profile, indent=2), encoding="utf-8")
            return profile
        print("Please enter all fields and a valid email address.")


def determine_asset_type(logger):
    chassis = safe_collect(
        "asset_type_chassis",
        lambda: as_list(ps_json("Get-CimInstance Win32_SystemEnclosure | Select-Object -ExpandProperty ChassisTypes", logger, [])),
        logger,
    )
    battery = safe_collect("asset_type_battery", lambda: battery_info.collect(logger), logger)
    laptop_chassis = {8, 9, 10, 11, 12, 14, 18, 21, 30, 31, 32}
    try:
        has_laptop_chassis = any(int(item) in laptop_chassis for item in chassis)
    except Exception:
        has_laptop_chassis = False
    has_internal_battery = isinstance(battery, dict) and battery.get("percentage") not in ("N/A", NOT_AVAILABLE)
    return "Windows Laptop" if has_laptop_chassis or has_internal_battery else "Windows Desktop"


def build_scan(logger):
    user = load_user_profile()
    hardware = safe_collect("system", lambda: system_info.collect(logger), logger)
    os_info = safe_collect("windows", lambda: windows_info.collect(logger), logger)
    scan = {
        "asset_type": determine_asset_type(logger),
        "user": user,
        "hardware": hardware,
        "cpu": safe_collect("cpu", lambda: cpu_info.collect(logger), logger),
        "memory": safe_collect("memory", lambda: memory_info.collect(logger), logger),
        "storage": safe_collect("storage", lambda: storage_info.collect(logger), logger),
        "gpu": safe_collect("gpu", lambda: gpu_info.collect(logger), logger),
        "network": safe_collect("network", lambda: network_info.collect(logger), logger),
        "operating_system": os_info,
        "bios": safe_collect("bios", lambda: bios_info.collect(logger), logger),
        "motherboard": safe_collect("motherboard", lambda: motherboard_info.collect(logger), logger),
        "battery": safe_collect("battery", lambda: battery_info.collect(logger), logger),
        "displays": safe_collect("display", lambda: display_info.collect(logger), logger),
        "security": safe_collect("security", lambda: security_info.collect(logger), logger),
        "installed_software": safe_collect("software", lambda: software_info.collect(logger), logger),
        "timestamps": {"last_sync": iso_now(), "online_status": "Local Scan Complete"},
    }
    if not isinstance(scan.get("storage"), dict) or "_error" in scan["storage"]:
        scan["storage"] = {"physical_disks": [], "volumes": []}
    if not isinstance(scan.get("network"), dict) or "_error" in scan["network"]:
        scan["network"] = {"adapters": [], "wifi_mac": NOT_AVAILABLE, "lan_mac": NOT_AVAILABLE, "ip_address": NOT_AVAILABLE, "hostname": NOT_AVAILABLE}
    if not isinstance(scan.get("security"), dict) or "_error" in scan["security"]:
        scan["security"] = {"defender": {}, "firewall": []}
    if not isinstance(scan.get("gpu"), list):
        scan["gpu"] = []
    if not isinstance(scan.get("displays"), list):
        scan["displays"] = []
    if not isinstance(scan.get("installed_software"), list):
        scan["installed_software"] = []
    scan["notes"] = {
        "cpu_frequency": "CPU Frequency MHz uses Win32_Processor MaxClockSpeed.",
        "future_statuses": "Backend-derived statuses Online, Recently Online, and Offline will be implemented later.",
        "privacy": "This scanner does not collect passwords, browser history, cookies, saved credentials, documents, email contents, messages, photos, or unrelated personal files.",
    }
    return scan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    logger = setup_logger(LOG_PATH, debug=args.debug)
    logger.info("Starting IT asset scan")
    scan = build_scan(logger)
    flat = ordered_flat(build_flat(scan))
    save_scan(SCAN_PATH, scan)
    save_flat(FLAT_PATH, flat)
    logger.info("Scan complete. Flat fields: %s", ", ".join(FLAT_FIELDS))
    print(render_report(scan, flat, SCAN_PATH, FLAT_PATH, LOG_PATH))


if __name__ == "__main__":
    main()
