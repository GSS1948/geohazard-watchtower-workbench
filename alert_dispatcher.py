import uuid
from datetime import datetime, timezone

def evaluate_and_dispatch_alert(corridor_id, corridor_name, sigma_level, anomaly_details):
    # Only fire for High-Sigma Red Alerts (Sigma >= 3.0)
    if sigma_level < 3.0:
        return None

    alert_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()
    ack_url = f"https://geohazard-watchtower-workbench-jevrkrkwftppt5g7vuinkt.streamlit.app/~/+/?alert_id={alert_id}&corridor={corridor_id}"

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
    return {
        "alert_id": alert_id,
        "corridor_id": corridor_id,
        "sigma": sigma_level,
        "ack_url": ack_url,
        "payload": cap_xml
    }
