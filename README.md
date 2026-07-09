# IT Asset Manager Windows Collector

Local Windows IT asset inventory scanner. It collects device, CPU, memory, storage, GPU, network, Windows, BIOS, motherboard, battery, display, security, software, and timestamp information.

The scanner uses supported Windows methods through PowerShell CIM, registry cmdlets, Defender cmdlets, and firewall cmdlets. It does not use WMIC as the primary method and does not use `Win32_Product`.

Runtime dependencies are intentionally avoided. `pytest` is listed only so the requested validation command works.

## Run

```powershell
cd "C:\Users\SKC\Desktop\ITAssetManager"
.\.venv\Scripts\python.exe main.py
```

Outputs:

- `output\device_scan.json`
- `output\device_flat.json`
- `logs\asset_agent.log`

## Google Sheets Sync

Your spreadsheet URL is not the API endpoint. Deploy the Apps Script as a Web App and put that deployment URL in:

```powershell
config\google_sync.json
```

Use this shape:

```json
{
  "web_app_url": "https://script.google.com/macros/s/YOUR_DEPLOYMENT_ID/exec"
}
```

Then run:

```powershell
.\.venv\Scripts\python.exe sync_to_sheets.py
```

The sync posts `output\device_flat.json` to the Apps Script with `?path=sync`. Your Apps Script then upserts the row by Device ID, Device UUID, or Serial Number.

## Privacy Scope

This tool does not collect passwords, browser history, browser cookies, saved credentials, document contents, email contents, messages, personal photos, or unrelated personal files.
