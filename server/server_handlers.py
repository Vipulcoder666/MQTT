import logging
from mqtt.protocol import MQTTMessage

logger = logging.getLogger(__name__)

class ServerEventHandler:
    """
    Server 'Brain' to handle messages coming from the Raspberry Pi.
    """
    def handle_status(self, topic: str, message: MQTTMessage):
        """Handles connect, disconnect, heartbeat, and offline messages."""
        client_id = message.payload.get("client_id", "Unknown")
        
        if message.type == "connect":
            logger.info(f"🟢 DEVICE ONLINE: '{client_id}' connected!")
        elif message.type == "disconnect":
            logger.info(f"⚪ DEVICE OFFLINE: '{client_id}' disconnected gracefully.")
        elif message.type == "offline":
            reason = message.payload.get("reason", "unknown")
            logger.warning(f"🔴 DEVICE CRASHED: '{client_id}' went offline unexpectedly! Reason: {reason}")
        elif message.type == "heartbeat":
            uptime = message.payload.get("uptime", "N/A")
            logger.info(f"💓 Heartbeat received from '{client_id}' (Uptime: {uptime}s)")
        else:
            logger.info(f"Received unknown status message: {message.type}")

    def handle_telemetry(self, topic: str, message: MQTTMessage):
        """Handles detection and other sensory data from the camera."""
        if message.type == "detection":
            cam = message.payload.get("camera_id", "Unknown")
            det = message.payload.get("detection", {})
            obj = det.get("object", "something")
            conf = det.get("confidence", 0.0)
            logger.warning(f"🚨 ALARM: '{cam}' detected a {obj} with {conf*100}% confidence!")

    def handle_response(self, topic: str, message: MQTTMessage):
        """Handles acknowledgments and errors sent back by the Pi after a command."""
        if message.type == "ack":
            status = message.payload.get("status")
            orig_req = message.payload.get("original_req_id")
            logger.info(f"✅ SUCCESS: Command '{orig_req}' succeeded on Pi (Status: {status})")
        elif message.type == "error":
            code = message.payload.get("error_code")
            msg = message.payload.get("message")
            logger.error(f"❌ ERROR FROM PI: {code} - {msg}")
        elif message.type == "info_response":
            logger.info(f"📊 PI SYSTEM STATUS: {message.payload}")
