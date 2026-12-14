"""NeroGuard: transparent, owner-authorized local file-change monitoring."""

from __future__ import annotations

import json
import logging
import os
import smtplib
import sys
import time
import urllib.request
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

BASE_DIR = Path(__file__).resolve().parent
WATCH_DIR = Path(os.environ.get("NEROGUARD_WATCH_DIR", str(BASE_DIR / "Company Files"))).expanduser()
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "nero_guard.log"

# This public JSON file is readable by the monitor. Only repository collaborators
# with write access can change it on the main branch.
CONTROL_URL = os.environ.get(
    "NEROGUARD_CONTROL_URL",
    "https://raw.githubusercontent.com/adedayoamod-code/NeroGuard/main/control.json",
)
CONTROL_CHECK_SECONDS = 15

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("neroguard")


def remote_monitoring_enabled() -> bool:
    """Return True only when GitHub explicitly says ACTIVE; otherwise fail closed."""
    request = urllib.request.Request(
        CONTROL_URL,
        headers={"Cache-Control": "no-cache", "User-Agent": "NeroGuard-monitor"},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            control = json.loads(response.read().decode("utf-8"))
        status = str(control.get("status", "")).strip().upper()
        if status == "ACTIVE":
            return True
        if status == "PAUSED":
            return False
        logger.error("GitHub control file has an invalid status; monitoring remains paused.")
        return False
    except Exception as exc:
        logger.error("Cannot verify GitHub control state; monitoring remains paused: %s", exc)
        return False


def send_email_alert(event_type: str, source: str, destination: str | None = None) -> None:
    """Send a minimal alert when SMTP settings are configured; otherwise skip."""
    host = os.getenv("NEROGUARD_SMTP_HOST")
    username = os.getenv("NEROGUARD_SMTP_USER")
    password = os.getenv("NEROGUARD_SMTP_PASSWORD")
    recipient = os.getenv("NEROGUARD_ALERT_EMAIL")
    port = int(os.getenv("NEROGUARD_SMTP_PORT", "587"))
    if not all((host, username, password, recipient)):
        return

    message = EmailMessage()
    message["Subject"] = f"NeroGuard file alert: {event_type}"
    message["From"] = username
    message["To"] = recipient
    lines = [
        f"Event: {event_type}",
        f"Path: {source}",
        f"Destination: {destination}" if destination else None,
        f"Time (UTC): {datetime.now(timezone.utc).isoformat()}",
    ]
    message.set_content("\n".join(line for line in lines if line))
    try:
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(username, password)
            server.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        logger.error("Could not send email alert: %s", exc)


class MonitorHandler(FileSystemEventHandler):
    def on_any_event(self, event: FileSystemEvent) -> None:
        if event.is_directory or event.event_type in {"opened", "closed", "closed_no_write"}:
            return
        source = str(getattr(event, "src_path", ""))
        destination = str(getattr(event, "dest_path", "")) if hasattr(event, "dest_path") else ""
        logger.info(
            "File %s: %s%s",
            event.event_type,
            source,
            f" -> {destination}" if destination else "",
        )
        send_email_alert(event.event_type, source, destination or None)


def start_observer() -> Observer:
    observer = Observer()
    observer.schedule(MonitorHandler(), str(WATCH_DIR), recursive=True)
    observer.start()
    logger.info("Monitoring ACTIVE: %s", WATCH_DIR)
    return observer


def main() -> None:
    WATCH_DIR.mkdir(parents=True, exist_ok=True)
    if not WATCH_DIR.is_dir():
        raise NotADirectoryError(f"Watch path is not a directory: {WATCH_DIR}")

    logger.info("NeroGuard started. GitHub control is checked every %s seconds.", CONTROL_CHECK_SECONDS)
    observer: Observer | None = None
    try:
        while True:
            enabled = remote_monitoring_enabled()
            if enabled and observer is None:
                observer = start_observer()
            elif not enabled and observer is not None:
                logger.info("Remote PAUSE received. Stopping folder monitoring.")
                observer.stop()
                observer.join()
                observer = None
            elif not enabled:
                logger.info("Monitoring is PAUSED (or GitHub control could not be verified).")

            time.sleep(CONTROL_CHECK_SECONDS)
    except KeyboardInterrupt:
        logger.info("Keyboard stop requested.")
    finally:
        if observer is not None:
            observer.stop()
            observer.join()
        logger.info("NeroGuard process stopped.")


if __name__ == "__main__":
    main()
