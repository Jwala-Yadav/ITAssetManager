import json


def join_storage(storage):
    parts = []
    for disk in storage.get("physical_disks", []):
        parts.append(
            f"Disk {disk.get('disk_number')}: {disk.get('model')} | Type: {disk.get('classification')} | "
            f"Bus: {disk.get('bus_type')} | Size: {disk.get('capacity_gb')} GB"
        )
    for volume in storage.get("volumes", []):
        parts.append(
            f"{volume.get('drive_letter')} | {volume.get('file_system')} | Total: {volume.get('total_gb')} GB | "
            f"Used: {volume.get('used_gb')} GB | Free: {volume.get('free_gb')} GB"
        )
    return " | ".join(parts) if parts else "Not Available"


def join_gpus(gpus):
    return " | ".join(gpu.get("name", "Not Available") for gpu in gpus) if gpus else "Not Available"


def join_gpu_memory(gpus):
    values = [str(gpu.get("memory_mb", "Not Available")) for gpu in gpus]
    return " | ".join(values) if values else "Not Available"


def join_displays(displays):
    return " | ".join(f"Display {d.get('display')}: {d.get('resolution')}" for d in displays) if displays else "Not Available"


def defender_status(security):
    d = security.get("defender", {})
    if d.get("_error"):
        return d["_error"]
    if not d:
        return "Not Available"
    av = "Enabled" if d.get("AntivirusEnabled") else "Disabled"
    rt = "Enabled" if d.get("RealTimeProtectionEnabled") else "Disabled"
    age = d.get("AntivirusSignatureAge", "Not Available")
    anti = "Enabled" if d.get("AntispywareEnabled") else "Disabled"
    return f"Antivirus: {av} | Real-Time Protection: {rt} | Signature Age: {age} days | Antispyware: {anti}"


def firewall_status(security):
    rows = security.get("firewall", [])
    if isinstance(rows, dict) and rows.get("_error"):
        return rows["_error"]
    return " | ".join(f"{row.get('Name')}: {'Enabled' if row.get('Enabled') else 'Disabled'}" for row in rows) if rows else "Not Available"


def software_preview(software, limit=12):
    names = [f"{item['name']} {item['version']}".strip() for item in software[:limit]]
    suffix = f" ... and {len(software) - limit} more" if len(software) > limit else ""
    return ", ".join(names) + suffix if names else "Not Available"


def build_flat(scan):
    raw_json = json.dumps(scan, ensure_ascii=False, separators=(",", ":"))
    user = scan["user"]
    hardware = scan["hardware"]
    cpu = scan["cpu"]
    memory = scan["memory"]
    storage = scan["storage"]
    gpu = scan["gpu"]
    network = scan["network"]
    os_info = scan["operating_system"]
    bios = scan["bios"]
    board = scan["motherboard"]
    battery = scan["battery"]
    displays = scan["displays"]
    security = scan["security"]
    software = scan["installed_software"]
    timestamps = scan["timestamps"]
    return {
        "Asset Type": scan["asset_type"],
        "Name": user.get("name", "Not Available"),
        "Contact": user.get("contact", "Not Available"),
        "Email": user.get("email", "Not Available"),
        "Department": user.get("department", "Not Available"),
        "Manufacturer": hardware.get("manufacturer", "Not Available"),
        "Model": hardware.get("model", "Not Available"),
        "Serial Number": hardware.get("serial_number", "Not Available"),
        "Device UUID": hardware.get("device_uuid", "Not Available"),
        "Device ID": hardware.get("device_id", "Not Available"),
        "CPU": cpu.get("name", "Not Available"),
        "CPU Manufacturer": cpu.get("manufacturer", "Not Available"),
        "CPU Cores": cpu.get("cores", "Not Available"),
        "CPU Threads": cpu.get("threads", "Not Available"),
        "CPU Frequency MHz": cpu.get("frequency_mhz", "Not Available"),
        "RAM GB": memory.get("ram_gb", "Not Available"),
        "Available RAM GB": memory.get("available_ram_gb", "Not Available"),
        "Used RAM GB": memory.get("used_ram_gb", "Not Available"),
        "Storage": join_storage(storage),
        "GPU": join_gpus(gpu),
        "GPU Memory MB": join_gpu_memory(gpu),
        "Wi-Fi MAC": network.get("wifi_mac", "Not Available"),
        "LAN MAC": network.get("lan_mac", "Not Available"),
        "IP Address": network.get("ip_address", "Not Available"),
        "Hostname": network.get("hostname", "Not Available"),
        "Windows Edition": os_info.get("edition", "Not Available"),
        "Windows Version": os_info.get("version", "Not Available"),
        "Build Number": os_info.get("build_number", "Not Available"),
        "Android Version": "N/A",
        "Install Date": os_info.get("install_date", "Not Available"),
        "System Type": os_info.get("system_type", "Not Available"),
        "BIOS Vendor": bios.get("vendor", "Not Available"),
        "BIOS Version": bios.get("version", "Not Available"),
        "BIOS Release Date": bios.get("release_date", "Not Available"),
        "Motherboard Serial Number": board.get("serial_number", "Not Available"),
        "Battery Percentage": battery.get("percentage", "N/A"),
        "Battery Health": battery.get("health", "N/A"),
        "Charging Status": battery.get("charging_status", "N/A"),
        "Resolution": join_displays(displays),
        "Number of Displays": len(displays),
        "Windows Defender Status": defender_status(security),
        "Firewall Status": firewall_status(security),
        "Installed Software Count": len(software),
        "Installed Software": software_preview(software, limit=1000),
        "Last Boot": os_info.get("last_boot", "Not Available"),
        "Last Sync": timestamps.get("last_sync", "Not Available"),
        "Online Status": timestamps.get("online_status", "Local Scan Complete"),
        "Raw JSON": raw_json,
    }


