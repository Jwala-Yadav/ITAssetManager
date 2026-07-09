from core.models import NOT_AVAILABLE
from core.utils import as_list, ps_json, parse_yyyymmdd


SCRIPT = r"""
$paths = @(
  'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*'
)
foreach ($path in $paths) {
  Get-ItemProperty $path -ErrorAction SilentlyContinue |
    Where-Object { $_.DisplayName } |
    Select-Object DisplayName,DisplayVersion,Publisher,InstallDate
}
"""


def collect(logger):
    rows = as_list(ps_json(SCRIPT, logger, [], timeout=80))
    seen = set()
    software = []
    for row in rows:
        name = str(row.get("DisplayName") or "").strip()
        version = str(row.get("DisplayVersion") or "").strip()
        publisher = str(row.get("Publisher") or "").strip()
        key = (name.lower(), version.lower(), publisher.lower())
        if not name or key in seen:
            continue
        seen.add(key)
        software.append({
            "name": name,
            "version": version or NOT_AVAILABLE,
            "publisher": publisher or NOT_AVAILABLE,
            "install_date": parse_yyyymmdd(row.get("InstallDate")),
        })
    software.sort(key=lambda item: item["name"].lower())
    return software
