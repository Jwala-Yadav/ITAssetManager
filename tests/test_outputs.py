import json
from pathlib import Path

from core.models import FLAT_FIELDS

ROOT = Path(__file__).resolve().parents[1]
SCAN = ROOT / "output" / "device_scan.json"
FLAT = ROOT / "output" / "device_flat.json"


def load():
    return json.loads(SCAN.read_text(encoding="utf-8")), json.loads(FLAT.read_text(encoding="utf-8"))


def test_raw_json_valid_and_flat_schema_order():
    scan, flat = load()
    assert isinstance(scan, dict)
    assert list(flat.keys()) == FLAT_FIELDS
    assert json.loads(flat["Raw JSON"])["hardware"]["device_id"] == scan["hardware"]["device_id"]


def test_required_core_values():
    scan, flat = load()
    assert scan["hardware"]["device_id"]
    assert flat["CPU"]
    assert int(flat["CPU Cores"]) > 0
    assert int(flat["CPU Threads"]) > 0
    assert float(flat["RAM GB"]) > 0
    assert scan["storage"]["volumes"]
    assert flat["Hostname"]
    assert flat["Windows Edition"]
    assert flat["Build Number"]
    assert len(scan["installed_software"]) == int(flat["Installed Software Count"])


def test_device_uuid_format_when_available():
    _, flat = load()
    uuid = flat["Device UUID"]
    if uuid != "Not Available":
        parts = uuid.split("-")
        assert len(parts) == 5
        assert [len(part) for part in parts] == [8, 4, 4, 4, 12]


def test_bios_and_battery_are_safe():
    scan, flat = load()
    assert isinstance(scan["bios"], dict)
    if flat["Asset Type"] == "Windows Desktop":
        assert flat["Battery Percentage"] in ("N/A", "Not Available")
        assert flat["Battery Health"] in ("N/A", "Not Available")


def test_device_id_stability_file():
    first = ROOT / "output" / "device_scan_first.json"
    if first.exists():
        current = json.loads(SCAN.read_text(encoding="utf-8"))["hardware"]["device_id"]
        previous = json.loads(first.read_text(encoding="utf-8"))["hardware"]["device_id"]
        assert current == previous
