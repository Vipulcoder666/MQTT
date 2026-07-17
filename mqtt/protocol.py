import json
import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, asdict, field
from typing import Any, Dict, Optional

def generate_req_id() -> str:
    """Generate a unique request ID for MQTT messages."""
    return str(uuid.uuid4())

def generate_timestamp() -> str:
    """Generate an ISO 8601 formatted UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()

@dataclass
class MQTTMessage:
    """
    Base model for all MQTT messages in the system.
    Follows a common JSON structure for uniform communication.
    """
    type: str
    reqId: str = field(default_factory=generate_req_id)
    timestamp: str = field(default_factory=generate_timestamp)
    payload: Dict[str, Any] = field(default_factory=dict)

    def to_json(self) -> str:
        """Serialize the message to a JSON string."""
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, json_str: str) -> 'MQTTMessage':
        """Deserialize a JSON string to an MQTTMessage object."""
        try:
            data = json.loads(json_str)
            return cls(**data)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON string: {e}")
        except TypeError as e:
            raise ValueError(f"Invalid message format, missing required fields: {e}")

# ==========================================
# Helper functions to build specific messages
# ==========================================

def build_connect(client_id: str, version: str = "1.0") -> MQTTMessage:
    """Builds a 'connect' message, generally sent upon startup."""
    return MQTTMessage(
        type="connect",
        payload={"client_id": client_id, "version": version}
    )

def build_disconnect(client_id: str) -> MQTTMessage:
    """Builds a 'disconnect' message for graceful shutdown."""
    return MQTTMessage(
        type="disconnect",
        payload={"client_id": client_id}
    )

def build_offline(client_id: str, reason: str = "unexpected_disconnect") -> MQTTMessage:
    """
    Builds an 'offline' message. 
    This is typically used as the MQTT Last Will and Testament (LWT).
    """
    return MQTTMessage(
        type="offline",
        payload={"client_id": client_id, "reason": reason}
    )

def build_heartbeat(client_id: str, status: str = "online", uptime: Optional[int] = None) -> MQTTMessage:
    """Builds a periodic 'heartbeat' message to indicate device health."""
    payload = {"client_id": client_id, "status": status}
    if uptime is not None:
        payload["uptime"] = uptime
    return MQTTMessage(
        type="heartbeat",
        payload=payload
    )

def build_info(client_id: str) -> MQTTMessage:
    """Builds an 'info' request message to query device information."""
    return MQTTMessage(
        type="info",
        payload={"client_id": client_id}
    )

def build_info_response(client_id: str, system_info: Dict[str, Any]) -> MQTTMessage:
    """Builds a response containing system information (CPU, memory, etc.)."""
    payload = {"client_id": client_id}
    payload.update(system_info)
    return MQTTMessage(
        type="info_response",
        payload=payload
    )

def build_command(command_name: str, parameters: Optional[Dict[str, Any]] = None) -> MQTTMessage:
    """Builds a 'command' message to instruct a device to perform an action."""
    return MQTTMessage(
        type="command",
        payload={
            "command": command_name,
            "parameters": parameters or {}
        }
    )

def build_ack(original_req_id: str, status: str = "success") -> MQTTMessage:
    """Builds an acknowledgment message for a received command or request."""
    return MQTTMessage(
        type="ack",
        payload={
            "original_req_id": original_req_id,
            "status": status
        }
    )

def build_error(error_code: str, error_message: str, original_req_id: Optional[str] = None) -> MQTTMessage:
    """Builds an 'error' message to report failures."""
    payload = {
        "error_code": error_code,
        "message": error_message
    }
    if original_req_id:
        payload["original_req_id"] = original_req_id
    
    return MQTTMessage(
        type="error",
        payload=payload
    )

def build_detection(camera_id: str, detection_data: Dict[str, Any]) -> MQTTMessage:
    """Builds a 'detection' message to report AI surveillance events."""
    return MQTTMessage(
        type="detection",
        payload={
            "camera_id": camera_id,
            "detection": detection_data
        }
    )
