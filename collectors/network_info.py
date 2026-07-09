import ipaddress

from core.models import NOT_AVAILABLE
from core.utils import as_list, hostname, normalize_mac, ps_json

VIRTUAL_HINTS = ("virtual", "hyper-v", "vmware", "virtualbox", "vpn", "bluetooth", "loopback", "tap", "wan miniport")


def _is_virtual(adapter):
    text = " ".join(str(adapter.get(k, "")) for k in ("Name", "InterfaceDescription"))
    return any(hint in text.lower() for hint in VIRTUAL_HINTS)


def _primary_ip(configs):
    for cfg in configs:
        addrs = cfg.get("IPv4Address")
        for addr in as_list(addrs):
            ip = addr.get("IPAddress") if isinstance(addr, dict) else None
            if not ip:
                continue
            try:
                parsed = ipaddress.ip_address(ip)
                if not parsed.is_loopback and not parsed.is_link_local:
                    return ip
            except ValueError:
                continue
    return NOT_AVAILABLE


def collect(logger):
    adapters = as_list(ps_json("Get-NetAdapter -Physical | Select-Object Name,InterfaceDescription,MacAddress,Status,NdisPhysicalMedium,InterfaceType", logger, []))
    configs = as_list(ps_json("Get-NetIPConfiguration | Select-Object InterfaceAlias,IPv4Address,IPv4DefaultGateway", logger, []))
    items = []
    wifi_mac = NOT_AVAILABLE
    lan_mac = NOT_AVAILABLE
    for adapter in adapters:
        mac = normalize_mac(adapter.get("MacAddress"))
        name = str(adapter.get("Name") or "")
        desc = str(adapter.get("InterfaceDescription") or "")
        medium = str(adapter.get("NdisPhysicalMedium") or "")
        is_wifi = "802.11" in medium or "wi-fi" in name.lower() or "wireless" in desc.lower()
        is_lan = not is_wifi and not _is_virtual(adapter)
        if is_wifi and wifi_mac == NOT_AVAILABLE:
            wifi_mac = mac
        if is_lan and lan_mac == NOT_AVAILABLE:
            lan_mac = mac
        items.append({
            "name": name or NOT_AVAILABLE,
            "description": desc or NOT_AVAILABLE,
            "mac": mac,
            "status": adapter.get("Status") or NOT_AVAILABLE,
            "type": "Wi-Fi" if is_wifi else ("Ethernet" if is_lan else "Virtual/Other"),
            "virtual": _is_virtual(adapter),
        })
    return {"adapters": items, "wifi_mac": wifi_mac, "lan_mac": lan_mac, "ip_address": _primary_ip(configs), "hostname": hostname()}
