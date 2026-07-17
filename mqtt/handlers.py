import logging
from mqtt.protocol import MQTTMessage, build_ack, build_error
from mqtt.publisher import MQTTPublisher

logger = logging.getLogger(__name__)

class CommandHandler:
    """
    Handles incoming command messages from the server.
    Parses the command and executes the corresponding device action.
    """
    
    def __init__(self, publisher: MQTTPublisher, client_id: str):
        self.publisher = publisher
        self.client_id = client_id
        # Topic where this device sends responses
        self.response_topic = f"response/{self.client_id}"
        
    def handle_command(self, topic: str, message: MQTTMessage):
        """
        Main entry point for command topics.
        Routes to specific command processors based on the payload.
        """
        if message.type != "command":
            logger.warning(f"Received non-command message on command topic: {message.type}")
            return
            
        cmd_name = message.payload.get("command")
        params = message.payload.get("parameters", {})
        
        logger.info(f"Executing command '{cmd_name}' with reqId {message.reqId}")
        
        try:
            if cmd_name == "restart_camera":
                self._handle_restart_camera(message.reqId, params)
            elif cmd_name == "update_config":
                self._handle_update_config(message.reqId, params)
            elif cmd_name == "get_status":
                self._handle_get_status(message.reqId, params)
            elif cmd_name == "trigger_alarm":
                self._handle_trigger_alarm(message.reqId, params)
            else:
                logger.warning(f"Unknown command '{cmd_name}'")
                self._send_error(message.reqId, "UNKNOWN_COMMAND", f"Command '{cmd_name}' not recognized")
        except Exception as e:
            logger.error(f"Failed to execute command '{cmd_name}': {e}", exc_info=True)
            self._send_error(message.reqId, "COMMAND_FAILED", str(e))

    def _handle_restart_camera(self, req_id: str, params: dict):
        """Simulate restarting a camera."""
        camera_id = params.get("camera_id")
        if not camera_id:
            return self._send_error(req_id, "MISSING_PARAM", "Parameter 'camera_id' is required")
            
        logger.info(f"Action: Restarting camera '{camera_id}'...")
        # Business logic goes here...
        
        ack_msg = build_ack(original_req_id=req_id, status="success")
        self.publisher.publish(f"{self.response_topic}/ack", ack_msg)

    def _handle_update_config(self, req_id: str, params: dict):
        """Simulate updating the device configuration."""
        logger.info(f"Action: Updating configuration with {params}")
        # Business logic goes here...
        
        ack_msg = build_ack(original_req_id=req_id, status="success")
        self.publisher.publish(f"{self.response_topic}/ack", ack_msg)

    def _handle_get_status(self, req_id: str, params: dict):
        """Simulate returning current device status (memory, cpu, etc)."""
        logger.info("Action: Gathering system status...")
        from mqtt.protocol import build_info_response
        
        # Simulated system info
        sys_info = {
            "cpu_usage": "34%",
            "memory_usage": "512MB",
            "active_cameras": 2
        }
        
        resp_msg = build_info_response(client_id=self.client_id, system_info=sys_info)
        self.publisher.publish(f"{self.response_topic}/info", resp_msg)

    def _handle_trigger_alarm(self, req_id: str, params: dict):
        """Action performed by the Raspberry Pi when Server AI detects an intruder."""
        duration = params.get("duration_seconds", 5)
        
        # Yahan par aapka physical buzzer ya light on karne ka code aayega!
        logger.warning(f"🔔🔔 PI ALARM TRIGGERED FOR {duration} SECONDS! 🔔🔔")
        
        # Acknowledge the server
        ack_msg = build_ack(original_req_id=req_id, status="alarm_sounding")
        self.publisher.publish(f"{self.response_topic}/ack", ack_msg)

    def _send_error(self, req_id: str, code: str, msg: str):
        """Helper to send an error message back to the server."""
        err_msg = build_error(error_code=code, error_message=msg, original_req_id=req_id)
        self.publisher.publish(f"{self.response_topic}/error", err_msg)
