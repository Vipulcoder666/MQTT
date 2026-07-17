import logging
from typing import Callable, Dict

import paho.mqtt.client as mqtt

from mqtt.mqtt_client import MQTTConnection
from mqtt.protocol import MQTTMessage

logger = logging.getLogger(__name__)

class MQTTSubscriber:
    """
    Handles MQTT subscriptions and message routing.
    Registers handlers for specific topics and decodes incoming JSON payloads into MQTTMessage objects.
    """
    def __init__(self, connection: MQTTConnection):
        self.connection = connection
        self._handlers: Dict[str, Callable[[str, MQTTMessage], None]] = {}
        self._default_handler: Callable[[str, MQTTMessage], None] = None
        
        # Intercept the underlying client's on_message callback
        self.connection.client.on_message = self._on_message
        
        # Hook into on_connect to automatically re-subscribe when connection is established/restored
        self._original_on_connect = self.connection.on_connect_callback
        self.connection.on_connect_callback = self._on_connect_wrapper

    def _on_connect_wrapper(self, client, userdata, flags, rc):
        """Internal callback to re-subscribe to all registered topics upon connection."""
        if rc == 0:
            for topic in self._handlers.keys():
                self.connection.client.subscribe(topic, qos=1)
                logger.info(f"Subscribed to topic: {topic}")
                
        # Call the original custom on_connect callback if one was set
        if self._original_on_connect:
            self._original_on_connect(client, userdata, flags, rc)

    def _on_message(self, client, userdata, msg):
        """Internal callback triggered when a message is received from the broker."""
        topic = msg.topic
        
        try:
            # Decode payload bytes to string
            payload_str = msg.payload.decode('utf-8')
            # Deserialize JSON string into an MQTTMessage object
            mqtt_message = MQTTMessage.from_json(payload_str)
        except Exception as e:
            logger.error(f"Failed to decode message on topic '{topic}': {e}")
            return
            
        # Route the message to the appropriate handler (supports MQTT wildcards)
        handler = None
        for sub_topic, h in self._handlers.items():
            if mqtt.topic_matches_sub(sub_topic, topic):
                handler = h
                break
                
        if not handler:
            handler = self._default_handler

        if handler:
            try:
                handler(topic, mqtt_message)
            except Exception as e:
                logger.error(f"Error executing handler for topic '{topic}': {e}", exc_info=True)
        else:
            logger.warning(f"No specific or default handler registered for topic '{topic}'")

    def subscribe(self, topic: str, handler: Callable[[str, MQTTMessage], None], qos: int = 1):
        """
        Subscribe to a topic and register a callback handler.
        
        Args:
            topic (str): The MQTT topic to subscribe to.
            handler (Callable): Function to call when a message arrives. Should accept (topic, MQTTMessage).
            qos (int): Quality of Service level. Defaults to 1.
        """
        self._handlers[topic] = handler
        # Safe to call even before connected; but we also subscribe in on_connect
        self.connection.client.subscribe(topic, qos=qos)
        logger.info(f"Registered handler for topic: {topic}")
        
    def set_default_handler(self, handler: Callable[[str, MQTTMessage], None]):
        """Sets a fallback handler for any topics that don't have a specific handler."""
        self._default_handler = handler
