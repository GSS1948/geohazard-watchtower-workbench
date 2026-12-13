import os
import smtplib
import uuid
from datetime import datetime, timezone
from email.message import EmailMessage


def send_alert_email(corridor_id, corridor_name, sigma_level, ack_url, cap_xml):
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    recipient = os.getenv("ALERT_RECIPIENT", "").strip()
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "465").strip() or "465")

    if not (smtp_user and smtp_pass and recipient):
        print(
            f"[ALERT DISPATCHER] Skipping email for {corridor_name} (Node {corridor_id}): "
            "set SMTP_USER, SMTP_PASS, and ALERT_RECIPIENT secrets to enable email delivery."
        )
        return False

    msg = EmailMessage()
    msg["Subject"] = f"[RED ALERT] {corridor_name} (Node {corridor_id}) — {sigma_level:.2f}σ"
    msg["From"] = smtp_user
    msg["To"] = recipient
    msg.set_content(
        f"High-Sigma Red Alert triggered by Geohazard Watchtower\n"
        f"Corridor: {corridor_name} (Node {corridor_id})\n"
        f"Sigma Level: {sigma_level:.2f}σ (Gate: 3.00σ)\n"
        f"Acknowledge / Inspect Command Room: {ack_url}\n\n"
        f"--- OASIS CAP v1.2 XML PAYLOAD ---\n{cap_xml}"
    )

    with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=20) as server:
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)

    print(f"[ALERT DISPATCHER] Email sent to {recipient} for {corridor_name} ({sigma_level:.2f}σ).")
    return True


def evaluate_and_dispatch_alert(corridor_id, corridor_name, sigma_level, anomaly_details):
    # Only fire for High-Sigma Red Alerts (Sigma >= 3.0)
    if sigma_level < 3.0:
        return None

    alert_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()
    ack_url = (
        f"https://geohazard-watchtower-workbench-jevrkrkwftppt5g7vuinkt.streamlit.app/"
        f"~/+/?alert_id={alert_id}&corridor={corridor_id}"
    )

    cap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">
  <identifier>GEOWATCH-{corridor_id}-{alert_id[:8]}</identifier>
  <sender>watchtower@gspersonal.com</sender>
  <sent>{timestamp}</sent>
  <status>Actual</status>
  <msgType>Alert</msgType>
  <scope>Public</scope>
  <info>
    <category>Geophysical</category>
    <event>High-Sigma Red Alert: Cascading Hazard Risk ({corridor_name})</event>
    <urgency>Immediate</urgency>
    <severity>Severe</severity>
    <certainty>Observed</certainty>
    <headline>CRITICAL WATCHTOWER ALERT: {corridor_name} (Sigma {sigma_level})</headline>
    <description>
      Theory of Constraints bottleneck analysis detected high-sigma anomaly in {corridor_name}.
      Details: {anomaly_details}.
      Lead-time window: 48-72 hours.
    </description>
    <web>{ack_url}</web>
    <parameter>
      <valueName>AcknowledgmentWebhook</valueName>
      <value>{ack_url}</value>
    </parameter>
  </info>
</alert>
"""
    email_sent = send_alert_email(corridor_id, corridor_name, sigma_level, ack_url, cap_xml)
    return {
        "alert_id": alert_id,
        "corridor_id": corridor_id,
        "sigma": sigma_level,
        "ack_url": ack_url,
        "email_sent": email_sent,
        "payload": cap_xml,
    }
