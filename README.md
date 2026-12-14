# NeroGuard

NeroGuard is a transparent, owner-authorized file-change monitor. It watches a folder you choose and records file creation, modification, deletion, and move events. If email settings are configured, it can send an alert to an address you control.

## Features

- Monitors a selected folder and its subfolders.
- Logs file activity locally in the `logs/` directory.
- Optionally sends email alerts using SMTP credentials supplied through environment variables.
- Supports GitHub-based remote ACTIVE/PAUSED control through `control.json`.
- Does not create fake/decoy files or collect public IP/MAC addresses.

## Requirements

- Python 3.10 or newer
- Permission to access the folder you choose
- Optional: an SMTP account if you want email alerts

## Installation

```bash
python -m pip install -r requirements.txt
```

## Configure

Set `NEROGUARD_WATCH_DIR` to the folder you want to monitor. If it is not set, NeroGuard watches a folder named `Company Files` beside the script.

Email alerts are optional. Set all of these environment variables to enable them:

- `NEROGUARD_SMTP_HOST` (your email provider's SMTP server)
- `NEROGUARD_SMTP_PORT` (usually `587` for STARTTLS)
- `NEROGUARD_SMTP_USER`
- `NEROGUARD_SMTP_PASSWORD` (a dedicated app password stored privately; never commit it)
- `NEROGUARD_ALERT_EMAIL` (destination address)

On Windows PowerShell, you can set variables for the current terminal session:

```powershell
$env:NEROGUARD_WATCH_DIR = "$HOME\Documents\Company Files"
$env:NEROGUARD_SMTP_HOST = "smtp.example.com"
$env:NEROGUARD_SMTP_PORT = "587"
$env:NEROGUARD_SMTP_USER = "your-account@example.com"
$env:NEROGUARD_SMTP_PASSWORD = "your-secret-app-password"
$env:NEROGUARD_ALERT_EMAIL = "your-alert-inbox@example.com"
```

Replace example values with your own. Never share your password or commit real credentials. The `.env.example` file contains placeholders only.

## GitHub remote Pause/Resume

NeroGuard reads the `status` field from [control.json](control.json) on the repository's `main` branch every 15 seconds.

1. Open the repository on GitHub and select `control.json`.
2. Click the pencil (Edit) button.
3. Set the value to `"PAUSED"` to stop folder monitoring, or `"ACTIVE"` to resume it.
4. Commit the change to the `main` branch.
5. The running NeroGuard process checks for the new setting within approximately 15 seconds.

Example paused file:

```json
{
  "status": "PAUSED"
}
```

Example active file:

```json
{
  "status": "ACTIVE"
}
```

The default state is `PAUSED`. If GitHub cannot be reached or the control file is invalid, monitoring stays paused (fail-closed). The Python process remains running so it can check again. To stop the process completely, press `Ctrl+C` in its terminal.

This control file is publicly readable because this repository is public. Only people with write access to the repository can commit changes to its `main` branch. Do not put passwords, tokens, private information, or device identifiers in the control file.

You can override the control file URL with the `NEROGUARD_CONTROL_URL` environment variable if you later move it.

## Run

```bash
python nero_guard.py
```

Activity logs are written to `logs/nero_guard.log`.

## Test results

A deletion-alert test was performed on a Windows 11 laptop. The tested local build detected the deletion event and delivered an email notification containing the event type, file path, and timestamp. This documents only the specific workflow tested; GitHub remote pause/resume must be tested separately on the updated build.

- [Read the deletion-alert test report](docs/test-reports/2026-12-15-deletion-alert.md)
- [View the redacted deletion-alert screenshot](docs/evidence/neroguard-deletion-alert-redacted.png)

## Privacy and authorization

Use NeroGuard only on a device and folders you own or are explicitly authorized to monitor. Tell affected users what is monitored and what information is emailed. Email alerts contain the event type, file path, and timestamp. File contents are not uploaded.

This project is provided as-is. Review the code and test it on a non-sensitive folder before relying on it.
