import logging
import paho.mqtt.client as mqtt
from typing import Optional, Callable

from mqtt.config import MQTTConfig
from mqtt.protocol import build_offline

logger = logging.getLogger(__name__)

class MQTTConnection:
    """
    Manages the underlying MQTT connection lifecycle and configurations.
    Uses paho-mqtt to handle connection, disconnection, and TLS setup.
    """
    
    def __init__(self, config: MQTTConfig):
        self.config = config
        
        # Initialize Paho MQTT client
        self.client = mqtt.Client(client_id=self.config.client_id)
        
        # Setup Authentication
        if self.config.username and self.config.password:
            self.client.username_pw_set(self.config.username, self.config.password)
            
        # Setup TLS
        if self.config.tls_enabled:
            self.client.tls_set()
            
        # Setup Last Will and Testament (LWT)
        # This will be broadcast by the broker if this client disconnects unexpectedly
        lwt_msg = build_offline(self.config.client_id, reason="unexpected_disconnect")
        lwt_topic = f"status/{self.config.client_id}/lwt"
        self.client.will_set(topic=lwt_topic, payload=lwt_msg.to_json(), qos=1, retain=True)

        # Callbacks that can be overridden by users of this class
        self.on_connect_callback: Optional[Callable] = None
        self.on_disconnect_callback: Optional[Callable] = None

        # Bind Paho callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

    def _on_connect(self, client, userdata, flags, rc):
        """Internal callback for connection events."""
        if rc == 0:
            logger.info(f"Successfully connected to MQTT broker at {self.config.broker_address}:{self.config.broker_port}")
            if self.on_connect_callback:
                self.on_connect_callback(client, userdata, flags, rc)
        else:
            logger.error(f"Failed to connect to MQTT broker, return code {rc}")

    def _on_disconnect(self, client, userdata, rc):
        """Internal callback for disconnection events."""
        if rc != 0:
            logger.warning(f"Unexpected disconnection from MQTT broker (rc: {rc})")
        else:
            logger.info("Gracefully disconnected from MQTT broker")
            
        if self.on_disconnect_callback:
            self.on_disconnect_callback(client, userdata, rc)

    def connect(self, async_mode: bool = True):
        """Connects to the broker and starts the background networking loop."""
        logger.info(f"Connecting to {self.config.broker_address}:{self.config.broker_port} with client_id '{self.config.client_id}'...")
        self.client.connect(self.config.broker_address, self.config.broker_port, self.config.keepalive)
        
        if async_mode:
            self.client.loop_start()
        else:
            self.client.loop_forever()

    def disconnect(self):
        """Stops the network loop and disconnects from the broker."""
        self.client.loop_stop()
        self.client.disconnect()
