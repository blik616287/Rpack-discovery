"""
Notification sender — Slack webhook and email alerts.
Configure via environment variables.
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")


def send_slack_alert(message: str, channel: str = None) -> bool:
    """Send an alert to Slack via incoming webhook."""
    if not SLACK_WEBHOOK_URL:
        print(f"[SLACK DISABLED] Would send: {message}")
        return False

    payload = {"text": message}
    if channel:
        payload["channel"] = channel

    try:
        resp = requests.post(
            SLACK_WEBHOOK_URL,
            json=payload,
            timeout=10,
        )
        if resp.status_code == 200:
            print(f"[SLACK SENT] {message[:80]}...")
            return True
        else:
            print(f"[SLACK ERROR] {resp.status_code}: {resp.text}")
            return False
    except Exception as e:
        print(f"[SLACK ERROR] {e}")
        return False


def send_alerts(alerts: list):
    """Send all alerts via configured channels."""
    if not alerts:
        print("No alerts to send.")
        return

    for alert in alerts:
        prefix = "🔴" if alert["type"] == "negative" else "🟢"
        msg = f"{prefix} {alert['message']}"
        send_slack_alert(msg)


if __name__ == "__main__":
    from signals import generate_alerts

    alerts = generate_alerts()
    if alerts:
        print(f"Sending {len(alerts)} alert(s)...")
        send_alerts(alerts)
    else:
        print("No alerts to send.")
