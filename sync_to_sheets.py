import argparse
import json
from pathlib import Path

from core.google_sync import flat_to_payload, load_config, post_payload

ROOT = Path(__file__).resolve().parent
DEFAULT_FLAT_PATH = ROOT / "output" / "device_flat.json"
DEFAULT_CONFIG_PATH = ROOT / "config" / "google_sync.json"


def main():
    parser = argparse.ArgumentParser(description="Sync the latest Windows asset scan to Google Sheets Apps Script.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG_PATH), help="Path to google_sync.json")
    parser.add_argument("--flat", default=str(DEFAULT_FLAT_PATH), help="Path to device_flat.json")
    args = parser.parse_args()

    config_path = Path(args.config)
    flat_path = Path(args.flat)
    if not flat_path.exists():
        raise SystemExit(f"Missing flat scan file: {flat_path}. Run main.py first.")

    config = load_config(config_path)
    web_app_url = config.get("web_app_url", "").strip()
    if not web_app_url:
        raise SystemExit(f"web_app_url is missing in {config_path}")

    flat = json.loads(flat_path.read_text(encoding="utf-8"))
    payload = flat_to_payload(flat)
    result = post_payload(web_app_url, payload)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
