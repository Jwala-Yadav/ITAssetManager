import hashlib
import json
import os
import re
import socket
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.models import COLLECTION_ERROR, NA, NOT_AVAILABLE, PERMISSION_REQUIRED

INVALID_PLACEHOLDERS = {
    "",
    "none",
    "null",
    "unknown",
    "not available",
    "not applicable",
    "to be filled by o.e.m.",
    "to be filled by oem",
    "default string",
    "system serial number",
    "00000000-0000-0000-0000-000000000000",
    "ffffffff-ffff-ffff-ffff-ffffffffffff",
}


def clean(value: Any, default: str = NOT_AVAILABLE) -> Any:
    if value is None:
        return default
    if isinstance(value, str):
        value = value.strip()
        return value if value else default
    return value


def is_placeholder(value: Any) -> bool:
    if value is None:
        return True
    normalized = str(value).strip().lower()
    return normalized in INVALID_PLACEHOLDERS


def valid_or_na(value: Any) -> str:
    if is_placeholder(value):
        return NOT_AVAILABLE
    return str(value).strip()


def normalize_mac(value: str) -> str:
    if not value:
        return NOT_AVAILABLE
    chars = re.sub(r"[^0-9A-Fa-f]", "", value)
    if len(chars) != 12:
        return NOT_AVAILABLE
    return ":".join(chars[i : i + 2].upper() for i in range(0, 12, 2))


def gb_from_bytes(value: Any) -> str:
    try:
        return f"{int(value) / (1024 ** 3):.2f}"
    except Exception:
        return NOT_AVAILABLE


def gb_from_kb(value: Any) -> str:
    try:
        return f"{int(value) / (1024 ** 2):.2f}"
    except Exception:
        return NOT_AVAILABLE


def mb_from_bytes(value: Any) -> str:
    try:
        return str(round(int(value) / (1024 ** 2)))
    except Exception:
        return NOT_AVAILABLE


def run_powershell(script: str, logger=None, timeout: int = 40) -> str:
    command = [
        "powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        script,
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        msg = (result.stderr or result.stdout or "").strip()
        if logger:
            logger.error("PowerShell command failed: %s", msg)
        if "Access is denied" in msg or "UnauthorizedAccess" in msg:
            raise PermissionError(msg)
        raise RuntimeError(msg or f"PowerShell exited with {result.returncode}")
    return result.stdout.strip()


def ps_json(script: str, logger=None, default=None, timeout: int = 40):
    wrapped = f"& {{ {script} }} | ConvertTo-Json -Depth 8 -Compress"
    output = run_powershell(wrapped, logger=logger, timeout=timeout)
    if not output:
        return default
    return json.loads(output)


def as_list(value):
    if value in (None, ""):
        return []
    return value if isinstance(value, list) else [value]


def safe_collect(name: str, func, logger):
    try:
        return func()
    except PermissionError as exc:
        logger.exception("%s permission required: %s", name, exc)
        return {"_error": PERMISSION_REQUIRED}
    except Exception as exc:
        logger.exception("%s collection failed: %s", name, exc)
        return {"_error": COLLECTION_ERROR}


def stable_hash(parts):
    normalized = "|".join(
        str(part).strip().lower()
        for part in parts
        if part and not is_placeholder(part)
    )
    if not normalized:
        return NOT_AVAILABLE
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def hostname() -> str:
    return socket.gethostname() or os.environ.get("COMPUTERNAME", NOT_AVAILABLE)


def iso_now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def parse_cim_datetime(value: Any) -> str:
    if not value:
        return NOT_AVAILABLE
    text = str(value)
    match = re.match(r"(\d{14})", text)
    if match:
        return datetime.strptime(match.group(1), "%Y%m%d%H%M%S").strftime("%Y-%m-%d %H:%M:%S")
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return text


def parse_yyyymmdd(value: Any) -> str:
    if not value:
        return NOT_AVAILABLE
    text = str(value).strip()
    match = re.match(r"(\d{4})(\d{2})(\d{2})", text)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
    return text


def parse_windows_date(value: Any) -> str:
    if not value:
        return NOT_AVAILABLE
    text = str(value).strip()
    match = re.match(r"/Date\((\d+)\)/", text)
    if match:
        seconds = int(match.group(1)) / 1000
        return datetime.fromtimestamp(seconds, tz=timezone.utc).strftime("%Y-%m-%d")
    match = re.match(r"(\d{4})(\d{2})(\d{2})", text)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).date().isoformat()
    except Exception:
        return NOT_AVAILABLE


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
