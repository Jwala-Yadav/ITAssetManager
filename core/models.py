from collections import OrderedDict

NA = "N/A"
NOT_AVAILABLE = "Not Available"
PERMISSION_REQUIRED = "Permission Required"
COLLECTION_ERROR = "Collection Error"

FLAT_FIELDS = [
    "Asset Type",
    "Name",
    "Contact",
    "Email",
    "Department",
    "Manufacturer",
    "Model",
    "Serial Number",
    "Device UUID",
    "Device ID",
    "CPU",
    "CPU Manufacturer",
    "CPU Cores",
    "CPU Threads",
    "CPU Frequency MHz",
    "RAM GB",
    "Available RAM GB",
    "Used RAM GB",
    "Storage",
    "GPU",
    "GPU Memory MB",
    "Wi-Fi MAC",
    "LAN MAC",
    "IP Address",
    "Hostname",
    "Windows Edition",
    "Windows Version",
    "Build Number",
    "Android Version",
    "Install Date",
    "System Type",
    "BIOS Vendor",
    "BIOS Version",
    "BIOS Release Date",
    "Motherboard Serial Number",
    "Battery Percentage",
    "Battery Health",
    "Charging Status",
    "Resolution",
    "Number of Displays",
    "Windows Defender Status",
    "Firewall Status",
    "Installed Software Count",
    "Installed Software",
    "Last Boot",
    "Last Sync",
    "Online Status",
    "Raw JSON",
]


def ordered_flat(values):
    return OrderedDict((field, values.get(field, NOT_AVAILABLE)) for field in FLAT_FIELDS)
