"""NeroGuard: transparent local file-change monitoring for authorized use."""

from __future__ import annotations

import logging
import os
import smtplib
import sys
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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("neroguard")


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
    lines = [f"Event: {event_type}", f"Path: {source}",
             f"Destination: {destination}" if destination else None,
             f"Time (UTC): {datetime.now(timezone.utc).isoformat()}"]
    message.set_content("\\n".join(line for line in lines if line))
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
        logger.info("File %s: %s%s", event.event_type, source,
                    f" -> {destination}" if destination else "")
        send_email_alert(event.event_type, source, destination or None)


def main() -> None:
    WATCH_DIR.mkdir(parents=True, exist_ok=True)
    if not WATCH_DIR.is_dir():
        raise NotADirectoryError(f"Watch path is not a directory: {WATCH_DIR}")
    logger.info("NeroGuard monitoring folder: %s", WATCH_DIR)
    logger.info("Email alerts: %s", "configured" if os.getenv("NEROGUARD_SMTP_HOST") else "not configured")
    observer = Observer()
    observer.schedule(MonitorHandler(), str(WATCH_DIR), recursive=True)
    observer.start()
    try:
        while observer.is_alive():
            observer.join(1)
    except KeyboardInterrupt:
        logger.info("Stopping NeroGuard...")
    finally:
        observer.stop()
        observer.join()
        logger.info("NeroGuard stopped.")


if __name__ == "__main__":
    main()