def render_report(scan, flat, scan_path, flat_path, log_path):
    software = scan["installed_software"]
    lines = [
        "=" * 60,
        "IT ASSET SYSTEM SCAN",
        "=" * 20,
        "",
        "USER INFORMATION",
        "",
        f"Name: {flat['Name']}",
        f"Contact: {flat['Contact']}",
        f"Email: {flat['Email']}",
        f"Department: {flat['Department']}",
        "",
        "DEVICE INFORMATION",
        "",
        f"Asset Type: {flat['Asset Type']}",
        f"Manufacturer: {flat['Manufacturer']}",
        f"Model: {flat['Model']}",
        f"Serial Number: {flat['Serial Number']}",
        f"Device UUID: {flat['Device UUID']}",
        f"Device ID: {flat['Device ID']}",
        "",
        "PROCESSOR",
        "",
        f"CPU: {flat['CPU']}",
        f"Manufacturer: {flat['CPU Manufacturer']}",
        f"Cores: {flat['CPU Cores']}",
        f"Threads: {flat['CPU Threads']}",
        f"Frequency: {flat['CPU Frequency MHz']} MHz",
        "",
        "MEMORY",
        "",
        f"Total RAM: {flat['RAM GB']} GB",
        f"Available RAM: {flat['Available RAM GB']} GB",
        f"Used RAM: {flat['Used RAM GB']} GB",
        "",
        "STORAGE",
        "",
    ]
    lines.extend(flat["Storage"].split(" | ") if flat["Storage"] != "Not Available" else ["Not Available"])
    lines.extend(["", "GRAPHICS", ""])
    lines.extend([f"{gpu.get('name')} | Memory: {gpu.get('memory_mb')} MB" for gpu in scan["gpu"]] or ["Not Available"])
    lines.extend([
        "",
        "NETWORK",
        "",
        f"Wi-Fi MAC: {flat['Wi-Fi MAC']}",
        f"LAN MAC: {flat['LAN MAC']}",
        f"IP Address: {flat['IP Address']}",
        f"Hostname: {flat['Hostname']}",
        "",
        "WINDOWS",
        "",
        f"Edition: {flat['Windows Edition']}",
        f"Version: {flat['Windows Version']}",
        f"Build: {flat['Build Number']}",
        f"Install Date: {flat['Install Date']}",
        f"System Type: {flat['System Type']}",
        "",
        "BIOS",
        "",
        f"Vendor: {flat['BIOS Vendor']}",
        f"Version: {flat['BIOS Version']}",
        f"Release Date: {flat['BIOS Release Date']}",
        "",
        "MOTHERBOARD",
        "",
        f"Serial Number: {flat['Motherboard Serial Number']}",
        "",
        "BATTERY",
        "",
        f"Percentage: {flat['Battery Percentage']}",
        f"Health: {flat['Battery Health']}",
        f"Charging Status: {flat['Charging Status']}",
        "",
        "DISPLAY",
        "",
        f"Resolution: {flat['Resolution']}",
        f"Number of Displays: {flat['Number of Displays']}",
        "",
        "SECURITY",
        "",
        f"Windows Defender: {flat['Windows Defender Status']}",
        f"Firewall: {flat['Firewall Status']}",
        "",
        "SOFTWARE",
        "",
        f"Installed Software Count: {flat['Installed Software Count']}",
        f"Preview: {software_preview(software, 12)}",
        "",
        "TIMESTAMPS",
        "",
        f"Last Boot: {flat['Last Boot']}",
        f"Last Sync: {flat['Last Sync']}",
        f"Status: {flat['Online Status']}",
        "",
        "=" * 60,
        "SCAN COMPLETE",
        "=" * 13,
        "",
        "JSON saved to:",
        str(scan_path),
        "",
        "Flat data saved to:",
        str(flat_path),
        "",
        "Log saved to:",
        str(log_path),
    ])
    return "\n".join(lines)
