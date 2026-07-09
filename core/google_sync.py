import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl
from urllib.request import Request, urlopen


FIELD_TO_PAYLOAD = {
    "Asset Type": "asset_type",
    "Manufacturer": "manufacturer",
    "Model": "model",
    "Serial Number": "serial_number",
    "Device UUID": "device_uuid",
    "Device ID": "device_id",
    "CPU": "cpu",
    "CPU Manufacturer": "cpu_manufacturer",
    "CPU Cores": "cpu_cores",
    "CPU Threads": "cpu_threads",
    "CPU Frequency MHz": "cpu_frequency_mhz",
    "RAM GB": "ram_gb",
    "Available RAM GB": "available_ram_gb",
    "Used RAM GB": "used_ram_gb",
    "Storage": "storage",
    "GPU": "gpu",
    "GPU Memory MB": "gpu_memory_mb",
    "Wi-Fi MAC": "wifi_mac",
    "LAN MAC": "lan_mac",
    "IP Address": "ip_address",
    "Hostname": "hostname",
    "Windows Edition": "windows_edition",
    "Windows Version": "windows_version",
    "Build Number": "build_number",
    "Android Version": "android_version",
    "Install Date": "install_date",
    "System Type": "system_type",
    "BIOS Vendor": "bios_vendor",
    "BIOS Version": "bios_version",
    "BIOS Release Date": "bios_release_date",
    "Motherboard Serial Number": "motherboard_serial",
    "Battery Percentage": "battery_percentage",
    "Battery Health": "battery_health",
    "Charging Status": "charging_status",
    "Resolution": "resolution",
    "Number of Displays": "number_of_displays",
    "Windows Defender Status": "windows_defender_status",
    "Firewall Status": "firewall_status",
    "Installed Software Count": "installed_software_count",
    "Installed Software": "installed_software",
    "Last Boot": "last_boot",
    "Raw JSON": "raw_json",
}


def make_sync_url(web_app_url: str, path: str = "sync") -> str:
    parsed = urlparse(web_app_url.strip())
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["path"] = path
    return urlunparse(parsed._replace(query=urlencode(query)))


def validate_web_app_url(web_app_url: str):
    if not web_app_url or "YOUR_DEPLOYMENT_ID" in web_app_url:
        raise ValueError("Set config\\google_sync.json to your real Apps Script Web App URL.")
    if "docs.google.com/spreadsheets" in web_app_url:
        raise ValueError("Use the Apps Script Web App URL, not the Google Sheet edit URL.")
    if "script.google.com" not in web_app_url:
        raise ValueError("The sync URL should be an Apps Script Web App URL from script.google.com.")


def flat_to_payload(flat: dict) -> dict:
    employee = {
        "name": flat.get("Name", ""),
        "contact": flat.get("Contact", ""),
        "email": flat.get("Email", ""),
        "department": flat.get("Department", ""),
    }
    payload = {"employee": employee}
    for flat_field, payload_field in FIELD_TO_PAYLOAD.items():
        payload[payload_field] = flat.get(flat_field, "")
    return payload


def load_config(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing sync config: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def post_payload(web_app_url: str, payload: dict, timeout: int = 60) -> dict:
    validate_web_app_url(web_app_url)
    url = make_sync_url(web_app_url, "sync")
    body = json.dumps(payload).encode("utf-8")
    request = Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            text = response.read().decode("utf-8")
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Google Apps Script returned HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach Google Apps Script: {exc.reason}") from exc
    return json.loads(text)
